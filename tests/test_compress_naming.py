import unittest

from module_loader import load_module

compress_naming = load_module("compress_naming")


class IsDriveRootTests(unittest.TestCase):
    def test_roots(self):
        for path in ["D:\\", "D:", "\\\\server\\share", "\\\\server\\share\\", "/"]:
            with self.subTest(path=path):
                self.assertTrue(compress_naming.is_drive_root(path))

    def test_folders(self):
        for path in ["D:\\working", "D:\\working\\", "\\\\server\\share\\dir"]:
            with self.subTest(path=path):
                self.assertFalse(compress_naming.is_drive_root(path))


class ArchiveFileNameTests(unittest.TestCase):
    def test_names(self):
        cases = {
            "D:\\": "D.7z",
            "D:": "D.7z",
            "D:\\working": "working.7z",
            "D:\\working\\": "working.7z",
            "\\\\server\\share": "share.7z",
            "\\\\server\\share\\dir": "dir.7z",
            "/home/x": "x.7z",
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(expected, compress_naming.archive_file_name(path))

    def test_file_loses_its_extension(self):
        self.assertEqual(
            "a.7z", compress_naming.archive_file_name("D:\\x\\a.txt", is_file=True)
        )

    def test_folder_keeps_dots(self):
        self.assertEqual("v1.2.7z", compress_naming.archive_file_name("D:\\x\\v1.2"))


if __name__ == "__main__":
    unittest.main()
