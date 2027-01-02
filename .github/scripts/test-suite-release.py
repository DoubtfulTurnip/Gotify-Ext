import copy
import importlib.util
import json
import pathlib
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("suite_release", pathlib.Path(__file__).with_name("suite-release.py"))
suite = importlib.util.module_from_spec(spec)
spec.loader.exec_module(suite)
MANIFEST = json.loads(suite.MANIFEST.read_text(encoding="utf-8"))


class SuiteTests(unittest.TestCase):
    def test_valid_manifest(self):
        self.assertEqual(suite.validate(copy.deepcopy(MANIFEST)), MANIFEST)

    def test_reject_invalid_metadata(self):
        variants = [
            ("suiteVersion", "../1.0.0"), ("suiteVersion", "01.2.3"),
        ]
        for field, value in variants:
            m = copy.deepcopy(MANIFEST)
            m[field] = value
            with self.assertRaises(ValueError):
                suite.validate(m)
        for field, value in [
            ("tag", "v0.8.2"), ("sha256", "0" * 63), ("asset", "../xpi"),
            ("identity", "other@custom"), ("commit", "latest"),
        ]:
            m = copy.deepcopy(MANIFEST)
            m["apps"][0][field] = value
            with self.assertRaises(ValueError):
                suite.validate(m)
        m = copy.deepcopy(MANIFEST)
        m["apps"].append(m["apps"][0])
        with self.assertRaises(ValueError):
            suite.validate(m)
        m = copy.deepcopy(MANIFEST)
        m["apps"].pop()
        with self.assertRaises(ValueError):
            suite.validate(m)

    def test_checksum_and_xpi_metadata(self):
        app = MANIFEST["apps"][0]
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            checksum = p / "checksum.txt"
            checksum.write_text(f'{app["sha256"]}  {app["asset"]}\n')
            suite.check_checksum(checksum, app)
            checksum.write_text(f'{app["sha256"]}  other.xpi\n')
            with self.assertRaises(ValueError):
                suite.check_checksum(checksum, app)
            valid = {"version": app["version"], "browser_specific_settings": {"gecko": {"id": app["identity"]}}}
            xpi = p / "signed.xpi"
            for manifest, signature in [(valid, True), (valid, False), (dict(valid, version="9.9.9"), True)]:
                with zipfile.ZipFile(xpi, "w") as archive:
                    archive.writestr("manifest.json", json.dumps(manifest))
                    if signature:
                        archive.writestr("META-INF/mozilla.rsa", "synthetic signature marker")
                if manifest == valid and signature:
                    suite.check_firefox(xpi, app)
                else:
                    with self.assertRaises(ValueError):
                        suite.check_firefox(xpi, app)


if __name__ == "__main__":
    unittest.main()
