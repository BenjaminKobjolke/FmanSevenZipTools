r"""Compress selected items by absolute path, the way CreateArchive runs 7-Zip.

fman prefixes absolute paths with \\?\ on Windows. Skipped when no 7z is on PATH.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SEVEN_ZIP = shutil.which("7z")


@unittest.skipUnless(SEVEN_ZIP, "7z is not on PATH")
class CompressSelectionIntegrationTests(unittest.TestCase):
    def test_selected_folder_is_stored_relative_to_its_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "src" / "project"
            folder.mkdir(parents=True)
            (folder / "a.txt").write_text("hello")
            (root / "src" / "other.txt").write_text("not selected")
            operand = str(folder)
            if os.name == "nt":
                operand = "\\\\?\\" + operand
            archive = root / "project.7z"

            subprocess.run(
                [SEVEN_ZIP, "a", str(archive), operand],
                cwd=root / "src",
                stdout=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                check=True,
                timeout=60,
            )
            listing = subprocess.run(
                [SEVEN_ZIP, "l", "-slt", str(archive)],
                stdout=subprocess.PIPE,
                check=True,
                timeout=60,
            ).stdout.decode("utf-8", "replace")

        paths = [
            line[len("Path = "):]
            for line in listing.splitlines()
            if line.startswith("Path = ")
        ][1:]  # the first Path is the archive itself
        self.assertEqual(
            sorted(["project", os.path.join("project", "a.txt")]), sorted(paths)
        )


if __name__ == "__main__":
    unittest.main()
