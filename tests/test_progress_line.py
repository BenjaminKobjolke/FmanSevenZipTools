import unittest

from module_loader import load_module

progress_line = load_module("progress_line")
parse = progress_line.parse_progress_line
ProgressUpdate = progress_line.ProgressUpdate


class ParseProgressLineTests(unittest.TestCase):
    def test_percent_with_count_and_path(self):
        self.assertEqual(
            ProgressUpdate(12, "dir\\big.bin"), parse(" 12% 3 + dir\\big.bin\n")
        )

    def test_percent_without_count(self):
        self.assertEqual(ProgressUpdate(0, "big.bin"), parse("  0% + big.bin\n"))

    def test_bare_percent(self):
        self.assertEqual(ProgressUpdate(0, ""), parse("  0%\n"))

    def test_windows_carriage_return_prefix(self):
        self.assertEqual(ProgressUpdate(55, "a.txt"), parse("\r 55% 1 + a.txt"))

    def test_scan_line_with_file_count(self):
        self.assertEqual(
            ProgressUpdate(None, "Scanning: 3141 files, 21 MB"),
            parse(" 21M 3141 Scan  .\\Lib\\site-packages\\\n"),
        )

    def test_scan_line_without_file_count(self):
        self.assertEqual(
            ProgressUpdate(None, "Scanning: 0 files, 0 MB"), parse("  0M Scan  .\\\n")
        )

    def test_other_lines_give_none(self):
        for line in [
            "",
            "\n",
            "                \n",
            "Scanning the drive:\n",
            "1 file, 314572800 bytes (300 MiB)\n",
            "Creating archive: D:\\x.7z\n",
        ]:
            with self.subTest(line=line):
                self.assertIsNone(parse(line))


class FormatElapsedTests(unittest.TestCase):
    def test_minutes_and_seconds(self):
        self.assertEqual("0:00", progress_line.format_elapsed(0))
        self.assertEqual("1:15", progress_line.format_elapsed(75.9))

    def test_hours(self):
        self.assertEqual("1:02:05", progress_line.format_elapsed(3725))


if __name__ == "__main__":
    unittest.main()
