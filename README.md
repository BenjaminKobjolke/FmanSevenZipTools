# SevenZipTools

A fork of https://github.com/kairanaquazi/SevenZipTools2

A plugin for [fman](https://fman.io) that replicates a few of 7-zip's context menu functions.

## Testing

This plugin has only been tested on Windows 10 64-bit.

## Commands added:

### Extract here

“Extract here” and “Extract to opposite” extract every selected archive. If no files are
selected, they extract the archive under the cursor. When a destination folder already exists,
choose a new name, skip that archive, or cancel the whole batch. Extraction continues after an
archive fails, then one summary lists failures and selected files or folders that were skipped
because they are not archives.

#### Password-protected archives

When an archive needs a password, or the password was wrong, a password dialog opens for that
archive and extraction retries with it. Press Esc to skip the archive; the summary then lists
it as “Password required.”

### Compress to opposite

“Compress to opposite” packs the selected files and folders into a `.7z` archive in the
other pane. The archive name depends on the selection:

- One folder: `<folder name>.7z`.
- One file: `<file name without extension>.7z`.
- Several items: `<current folder name>.7z`.
- Nothing selected: the whole current folder, named `<current folder name>.7z`. At a drive
  root such as `D:\`, the archive is `D.7z`, and the plugin first asks
  “Compress the whole drive D:\?”.

While 7-Zip scans the source, the progress dialog shows the number of files found so far.
After that it shows the current file. Both show the elapsed time.
Details: [docs/COMPRESS_SELECTION_AND_PROGRESS.md](docs/COMPRESS_SELECTION_AND_PROGRESS.md).

Before it starts, a dialog asks for:

- **Level**: Store (0), Fastest (1), Fast (3), Normal (5, default), Maximum (7) or Ultra (9).
- **Password** and **Repeat**: optional. With a password, the contents and the file names are
  encrypted.

### Dialog keys

Both dialogs work without a mouse:

| Key | Action |
|---|---|
| Tab / Shift+Tab | Next / previous field |
| Up / Down | Change the level |
| Alt+L / Alt+P / Alt+R | Jump to Level / Password / Repeat |
| Alt+S | Show or hide the password |
| Enter | OK |
| Esc | Cancel |

The password is passed to 7-Zip on its command line, so other programs on this computer can
read it from the process list while 7-Zip runs.

Details: [docs/COMPRESSION_AND_PASSWORD_DIALOG.md](docs/COMPRESSION_AND_PASSWORD_DIALOG.md).

## Tests

```
python -m unittest discover -s tests -v
```

`tests/test_password_integration.py` runs a real 7-Zip and is skipped when `7z` is not on PATH.
