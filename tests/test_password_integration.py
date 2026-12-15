"""Run the password arguments against a real 7-Zip, the way fman starts it.

fman discards stderr and closes stdin when no stdin text is given, so the
tests do the same. Skipped when no 7z is on PATH.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from module_loader import load_module

archive_options = load_module("archive_options")
seven_zip_errors = load_module("seven_zip_errors")
SEVEN_ZIP = shutil.which("7z")


@unittest.skipUnless(SEVEN_ZIP, "7z is not on PATH")
class PasswordIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        source = self.root / "src"
        source.mkdir()
        (source / "a.txt").write_text("hello")
        self.archive = self.root / "test.7z"
        options = archive_options.CompressOptions(level=9, password="pw1")
        returncode, _ = self._run(
            ["a", *options.to_7zip_args(), str(self.archive), "."], cwd=source
        )
        self.assertEqual(0, returncode)

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, args, cwd=None):
        process = subprocess.run(
            [SEVEN_ZIP, "-bsp1", *args],
            cwd=cwd or self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            timeout=60,
        )
        return process.returncode, process.stdout.decode("utf-8", "replace")

    def _extract(self, password):
        args = ["x", str(self.archive), "-o" + str(self.root / "out")]
        args += archive_options.EXTRACT_SWITCHES
        args += archive_options.password_args(password)
        return self._run(args)

    def test_missing_password_fails_as_password_failure(self):
        returncode, output = self._extract("")

        self.assertNotEqual(0, returncode)
        self.assertTrue(seven_zip_errors.is_password_failure(output))

    def test_wrong_password_fails_as_password_failure(self):
        returncode, output = self._extract("bad")

        self.assertNotEqual(0, returncode)
        self.assertTrue(seven_zip_errors.is_password_failure(output))

    def test_right_password_extracts(self):
        returncode, output = self._extract("pw1")

        self.assertEqual(0, returncode, output)
        self.assertEqual("hello", (self.root / "out" / "a.txt").read_text())

    def test_file_names_are_encrypted(self):
        _, listing = self._run(["l", str(self.archive), "-bse1"])

        self.assertNotIn("a.txt", listing)
        self.assertTrue(seven_zip_errors.is_password_failure(listing))


if __name__ == "__main__":
    unittest.main()
