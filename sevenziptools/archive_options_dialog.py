"""Keyboard-driven Qt dialogs that ask for compression options or a password.

Every field has an Alt+letter shortcut, Tab moves between fields, Enter
confirms and Esc cancels.
"""

from fman.impl.util.qt.thread import run_in_main_thread
from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
)

from .archive_options import (
    COMPRESS_DIALOG_TITLE,
    COMPRESSION_LEVELS,
    DEFAULT_COMPRESSION_LEVEL,
    EXTRACT_DIALOG_TITLE,
    LEVEL_LABEL,
    PASSWORD_LABEL,
    PASSWORD_MISMATCH_MESSAGE,
    REPEAT_PASSWORD_LABEL,
    SHOW_PASSWORD_LABEL,
    WRONG_PASSWORD_MESSAGE,
    CompressOptions,
)

_ERROR_TEXT_COLOR = "#e05252"


class _OptionsDialog(QDialog):
    def __init__(
        self, title: str, with_level: bool, with_repeat: bool, message: str = ""
    ) -> None:
        super().__init__(QApplication.activeWindow())
        self.setWindowTitle(title)
        layout = QFormLayout(self)

        # Widgets are created in tab order: level, password, repeat, show, buttons.
        self._level = None
        if with_level:
            self._level = QComboBox()
            for label, level in COMPRESSION_LEVELS:
                self._level.addItem(f"{level} - {label}", level)
            self._level.setCurrentIndex(
                self._level.findData(DEFAULT_COMPRESSION_LEVEL)
            )
            layout.addRow(LEVEL_LABEL, self._level)

        self._password_fields = [self._add_password_row(layout, PASSWORD_LABEL)]
        if with_repeat:
            self._password_fields.append(
                self._add_password_row(layout, REPEAT_PASSWORD_LABEL)
            )

        show_password = QCheckBox(SHOW_PASSWORD_LABEL)
        show_password.toggled.connect(self._show_passwords)
        layout.addRow(show_password)

        self._message = QLabel(message)
        self._message.setStyleSheet(f"color: {_ERROR_TEXT_COLOR}")
        self._message.setVisible(bool(message))
        layout.addRow(self._message)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._accept_if_valid)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        (self._level or self._password_fields[0]).setFocus()

    @staticmethod
    def _add_password_row(layout: QFormLayout, label: str) -> QLineEdit:
        field = QLineEdit()
        field.setEchoMode(QLineEdit.Password)
        layout.addRow(label, field)
        return field

    def _show_passwords(self, visible: bool) -> None:
        mode = QLineEdit.Normal if visible else QLineEdit.Password
        for field in self._password_fields:
            field.setEchoMode(mode)

    def _accept_if_valid(self) -> None:
        texts = {field.text() for field in self._password_fields}
        if len(texts) > 1:
            self._message.setText(PASSWORD_MISMATCH_MESSAGE)
            self._message.setVisible(True)
            self._password_fields[0].setFocus()
            self._password_fields[0].selectAll()
            return
        self.accept()

    def level(self) -> int:
        return self._level.currentData() if self._level else DEFAULT_COMPRESSION_LEVEL

    def password(self) -> str:
        return self._password_fields[0].text()


@run_in_main_thread
def ask_compress_options(archive_name: str) -> CompressOptions | None:
    """Ask for the compression level and an optional password."""
    dialog = _OptionsDialog(
        COMPRESS_DIALOG_TITLE.format(name=archive_name),
        with_level=True,
        with_repeat=True,
    )
    if dialog.exec_() != QDialog.Accepted:
        return None
    return CompressOptions(level=dialog.level(), password=dialog.password())


@run_in_main_thread
def ask_extract_password(archive_name: str, retry: bool) -> str | None:
    """Ask for the password of an encrypted archive; None means cancel."""
    dialog = _OptionsDialog(
        EXTRACT_DIALOG_TITLE.format(name=archive_name),
        with_level=False,
        with_repeat=False,
        message=WRONG_PASSWORD_MESSAGE if retry else "",
    )
    if dialog.exec_() != QDialog.Accepted:
        return None
    return dialog.password()
