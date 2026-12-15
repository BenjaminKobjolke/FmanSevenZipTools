import unittest

from module_loader import load_module

archive_options = load_module("archive_options")


class CompressOptionsTests(unittest.TestCase):
    def test_level_only_without_password(self):
        options = archive_options.CompressOptions(level=9, password="")

        self.assertEqual(["-mx9"], options.to_7zip_args())

    def test_password_encrypts_data_and_file_names(self):
        options = archive_options.CompressOptions(level=5, password="s3cret")

        self.assertEqual(
            ["-mx5", "-ps3cret", "-mhe=on"], options.to_7zip_args()
        )

    def test_default_level_is_normal(self):
        self.assertEqual(5, archive_options.DEFAULT_COMPRESSION_LEVEL)
        levels = [level for _, level in archive_options.COMPRESSION_LEVELS]
        self.assertIn(archive_options.DEFAULT_COMPRESSION_LEVEL, levels)


class PasswordArgsTests(unittest.TestCase):
    def test_empty_password_passes_no_switch(self):
        # A bare -p would make 7-Zip read the password from stdin.
        self.assertEqual([], archive_options.password_args(""))

    def test_password_is_appended(self):
        self.assertEqual(["-pabc"], archive_options.password_args("abc"))


if __name__ == "__main__":
    unittest.main()
