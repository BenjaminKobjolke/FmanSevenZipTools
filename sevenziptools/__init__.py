from fman import submit_task, show_alert, show_prompt, DirectoryPaneCommand, \
                  ABORT, CANCEL, NO, YES
from fman.fs import exists, is_dir, mkdir, move_to_trash, resolve
from fman.url import as_human_readable, join, splitscheme

from .configuration import _CHECK_EXTENSION, _COMPARE_HASH, _COMPRESS_ARGS, \
                            _HASH, _SUPPORTED_EXTENSIONS

from dataclasses import replace
from os.path import basename

from .archive_options import DRIVE_ROOT_WARNING, PASSWORD_REQUIRED_REASON
from .archive_options_dialog import ask_compress_options, ask_extract_password
from .compress_naming import archive_file_name, is_drive_root
from .extract_batch import (
    ExtractFailure,
    ExtractJob,
    destination_name,
    format_extract_summary,
)

from .archive_tasks import (
    ExtractArchives,
    _7zipTaskWithProgress,
    _get_hash,
    _get_opposite_pane,
)

_DESTINATION_DIRECTORY_PROMPT = "Destination directory:"


def _retry_password_jobs(needs_password, failures, warnings):
    retry = False
    while needs_password:
        job = needs_password.pop(0)
        archive_name = basename(job.archive_path)
        password = ask_extract_password(archive_name, retry)
        if password is None:
            failures.append(ExtractFailure(archive_name, PASSWORD_REQUIRED_REASON))
            retry = False
            continue
        still_locked = []
        submit_task(
            ExtractArchives(
                [replace(job, password=password)], [], failures, warnings,
                still_locked,
            )
        )
        retry = bool(still_locked)
        needs_password[:0] = still_locked

def _extract_archives(url, source_pane, destination_pane):
    if url:
        urls = [url]
    else:
        urls = source_pane.get_selected_files()
        if not urls:
            cursor_file = source_pane.get_file_under_cursor()
            urls = [cursor_file] if cursor_file else []
    if not urls:
        return

    destination_url = destination_pane.get_path()
    destination_scheme, _ = splitscheme(resolve(destination_url))
    if destination_scheme != 'file://':
        show_alert("Can't extract to %s, aborting!" % destination_scheme)
        return

    skipped = []
    failures = []
    warnings = []
    planned = []
    claimed_names = set()

    for archive_url in urls:
        file_name = basename(archive_url)
        if is_dir(archive_url):
            skipped.append(file_name)
            continue

        if _CHECK_EXTENSION:
            new_dir_name = destination_name(file_name, _SUPPORTED_EXTENSIONS)
            if new_dir_name is None:
                skipped.append(file_name)
                continue
        else:
            extension = file_name.rfind('.')
            if extension >= 0:
                new_dir_name = file_name[:extension]
            else:
                message = "Archive has no extension.\n"
                message += "Click 'YES' to enter a name "
                message += "for the destination directory.\n"
                message += "Click 'NO' to use the archive name.\n"
                message += "Click 'ABORT' to skip this archive."
                choice = show_alert(
                    message,
                    buttons=YES | NO | ABORT,
                    default_button=ABORT,
                )

                if choice == YES:
                    new_dir_name, ok = show_prompt(
                        _DESTINATION_DIRECTORY_PROMPT, default=file_name
                    )
                    if not (new_dir_name and ok):
                        continue
                elif choice == NO:
                    new_dir_name = file_name
                else:
                    continue

        skip_archive = False
        while True:
            new_dir_url = join(destination_url, new_dir_name)
            if not exists(new_dir_url) and new_dir_name not in claimed_names:
                break

            message = new_dir_name + " already exists!\n"
            message += "Click 'YES' to enter a different name.\n"
            message += "Click 'NO' to skip this archive.\n"
            message += "Click 'ABORT' to cancel all."
            choice = show_alert(
                message,
                buttons=YES | NO | ABORT,
                default_button=ABORT,
            )
            if choice == YES:
                entered_name, ok = show_prompt(
                    _DESTINATION_DIRECTORY_PROMPT, default=new_dir_name
                )
                if not (entered_name and ok):
                    continue
                new_dir_name = entered_name
            elif choice == NO:
                skip_archive = True
                break
            else:
                return

        if skip_archive:
            continue
        claimed_names.add(new_dir_name)
        planned.append((archive_url, file_name, new_dir_name))

    jobs = []
    for archive_url, file_name, new_dir_name in planned:
        new_dir_url = join(destination_url, new_dir_name)
        try:
            mkdir(new_dir_url)
        except (FileNotFoundError, NotImplementedError):
            failures.append(
                ExtractFailure(
                    file_name,
                    "Failed to create directory '" + new_dir_name + "'.",
                )
            )
            continue
        jobs.append(
            ExtractJob(
                as_human_readable(archive_url),
                as_human_readable(new_dir_url),
            )
        )

    needs_password = []
    submit_task(ExtractArchives(jobs, skipped, failures, warnings, needs_password))
    _retry_password_jobs(needs_password, failures, warnings)
    summary = format_extract_summary(failures, skipped, warnings)
    if summary:
        show_alert(summary)


