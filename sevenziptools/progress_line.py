"""Turn 7-Zip -bsp1 output lines into progress values and dialog text."""

import re
from dataclasses import dataclass

# ' 12% 3 + dir\file.bin'; the \r appears on Windows only.
_PERCENT_LINE = re.compile(r"\r? *(\d{1,3})%(?: \d+)?(?: \S (.*))?")
# ' 21M 3141 Scan  .\dir\' while 7-Zip lists the source before any percent.
_SCAN_LINE = re.compile(r"\r? *(\d+)M(?: (\d+))? Scan ")

SCAN_TEXT = "Scanning: {files} files, {size} MB"


@dataclass(frozen=True)
class ProgressUpdate:
    percent: int | None
    text: str


def parse_progress_line(line: str) -> ProgressUpdate | None:
    match = _PERCENT_LINE.match(line)
    if match:
        return ProgressUpdate(int(match.group(1)), (match.group(2) or "").rstrip())
    match = _SCAN_LINE.match(line)
    if match:
        files = match.group(2) or "0"
        return ProgressUpdate(None, SCAN_TEXT.format(files=files, size=match.group(1)))
    return None


def format_elapsed(seconds: float) -> str:
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02}:{secs:02}"
    return f"{minutes}:{secs:02}"
