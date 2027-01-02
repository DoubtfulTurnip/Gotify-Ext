# Gotify Apps release and maintenance guide

Gotify Apps is a modular collection of independent Gotify clients. The repository name, original source attribution, app names, and update/signing identities have different purposes: a repository rename must not change an installed app's identity or signing key.

| App | Source | Version and tag | Distribution | Identity |
| :-- | :-- | :-- | :-- | :-- |
| Gotify Notifications | Root Angular project / `src/` | `package.json` SemVer, `vX.Y.Z` | Mozilla-signed Firefox/LibreWolf XPI plus checksum | `gotify-markdown@custom` |
| Gotify Ext for Android | `android/` | `versionName` SemVer and increasing positive `versionCode` in `android/app/build.gradle.kts`, `android-vX.Y.Z` | Independently signed APK plus SHA-256 checksum | `io.github.doubtfulturnip.gotifyext` |

Both native release streams retain their existing signing and compatibility URLs.
The public **suite release** uses its own `suite-vX.Y.Z` tag and is marked latest,
containing the exact already-signed Firefox XPI and Android APK (plus their
checksums). Existing `v*` and `android-v*` releases and assets remain immutable.
Native compatibility releases are not marked latest, and native versions remain
independent. Never replace a release asset, move an existing tag or weaken
verification to preserve update compatibility.

## Publishing the suite

1. Complete the relevant app's native CI and signed release. Keep the unchanged
   app's existing release and signature; do not rebuild it just to publish a suite.
2. Update [suite-release.json](../suite-release.json): increment the suite SemVer,
   pin each current app's native tag, exact commit, binary/checksum asset names and
   SHA-256 digests from its published release. Record its native identity and
   Android version code and public certificate digest.
3. Open a normal PR. The suite verification job checks the manifest, immutable
   native commits and asset digests, XPI version/identity/signature evidence, and
   Android APK identity, version and existing signature using official tools.
4. After approved merge on main, the suite workflow packages the existing verified
   binaries and checksum files, verifies transfer integrity, creates a draft,
   compares every uploaded asset digest and publishes the new suite release as
   latest. No signing secret is supplied to the suite workflow. Manual dispatch
   may retry an exact incomplete release; conflicting tags, bytes or source fail
   closed. Only the suite release is featured as latest.
5. Add future apps using the manifest and a dedicated platform verification adapter;
   no app should be bundled without its native release/identity/signing checks.

The suite version represents the collection, not an installed application version.
Avoid bumping unchanged native apps solely to make their versions align.

## Common acceptance process

1. Update the relevant app's native version only when it is actually ready for a release; update the change notes. Do not bump the other app solely because one changed.
2. Open a normal pull request, run the relevant unit tests and dependency/security checks, and inspect *actual* rendered screenshots before release. Keep the feature contract in [android/PARITY.md](../android/PARITY.md) current; do not treat compilation or an image mockup as device acceptance.
3. All required checks must pass. Fix unrelated dependency failures separately; never lower or bypass audit checks. Retain original third-party credits and licences.
4. Publish via the app's dedicated signing workflow, with verifiable assets and checksums from the exact reviewed commit. Confirm package identity, version, signature, tag and asset digests. No test/debug-signed APK is a release.

## Android signing and recovery

The [Android release workflow](../.github/workflows/android-release.yml) is reviewed separately from native app code. Native CI compiles both a debug APK for emulator verification and an aligned unsigned release APK. Only successful main-push CI can retain the unsigned release candidate. The main-only workflow triggers after successful Android CI, uses the exact verified main run/artifact, and skips an already-published version. Manual dispatch on main can retry only against a successful exact main-push Android CI run. Existing draft/tag inconsistencies fail closed for review.

1. Create a **dedicated new PKCS#12 signing identity** for this Android package, with a strong password and generic non-personal certificate subject (for example, organization Gotify Apps, common name Gotify Ext Android). Never reuse the official Gotify, GiftGoblin or browser identity/key.
2. Securely store a recoverable encrypted copy of the key and password in the owner's authorized vault/offline backup; never put a private key in source, screenshots, logs or chat. The same private key is essential for future in-place Android updates.
3. Create a protected GitHub environment named `gotify-android-release`, permitted only from the main branch. Configure environment secrets `GOTIFY_ANDROID_KEYSTORE_BASE64`, `GOTIFY_ANDROID_KEYSTORE_PASSWORD` and `GOTIFY_ANDROID_KEY_ALIAS`. Do not configure this environment for pull requests. Set the public certificate's 64-character lowercase SHA-256 fingerprint as repository Actions variable `GOTIFY_ANDROID_CERT_SHA256`; verify it independently against the intended new certificate.
4. Keep the dedicated environment restricted to the main branch. The owner has approved automated signed Android releases with an independent signing identity and recoverable backup. Any future key rotation, access-policy change or new app identity needs separate review. No raw credential is needed by the AI or in the publishing job.
5. Verify an exact successful Android CI main push before signed publication. Signing checks the pre-approved certificate, APK identity/versionCode/versionName, exact source SHA and checksum; publishing rechecks signature and certificate, upload digests and immutable tag.

Signing values live only in the owner-controlled vault backup and scoped GitHub environment. An unsigned release build is only a CI verification artifact.

## Repository rename

The stable GitHub repository ID guard protects the existing AMO workflows when the repo name changes. Preserve the signed history, browser ID, Android signing identity and release tags. Update README links/badges and repository metadata when the coordinated rename has occurred. The existing Dependency-Track project name remains pinned temporarily so the rename does not create duplicate projects. Do not rename the historical Dependency-Track project or runner until a separately verified migration preserves its identity.

## Attribution

Browser extension: fork of StewartThomson/Gotify-Ext, originally by Stewart Thomson (upstream software licence remains unresolved; no new licence claim). Android: gotify/android, MIT, copyright 2018 Gotify; exact upstream commit and licence retained in the native folder. Original Gotify artwork and Go gopher attribution is preserved in the root README. The collection is independent/unofficial and built with substantial AI assistance.


Android-only SBOM: the hosted native CI uses the already-pinned cdxgen 12.9.3 scanner and independently checks all actual external artifacts resolved by :app:releaseRuntimeClasspath. The SBOM and coverage proof are retained as CI artifacts; no Android Dependency-Track upload occurs until a separately scoped project and credential are approved.
