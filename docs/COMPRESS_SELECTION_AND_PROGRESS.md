# Compress Selection and Progress Text

"Compress to opposite" packs the selected files and folders, names the archive after them, and
asks before it packs a whole drive. The progress dialogs for compressing and extracting show
what 7-Zip is doing and how long it has been running.

## What gets packed

| Selection | Packed | Archive name |
|---|---|---|
| One folder | That folder | `<folder name>.7z` |
| One file | That file | `<file name without extension>.7z` |
| Several items | Those items | `<current folder name>.7z` |
| Nothing | The whole current folder | `<current folder name>.7z` |

- The archive is written to the folder shown in the other pane.
- Inside the archive, each item is stored relative to its parent folder: `project\a.txt`, not
  `D:\work\project\a.txt`.
- Folder names keep their dots: `v1.2` gives `v1.2.7z`.

Before this change, the command always packed the current folder and ignored the selection. With
the left pane at `D:\`, it packed the whole drive into `D:.7z`.

## Drive roots

When nothing is selected and the current folder is a drive root (`D:\`, `\\server\share`, `/`):

1. A question asks "Compress the whole drive D:\?". **Cancel** is the default and stops the
   command.
2. After **Yes**, the archive is named after the drive: `D.7z` for `D:\`, `share.7z` for
   `\\server\share`.

The old name, `D:.7z`, was broken. On NTFS, a colon in a file name addresses an alternate data
stream, so it is not a normal file.

## Progress text

7-Zip first scans the source and only then starts packing. While it scans, it reports no
percentage, so for a large source the bar stays at 0% for a long time. The dialog text now shows
each phase:

| Phase | Dialog text |
|---|---|
| Scanning | `Scanning: 3141 files, 21 MB - 0:42` |
| Packing | `dir\file.bin - 1:05` |
| Extracting | `archive.7z - dir\file.bin - 0:05` |

- Elapsed time is shown as `m:ss`, or as `h:mm:ss` from one hour on. It counts from the start of
  the current 7-Zip run, so with several archives it restarts for each one.
- The text is updated whenever 7-Zip prints a progress line, about every 200 ms.
- The percentage still only moves forward. 7-Zip sometimes counts from 0 to 100% twice; only the
  first pass is shown.

## 7-Zip output that is read

fman starts 7-Zip with `-bsp1`, which sends progress to stdout. Each update ends with `\r`.

| Line | Example | Read as |
|---|---|---|
| Scan | ` 21M 3141 Scan  .\Lib\` | size in MB, file count |
| Percent | ` 12% 3 + dir\file.bin` | percent, current path |
| Bare percent | `  0%` | percent, no path |

All other lines, such as headers and blank lines, are ignored.

## Code

| File | Role |
|---|---|
| `sevenziptools/progress_line.py` | Pure: `parse_progress_line()` returns a `ProgressUpdate(percent, text)`; `format_elapsed()` |
| `sevenziptools/compress_naming.py` | Pure: `is_drive_root()`, `archive_file_name(source, is_file)` |
| `sevenziptools/archive_tasks.py` | `_run_7zip(args, progress_offset, label)` sets progress and dialog text; `ExtractArchives` passes the archive name as `label` |
| `sevenziptools/__init__.py` | `CompressToOpposite` reads the selection and asks at drive roots; `CreateArchive` passes the selected absolute paths to 7-Zip, or `.` when nothing is selected |
| `sevenziptools/archive_options.py` | `DRIVE_ROOT_WARNING` string |

The command used:

```
7z a <user compress args> -mx<level> [-p<password> -mhe=on] <archive> <selected paths, or .>
```

It runs with the current folder as the working directory.

## Tests

- `tests/test_progress_line.py`: scan lines with and without a file count, percent lines with
  and without a count and path, ignored lines, elapsed-time format.
- `tests/test_compress_naming.py`: drive roots, UNC shares, trailing separators, a file losing
  its extension, a folder keeping its dots.
- `tests/test_compress_integration.py`: a real 7-Zip packs a selected folder given as an
  absolute `\\?\` path and stores it relative to its parent. The test is skipped when `7z` is
  not on `PATH`.
