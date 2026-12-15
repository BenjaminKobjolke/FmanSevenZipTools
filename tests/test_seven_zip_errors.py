import unittest

from module_loader import load_module

seven_zip_errors = load_module("seven_zip_errors")


class Describe7ZipFailureTests(unittest.TestCase):
    def test_extracts_error_under_errors_section(self):
        output = """7-Zip 26.00
ERRORS:
Unexpected end of archive
Physical Size = 52195795
Characteristics = Local"""

        self.assertEqual(
            "Unexpected end of archive",
            seven_zip_errors.describe_7zip_failure(output, 2),
        )

    def test_extracts_error_line(self):
        output = "ERROR: Wrong password : x.mp4"

        self.assertEqual(
            "ERROR: Wrong password : x.mp4",
            seven_zip_errors.describe_7zip_failure(output, 2),
        )

    def test_ignores_carriage_return_progress_fragments(self):
        output = (
            "Extracting archive: archive.zip\r 14% 4 Open\r"
            "ERRORS:\rUnexpected end of archive\rPhysical Size = 52195795"
        )

        self.assertEqual(
            "Unexpected end of archive",
            seven_zip_errors.describe_7zip_failure(output, 2),
        )

    def test_falls_back_to_exit_code(self):
        self.assertEqual(
            "7-Zip exit code 2",
            seven_zip_errors.describe_7zip_failure("", 2),
        )


class IsPasswordFailureTests(unittest.TestCase):
    def test_wrong_password_error_line(self):
        self.assertTrue(
            seven_zip_errors.is_password_failure("ERROR: Wrong password : x.mp4")
        )

    def test_encrypted_archive_headers(self):
        output = "ERROR: a.7z\nCannot open encrypted archive. Wrong password?"

        self.assertTrue(seven_zip_errors.is_password_failure(output))

    def test_missing_password_prompt(self):
        self.assertTrue(
            seven_zip_errors.is_password_failure(
                "Enter password (will not be echoed):"
            )
        )

    def test_other_error_is_not_a_password_failure(self):
        self.assertFalse(
            seven_zip_errors.is_password_failure("Unexpected end of archive")
        )


if __name__ == "__main__":
    unittest.main()
