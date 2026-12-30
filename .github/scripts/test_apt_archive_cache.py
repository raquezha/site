"""Small positive and adversarial fixture tests for optional CI archive reuse."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("apt_archive_cache", Path(__file__).with_name("apt-archive-cache.py"))
cache = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache)


class ValidationTest(unittest.TestCase):
    def setUp(self):
        self.payload = b"fixture only; not a real Debian archive"
        self.filename = "clang_1%3a21.1.6-71_amd64v3.deb"
        self.record = {
            "Package": "clang",
            "Version": "1:21.1.6-71",
            "Architecture": "amd64",
            "Filename": "pool/universe/l/llvm/clang_21.1.6-71_amd64v3.deb",
            "Size": str(len(self.payload)),
            "SHA256": hashlib.sha256(self.payload).hexdigest(),
        }

    def test_exact_epoch_amd64v3(self):
        self.assertTrue(cache.matching_archive(self.filename, self.payload, [self.record]))

    def test_sha_mismatch_with_same_size(self):
        other = bytes([self.payload[0] ^ 1]) + self.payload[1:]
        self.assertFalse(cache.matching_archive(self.filename, other, [self.record]))

    def test_wrong_filename_package(self):
        self.assertFalse(cache.matching_archive(self.filename.replace("clang_", "lld_"), self.payload, [self.record]))

    def test_wrong_version(self):
        self.assertFalse(cache.matching_archive(self.filename.replace("21.1.6", "21.1.7"), self.payload, [self.record]))

    def test_wrong_arch_variant(self):
        self.assertFalse(cache.matching_archive(self.filename.replace("amd64v3", "amd64"), self.payload, [self.record]))

    def test_missing_sha_or_size(self):
        for key in ("SHA256", "Size"):
            self.assertFalse(cache.matching_archive(self.filename, self.payload, [{k: v for k, v in self.record.items() if k != key}]))

    def test_stale_size(self):
        self.assertFalse(cache.matching_archive(self.filename, self.payload, [self.record | {"Size": str(len(self.payload)+1)}]))

    def test_metadata_records(self):
        text = "\n".join(f"{k}: {v}" for k, v in self.record.items())
        text += "\nDescription: example\n  wrapped ignored\n\nPackage: other\nVersion: 1\n"
        self.assertTrue(cache.matching_archive(self.filename, self.payload, cache.records(text)))

    def test_unsafe_name_and_symlink(self):
        self.assertFalse(cache.matching_archive("../" + self.filename, self.payload, [self.record]))
        with tempfile.TemporaryDirectory() as folder:
            real = Path(folder) / self.filename
            real.write_bytes(self.payload)
            link = Path(folder) / self.filename.replace("clang_", "lld_")
            link.symlink_to(real)
            self.assertTrue(cache.eligible(real))
            self.assertFalse(cache.eligible(link))


if __name__ == "__main__":
    unittest.main()
