"""Main application window and navigation shell."""

from __future__ import annotations

from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from flow import __version__
from flow.presentation.components.widgets import styled_button
from flow.presentation.context import AppContext
from flow.presentation.pages.accounts import AccountsPage
from flow.presentation.pages.overview import OverviewPage
from flow.presentation.pages.settings import SettingsPage
from flow.presentation.pages.transactions import TransactionsPage

_PAGES = (
    ("overview", "Overview"),
    ("accounts", "Accounts"),
    ("transactions", "Transactions"),
    ("settings", "Settings"),
)


class MainWindow(QMainWindow):
    """Primary desktop window for flow."""

    def __init__(self, context: AppContext) -> None:
        super().__init__()
        self._context = context
        self.setWindowTitle("flow")
        self.setMinimumSize(960, 640)
        self.resize(1200, 800)

        root = QWidget(self)
        root.setObjectName("shellRoot")
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 20, 16, 20)
        side_layout.setSpacing(6)
        brand = QLabel("flow")
        brand.setObjectName("brand")
        caption = QLabel("Local finance")
        caption.setObjectName("muted")
        side_layout.addWidget(brand)
        side_layout.addWidget(caption)
        side_layout.addSpacing(18)

        self._nav: dict[str, QPushButton] = {}
        for key, label in _PAGES:
            button = styled_button(label, f"nav{label}", kind="nav")
            button.clicked.connect(lambda _checked=False, page=key: self.show_page(page))
            side_layout.addWidget(button)
            self._nav[key] = button
        side_layout.addStretch(1)
        version = QLabel(f"Version {__version__}")
        version.setObjectName("muted")
        side_layout.addWidget(version)

        self._stack = QStackedWidget()
        self._overview = OverviewPage(context)
        self._accounts = AccountsPage(context)
        self._transactions = TransactionsPage(context)
        self._settings = SettingsPage(context)
        self._pages = {
            "overview": self._overview,
            "accounts": self._accounts,
            "transactions": self._transactions,
            "settings": self._settings,
        }
        for page in self._pages.values():
            self._stack.addWidget(page)

        self._overview.bind_actions(
            create_account=self.create_account,
            create_transaction=self.create_transaction,
        )
        self._accounts.set_changed_handler(self.refresh)
        self._transactions.set_changed_handler(self.refresh)
        self._settings.set_changed_handler(self.refresh)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.addWidget(self._stack)

        shell.addWidget(sidebar)
        shell.addWidget(content, 1)
        self.setCentralWidget(root)

        status_bar = QStatusBar(self)
        status_bar.showMessage("Local storage  ·  Ready")
        self.setStatusBar(status_bar)

        QShortcut(QKeySequence("Ctrl+N"), self, self.create_transaction)
        QShortcut(QKeySequence("Ctrl+Shift+N"), self, self.create_account)
        QShortcut(QKeySequence("Ctrl+1"), self, lambda: self.show_page("overview"))
        QShortcut(QKeySequence("Ctrl+2"), self, lambda: self.show_page("accounts"))
        QShortcut(QKeySequence("Ctrl+3"), self, lambda: self.show_page("transactions"))
        QShortcut(QKeySequence("Ctrl+4"), self, lambda: self.show_page("settings"))

        self.show_page("overview")

    def show_page(self, name: str) -> None:
        page = self._pages[name]
        self._stack.setCurrentWidget(page)
        for key, button in self._nav.items():
            button.setProperty("active", "true" if key == name else "false")
            button.style().unpolish(button)
            button.style().polish(button)
        self.refresh()

    def refresh(self) -> None:
        self._overview.refresh()
        self._accounts.refresh()
        self._transactions.refresh()
        self._settings.refresh()
        status_bar = self.statusBar()
        if status_bar is not None:
            status_bar.showMessage("Local storage  ·  Ready")

    def create_account(self) -> None:
        self.show_page("accounts")
        self._accounts.create_account()

    def create_transaction(self) -> None:
        self.show_page("transactions")
        self._transactions.create_transaction()
