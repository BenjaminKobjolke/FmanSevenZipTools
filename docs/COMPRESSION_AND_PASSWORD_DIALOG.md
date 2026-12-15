# Compression Level and Password Dialog

You can set the compression level and an archive password in a dialog that works without a mouse.

## Commands that show a dialog

| Palette entry | Dialog | When |
|---|---|---|
| Compress to opposite | Level, Password, Repeat | Every run, before compressing |
| Extract here | Password | Only when 7-Zip reports a missing or wrong password |
| Extract to opposite | Password | Only when 7-Zip reports a missing or wrong password |

Get hash and Compare files are unchanged. fman's own "Pack here" (`PackHere` in the fman Core
plugin) is a different command and does not use this dialog.

## Using the dialog

### Compress to opposite

- **Level**: Store (0), Fastest (1), Fast (3), Normal (5, default), Maximum (7), Ultra (9).
- **Password** and **Repeat**: optional. If the two do not match, the dialog shows
  "The passwords do not match." below the fields and stays open.
- With a password, the archive is encrypted and its file names are hidden (`-mhe=on`).
- The dialog opens before the "Archive exists! Replace?" question. Cancelling it therefore never
  moves an existing archive to the trash.

### Extract here / Extract to opposite

Extraction runs without asking. If an archive needs a password, or the password was wrong, a
password dialog opens for that archive and extraction tries again. After a wrong password the
dialog says "Wrong password, try again." Esc skips the archive; the end summary lists it as
"Password required." The other archives in the selection are not affected.

### Keys

| Key | Action |
|---|---|
| Tab / Shift+Tab | Next / previous field |
| Up / Down | Change the level |
| Alt+L / Alt+P / Alt+R | Jump to Level / Password / Repeat |
| Alt+S | Show or hide the password |
| Enter | OK |
| Esc | Cancel |

The tab order is Level, Password, Repeat, Show password, OK, Cancel. Focus starts on Level, or
on Password in the extract dialog.

## How it works

| File | Role |
|---|---|
| `sevenziptools/archive_options.py` | Pure values: levels, `CompressOptions.to_7zip_args()`, `password_args()`, `EXTRACT_SWITCHES`, UI strings |
| `sevenziptools/archive_options_dialog.py` | Qt dialog (`_OptionsDialog`) and `ask_compress_options()`, `ask_extract_password()` |
| `sevenziptools/seven_zip_errors.py` | `is_password_failure()` detects password errors in 7-Zip output |
| `sevenziptools/archive_tasks.py` | `ExtractArchives` passes the password and collects archives that need one in `needs_password` |
| `sevenziptools/__init__.py` | `CompressToOpposite` asks for options; `_retry_password_jobs()` asks for passwords and extracts again |

### 7-Zip arguments

| Case | Arguments |
|---|---|
| Compress | `a <user compress args> -mx<level> [-p<password> -mhe=on] <archive> <selected paths, or .>` |
| Extract | `x <archive> -o<dest> -aoa -bse1 [-p<password>]` |

- The user's `compress args` from `SevenZipTools.json` come first, so the dialog's `-mx` wins.
- `-aoa` overwrites files that a failed attempt with a wrong password left behind.
- `-bse1` sends 7-Zip's error messages to its normal output. fman throws error output away when
  it sends nothing to 7-Zip's input, so without `-bse1` a wrong password produces no message at all.
- `-p` is left out entirely when there is no password. A bare `-p` makes 7-Zip ask for the
  password. Without `-p`, 7-Zip prints `Enter password (will not be echoed):`, finds its input
  closed and fails with exit code 255. It does not hang.

### Password detection

`is_password_failure()` looks for `wrong password` or `enter password`, ignoring case. That covers
every case seen with 7-Zip:

| Archive | Wrong password output | No password output |
|---|---|---|
| `.7z`, file names hidden | `Cannot open encrypted archive. Wrong password?` | `Enter password (will not be echoed):` |
| `.7z` | `ERROR: Data Error in encrypted file. Wrong password? : a.txt` | `Enter password (will not be echoed):` |
| `.zip` | `ERROR: Wrong password : a.txt` | `Enter password (will not be echoed):` |

### Threading

fman runs commands off the GUI thread. The two `ask_*` functions use fman's
`fman.impl.util.qt.thread.run_in_main_thread`. It shows the dialog on the GUI thread and waits for
the answer. `submit_task` runs the task before it returns, so the password retry loop and the
summary come right after it.

## Limitations

- **The password is visible on the command line.** It is passed as `-p<password>`, so other
  programs on this computer can read it from the process list while 7-Zip runs. fman++ avoids
  this by sending the password to 7-Zip's input, but upstream fman cannot do that, and this plugin
  supports both.
- `run_in_main_thread` is internal fman code (`fman.impl`). A future fman release could move it.
- The level list is fixed in code; there is no setting for a different default.

## Tests

```
python -m unittest discover -s tests -v
```

- `tests/test_archive_options.py`: the 7-Zip arguments and the default level.
- `tests/test_seven_zip_errors.py`: password failure detection.
- `tests/test_password_integration.py`: compresses and extracts with a real 7-Zip: no password,
  wrong password, right password, and hidden file names. Skipped when `7z` is not on PATH.

The dialog itself has no automated test. Check it in fman with the keyboard only.
