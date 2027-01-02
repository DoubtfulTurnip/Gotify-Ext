"""Assemble a suite release from immutable, already signed native releases.
No signing credentials are used or accessible in this workflow.
"""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import zipfile

REPO = "DoubtfulTurnip/Gotify-Apps"
REPO_ID = 1168086007
HEX = re.compile(r"[0-9a-f]{64}\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)\Z")
IDENTITIES = {"firefox": "gotify-markdown@custom",
              "android": "io.github.doubtfulturnip.gotifyext"}
ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "suite-release.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True, encoding="utf-8")


def api(path):
    return json.loads(gh("api", f"repos/{REPO}" + (f"/{path}" if path else "")))


def version(value):
    require(isinstance(value, str) and SEMVER.fullmatch(value), "Invalid SemVer")
    return tuple(map(int, value.split(".")))


def validate(manifest):
    require(set(manifest) == {"suiteVersion", "apps"}, "Unexpected suite fields")
    version(manifest["suiteVersion"])
    seen = set()
    assets = set()
    for app in manifest["apps"]:
        kind = app["app"]
        require(kind in IDENTITIES and kind not in seen, "Unknown or repeated app")
        seen.add(kind)
        expected = {"app", "version", "tag", "commit", "asset", "sha256",
                    "checksumAsset", "checksumSha256", "identity"}
        if kind == "android":
            expected |= {"versionCode", "certificateSha256"}
        require(set(app) == expected, "Unexpected app fields")
        v = app["version"]
        version(v)
        require(SHA.fullmatch(app["commit"]), "Invalid immutable source SHA")
        require(app["identity"] == IDENTITIES[kind], "Unexpected installed identity")
        for field in ("sha256", "checksumSha256"):
            require(HEX.fullmatch(app[field]), "Invalid digest")
        if kind == "firefox":
            require(app["tag"] == f"v{v}" and app["asset"] == f"got-ext-{v}-firefox-signed.xpi"
                    and app["checksumAsset"] == f"got-ext-{v}-checksums.txt", "Unexpected Firefox release names")
        else:
            require(app["tag"] == f"android-v{v}" and app["asset"] == f"Gotify-Ext-Android-{v}.apk"
                    and app["checksumAsset"] == f"Gotify-Ext-Android-{v}.apk.sha256", "Unexpected Android release names")
            require(type(app["versionCode"]) is int and app["versionCode"] > 0
                    and HEX.fullmatch(app["certificateSha256"]), "Invalid Android verification metadata")
        require(app["asset"] not in assets and app["checksumAsset"] not in assets,
                "Duplicate release asset")
        assets |= {app["asset"], app["checksumAsset"]}
    require(seen == set(IDENTITIES), "Both supported apps are required")
    return manifest


def source_asset(app, asset, checksum):
    release = api(f"releases/tags/{app['tag']}")
    ref = api(f"git/ref/tags/{app['tag']}")["object"]
    require(not release["draft"] and not release["prerelease"] and release["tag_name"] == app["tag"],
            "Native source release is not published stable")
    require(ref["type"] == "commit" and ref["sha"] == app["commit"],
            "Native source tag changed")
    records = [a for a in release["assets"] if a["name"] == asset]
    require(len(records) == 1 and records[0]["digest"] == f"sha256:{checksum}"
            and records[0]["size"] > 0, "Native source asset digest mismatch")
    return records[0]["size"]


def fetch(app, name, expected, out):
    size = source_asset(app, name, expected)
    gh("release", "download", app["tag"], "--repo", REPO, "--pattern", name, "--dir", str(out))
    path = out / name
    require(path.is_file() and path.stat().st_size == size and digest(path) == expected,
            "Downloaded native asset integrity mismatch")
    return path


def check_checksum(path, app):
    # Accept exactly the one native binary and its published checksum.
    content = path.read_text(encoding="utf-8").split()
    require(content == [app["sha256"], app["asset"]], "Native checksum file mismatch")


def check_firefox(path, app):
    # Identity/version check plus Mozilla signature evidence from immutable Mozilla-signed asset.
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "Damaged XPI archive")
        names = archive.namelist()
        require(names.count("manifest.json") == 1 and names.count("META-INF/mozilla.rsa") == 1,
                "Missing or duplicated Mozilla signature/manifest")
        require(archive.getinfo("META-INF/mozilla.rsa").file_size > 0, "Empty Mozilla signature")
        manifest = json.loads(archive.read("manifest.json"))
        require(manifest["version"] == app["version"]
                and manifest["browser_specific_settings"]["gecko"]["id"] == app["identity"],
                "Firefox version or stable identity mismatch")