class ExtractToOpposite(DirectoryPaneCommand):
    def __call__(self, url=None):
        destination_pane = _get_opposite_pane(self.pane)
        _extract_archives(url, self.pane, destination_pane)


class ExtractHere(DirectoryPaneCommand):
    def __call__(self, url=None):
        _extract_archives(url, self.pane, self.pane)
class CreateArchive(_7zipTaskWithProgress):
    def __init__(self, zip_path, src_path, option_args, sources):
        super().__init__('Compressing ' + basename(zip_path), size=100)
        self._zip_path = zip_path
        self._cwd = src_path
        self._option_args = option_args
        # Absolute paths: 7-Zip stores each relative to its parent folder.
        self._sources = sources
    def __call__(self):
        # Dialog options come after the user's compress args so its -mx wins.
        args = _COMPRESS_ARGS + self._option_args + [self._zip_path]
        self.run_7zip_with_progress(args + self._sources, cwd=self._cwd)

class CompressToOpposite(DirectoryPaneCommand):
    def __call__(self, url=None):

        sourceDirUrl = self.pane.get_path()
        sourceDir = as_human_readable(sourceDirUrl)
        selected = [url] if url else self.pane.get_selected_files()
        sources = [as_human_readable(item) for item in selected] or ['.']
        if len(selected) == 1:
            archiveName = archive_file_name(sources[0], not is_dir(selected[0]))
        else:
            archiveName = archive_file_name(sourceDir)

        oppositePane = _get_opposite_pane(self.pane)
        oppositePaneUrl = oppositePane.get_path()

        archiveUrl = join(oppositePaneUrl, archiveName)
        archive = as_human_readable(archiveUrl)

        if not selected and is_drive_root(sourceDir):
            choice = show_alert(DRIVE_ROOT_WARNING.format(path=sourceDir),
                                buttons = YES | CANCEL,
                                default_button = CANCEL)
            if choice != YES:
                return

        # Ask first: cancelling must not leave the old archive in the trash.
        options = ask_compress_options(archiveName)
        if options is None:
            return

        if exists(archiveUrl):

            if is_dir(archiveUrl):
                message = archiveName + " exists and is a directory, aborting!"
                show_alert(message)
                return

            choice = show_alert("Archive exists!\nReplace?",
                                buttons = YES | CANCEL,
                                default_button = CANCEL)
            if choice == YES:
                try:
                    move_to_trash(archiveUrl)
                except NotImplementedError:
                    show_alert("Failed to delete archive, aborting!")
                    return

            elif choice == CANCEL:
                return

        submit_task(
            CreateArchive(archive, sourceDir, options.to_7zip_args(), sources)
        )
        oppositePane.reload()

        return

class GetHash(DirectoryPaneCommand):
    def __call__(self, url=None):

        if url is None:
            workingFile = self.pane.get_file_under_cursor()
            if workingFile:
                url = workingFile

        hash = _get_hash(url, hash_type=_HASH)

        if hash:
            show_alert(hash)

        return

class CompareFiles(DirectoryPaneCommand):
    def __call__(self, url=None):

        if url is None:
            workingFile = self.pane.get_file_under_cursor()
            if workingFile:
                url = workingFile

        oppositePane = _get_opposite_pane(self.pane)
        oppositePaneUrl = oppositePane.get_file_under_cursor()

        # Considering names isn't practical when comparing directories because
        #  it results in a mismatch if only the names of the directories
        #  being compared differ.
#        if is_dir(url) and is_dir(oppositePaneUrl):
#            considerNames=True
#        else:
#            considerNames=False
        considerNames=False

        thisHash = _get_hash(url, hash_type=_COMPARE_HASH,
                             consider_names=considerNames)
        thatHash = _get_hash(oppositePaneUrl, hash_type=_COMPARE_HASH,
                             consider_names=considerNames)

        if thisHash == thatHash:
            show_alert("Files match.")
        else:
            show_alert("Files differ.")

        return
