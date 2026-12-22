"""INVARIANT 6: manifest SHA-256 computed on LF-normalized bytes.

Port of 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_manifest_sha256.py.ref
with one documented removal:

  * The original 5th test (test_december_8_partial_recovery_keeps_published_hashes)
    reads private reports/ict3_{london,newyork}/snapshots/2026-12-08/<snapshot>
    manifests and asserts their published hashes. That is market/recovery data
    and private paths: it cannot run offline here and must not enter Git. It is
    NOT ported; the four synthetic invariants below keep the manifest contract
    (LF normalization, corruption detection, CRLF stored vs LF hashed).

Changes: pytest.mark.parametrize -> plain methods, `helpers` -> helpers_synthetic.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
import tempfile
import unittest
from pathlib import Path

from helpers_synthetic import (
    build_manifest,
    normalize_lf,
    render_bundle,
    sandbox_dir,
    sha256,
    verify_manifest,
    write_bundle,
    make_bundle,
)


class TestManifestSha256(unittest.TestCase):
    def test_manifest_hash_matches_lf_normalized_bytes(self):
        bundle = make_bundle()
        with sandbox_dir() as root:
            result = write_bundle(bundle, root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(verify_manifest(root, manifest), [])
            for entry in manifest["files"]:
                data = (root / entry["path"]).read_bytes()
                self.assertEqual(entry["sha256"], sha256(normalize_lf(data)))
                self.assertEqual(entry["bytes"], len(normalize_lf(data)))
            self.assertEqual(
                result["hashes"]["manifest.json"],
                sha256((root / "manifest.json").read_bytes()),
            )

    def test_crlf_file_verifies_after_lf_normalization(self):
        bundle = make_bundle()
        files = render_bundle(bundle)
        manifest = build_manifest(files, bundle)
        with sandbox_dir() as root:
            for path, data in files.items():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                # Deliberately store CRLF on disk; manifest was built over LF.
                target.write_bytes(data.replace(b"\n", b"\r\n"))
            self.assertEqual(verify_manifest(root, manifest), [])

    def test_raw_crlf_hash_does_not_match_manifest(self):
        bundle = make_bundle()
        files = render_bundle(bundle)
        manifest = build_manifest(files, bundle)
        entry = next(e for e in manifest["files"] if e["path"] == "snapshot.json")
        raw_crlf = files["snapshot.json"].replace(b"\n", b"\r\n")
        self.assertNotEqual(sha256(raw_crlf), entry["sha256"])
        self.assertEqual(sha256(normalize_lf(raw_crlf)), entry["sha256"])

    def test_corrupted_checksum_is_detected(self):
        bundle = make_bundle()
        with sandbox_dir() as root:
            result = write_bundle(bundle, root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            target = root / "data_quality.json"
            target.write_bytes(target.read_bytes().replace(b"PASSED", b"FAILED"))
            errors = verify_manifest(root, manifest)
            self.assertTrue(errors)
            self.assertTrue(any("data_quality.json" in e for e in errors))
            self.assertNotEqual(
                result["hashes"]["data_quality.json"], sha256(target.read_bytes())
            )


if __name__ == "__main__":
    unittest.main()