def assemble(manifest, out):
    require(api("")["id"] == REPO_ID, "Unexpected repository identity")
    require(not out.exists(), "Output directory must be new")
    out.mkdir(parents=True)
    for app in manifest["apps"]:
        binary = fetch(app, app["asset"], app["sha256"], out)
        checksum = fetch(app, app["checksumAsset"], app["checksumSha256"], out)
        check_checksum(checksum, app)
        if app["app"] == "firefox":
            check_firefox(binary, app)
        print(f"Verified {app['app']} {app['version']} immutable signed source and checksum")
    shutil.copyfile(MANIFEST, out / "suite-release.json")
    files = sorted(out.iterdir(), key=lambda p: p.name)
    (out / "SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in files), encoding="ascii")
    verify_bundle(manifest, out)


def verify_bundle(manifest, out):
    expected = {"suite-release.json", "SHA256SUMS"}
    for app in manifest["apps"]:
        expected |= {app["asset"], app["checksumAsset"]}
        require(digest(out / app["asset"]) == app["sha256"], "Bundle binary mismatch")
        require(digest(out / app["checksumAsset"]) == app["checksumSha256"], "Bundle checksum mismatch")
        check_checksum(out / app["checksumAsset"], app)
        if app["app"] == "firefox":
            check_firefox(out / app["asset"], app)
    require({p.name for p in out.iterdir()} == expected and all(p.is_file() and not p.is_symlink()
            for p in out.iterdir()), "Unexpected suite files")
    require(json.loads((out / "suite-release.json").read_text(encoding="utf-8")) == manifest,
            "Bundle manifest differs from reviewed source")
    sums = "".join(f"{digest(out / n)}  {n}\n" for n in sorted(expected - {"SHA256SUMS"}))
    require((out / "SHA256SUMS").read_text(encoding="ascii") == sums, "Aggregate checksum mismatch")


def verify_release(release, out, sha, tag, draft):
    require(release["tag_name"] == tag and release["draft"] is draft and not release["prerelease"],
            "Unexpected suite release status")
    require(release["target_commitish"] == sha, "Suite release source mismatch")
    remote = {a["name"]: a for a in release["assets"]}
    require(len(remote) == len(release["assets"]) and set(remote) == {p.name for p in out.iterdir()},
            "Suite release asset set differs")
    for path in out.iterdir():
        require(remote[path.name]["digest"] == f"sha256:{digest(path)}"
                and remote[path.name]["size"] == path.stat().st_size, "Suite asset digest mismatch")


def publish(manifest, out, sha):
    verify_bundle(manifest, out)
    require(SHA.fullmatch(sha), "Invalid source commit")
    require(api("")["id"] == REPO_ID and api("git/ref/heads/main")["object"]["sha"] == sha,
            "Main changed after verification")
    tag = f"suite-v{manifest['suiteVersion']}"
    releases = json.loads(gh("api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"))
    releases = [r for page in releases for r in page]
    previous = [r for r in releases if r["tag_name"].startswith("suite-v")]
    matching = [r for r in previous if r["tag_name"] == tag]
    require(len(matching) <= 1, "Duplicate suite release")
    for r in previous:
        if r["tag_name"] != tag:
            require(version(r["tag_name"].removeprefix("suite-v")) < version(manifest["suiteVersion"]),
                    "Suite version must increase")
    if matching:
        record = matching[0]
        verify_release(record, out, sha, tag, record["draft"])
        if not record["draft"]:
            ref = api(f"git/ref/tags/{tag}")["object"]
            require(ref["type"] == "commit" and ref["sha"] == sha, "Published suite tag differs")
            print(f"{tag} already published with exact bytes")
            return
    else:
        tags = json.loads(gh("api", "--paginate", "--slurp", f"repos/{REPO}/tags?per_page=100"))
        require(not any(t["name"] == tag for page in tags for t in page), "Existing suite tag without release")
        notes = ["All current Gotify Apps downloads in one place. Native versions and signatures are unchanged.", "",
                 "| App | Version | Source release |", "| --- | --- | --- |"]
        for a in manifest["apps"]:
            title = "Firefox / LibreWolf" if a["app"] == "firefox" else "Android"
            notes.append(f"| {title} | {a['version']} | [{a['tag']}](https://github.com/{REPO}/releases/tag/{a['tag']}) |")
        notes += ["", "Download the XPI for Firefox/LibreWolf or APK for Android. "
                  "SHA256SUMS and the suite manifest identify the exact verified source assets. "
                  "Existing installations retain their native identity and signing key."]
        gh("release", "create", tag, *map(str, sorted(out.iterdir())), "--repo", REPO, "--draft",
           "--latest=false", "--target", sha, "--title", f"Gotify Apps {manifest['suiteVersion']}",
           "--notes", "\n".join(notes))
        verify_release(api(f"releases/tags/{tag}"), out, sha, tag, True)
    gh("release", "edit", tag, "--repo", REPO, "--draft=false", "--latest")
    verify_release(api(f"releases/tags/{tag}"), out, sha, tag, False)
    ref = api(f"git/ref/tags/{tag}")["object"]
    require(ref["type"] == "commit" and ref["sha"] == sha, "Published suite tag differs")
    require(api("releases/latest")["tag_name"] == tag, "Suite release is not latest")
    print(f"Published {tag} with all verified native downloads")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["assemble", "verify", "publish"])
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--sha")
    args = parser.parse_args()
    manifest = validate(json.loads(MANIFEST.read_text(encoding="utf-8")))
    if args.mode == "assemble":
        assemble(manifest, args.out)
    elif args.mode == "verify":
        verify_bundle(manifest, args.out)
    else:
        publish(manifest, args.out, args.sha)


if __name__ == "__main__":
    main()
