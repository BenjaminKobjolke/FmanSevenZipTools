"""Pure values for the compression level and password options."""

from dataclasses import dataclass


COMPRESSION_LEVELS = [
    ("Store", 0),
    ("Fastest", 1),
    ("Fast", 3),
    ("Normal", 5),
    ("Maximum", 7),
    ("Ultra", 9),
]
DEFAULT_COMPRESSION_LEVEL = 5

# -aoa overwrites what an earlier wrong-password attempt left behind.
# -bse1 moves errors to stdout; fman discards stderr when it sends no stdin.
EXTRACT_SWITCHES = ["-aoa", "-bse1"]

COMPRESS_DIALOG_TITLE = "Compress {name}"
EXTRACT_DIALOG_TITLE = "Password for {name}"
LEVEL_LABEL = "&Level:"
PASSWORD_LABEL = "&Password:"
REPEAT_PASSWORD_LABEL = "&Repeat:"
SHOW_PASSWORD_LABEL = "&Show password"
PASSWORD_MISMATCH_MESSAGE = "The passwords do not match."
WRONG_PASSWORD_MESSAGE = "Wrong password, try again."
PASSWORD_REQUIRED_REASON = "Password required."
DRIVE_ROOT_WARNING = "Compress the whole drive {path}?"


def password_args(password: str) -> list[str]:
    # A bare -p would make 7-Zip read the password from stdin; without any -p
    # it prints "Enter password", gets EOF and fails, which we detect.
    return ["-p" + password] if password else []


@dataclass(frozen=True)
class CompressOptions:
    level: int
    password: str

    def to_7zip_args(self) -> list[str]:
        args = [f"-mx{self.level}"]
        if self.password:
            # -mhe=on also hides the file names; the archive is always .7z.
            args += password_args(self.password) + ["-mhe=on"]
        return args
