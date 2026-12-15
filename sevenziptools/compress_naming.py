"""Name the archive for a compressed file or folder, including drive roots."""

from os.path import basename, splitdrive, splitext

ARCHIVE_EXTENSION = ".7z"


def is_drive_root(path: str) -> bool:
    return splitdrive(path)[1].strip("/\\") == ""


def archive_file_name(source: str, is_file: bool = False) -> str:
    drive, rest = splitdrive(source)
    # basename("D:") is "D:", and a colon in an NTFS name opens a data stream.
    # basename() returns "" for a UNC root, so take the share name by hand.
    drive_name = drive.rstrip(":").replace("/", "\\").rsplit("\\", 1)[-1]
    name = basename(rest.rstrip("/\\")) or drive_name
    if is_file:
        name = splitext(name)[0]
    return name + ARCHIVE_EXTENSION
