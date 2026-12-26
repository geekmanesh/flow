"""Main application window and navigation shell."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QResizeEvent, QShortcut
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
from flow.presentation.components.feedback import Toast
from flow.presentation.components.widgets import scroll_page, search_field, styled_button
from flow.presentation.context import AppContext
from flow.presentation.pages.accounts import AccountsPage
from flow.presentation.pages.overview import OverviewPage
from flow.presentation.pages.settings import SettingsPage
from flow.presentation.pages.transactions import TransactionsPage

_PAGES = (
    ("overview", "Overview", "O"),
    ("accounts", "Accounts", "A"),
    ("transactions", "Transactions", "T"),
    ("settings", "Settings", "S"),
)


class MainWindow(QMainWindow):
    """Primary desktop window for flow."""

    def __init__(self, context: AppContext) -> None:
        super().__init__()
        self._context = context
        self._collapsed = False
        self.setWindowTitle("flow")
        self.setMinimumSize(960, 640)
        self.resize(1200, 800)

        root = QWidget(self)
        root.setObjectName("shellRoot")
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        self._sidebar = QFrame()
        self._sidebar.setObjectName("sidebar")
        self._sidebar.setFixedWidth(220)
        side_layout = QVBoxLayout(self._sidebar)
        side_layout.setContentsMargins(16, 20, 16, 20)
        side_layout.setSpacing(6)
        self._brand = QLabel("flow")
        self._brand.setObjectName("brand")
        self._caption = QLabel("Local finance")
        self._caption.setObjectName("muted")
        side_layout.addWidget(self._brand)
        side_layout.addWidget(self._caption)
        side_layout.addSpacing(18)

        self._nav: dict[str, QPushButton] = {}
        self._nav_labels: dict[str, str] = {}
        self._nav_marks: dict[str, str] = {}
        for key, label, mark in _PAGES:
            button = styled_button(label, f"nav{label}", kind="nav")
            button.setToolTip(label)
            button.clicked.connect(lambda _checked=False, page=key: self.show_page(page))
            side_layout.addWidget(button)
            self._nav[key] = button
            self._nav_labels[key] = label
            self._nav_marks[key] = mark
        side_layout.addStretch(1)
        self._version = QLabel(f"Version {__version__}")
        self._version.setObjectName("muted")
        side_layout.addWidget(self._version)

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
        self._page_hosts: dict[str, QWidget] = {}
        for key, page in self._pages.items():
            host = scroll_page(page)
            self._stack.addWidget(host)
            self._page_hosts[key] = host

        self._overview.bind_actions(
            create_account=self.create_account,
            create_transaction=self.create_transaction,
            open_accounts=lambda: self.show_page("accounts"),
            open_transactions=lambda: self.show_page("transactions"),
        )
        self._accounts.set_changed_handler(self.refresh)
        self._transactions.set_changed_handler(self.refresh)
        self._transactions.set_open_accounts_handler(lambda: self.show_page("accounts"))
        self._settings.set_changed_handler(self.refresh)

        topbar = QFrame()
        topbar.setObjectName("topbar")
        top_layout = QHBoxLayout(topbar)
        top_layout.setContentsMargins(16, 12, 20, 12)
        top_layout.setSpacing(12)
        self._collapse = styled_button("☰", "collapseSidebar", kind="icon")
        self._collapse.setToolTip("Collapse sidebar (Ctrl+B)")
        self._collapse.setAccessibleName("Collapse sidebar")
        self._search = search_field("globalSearch", "Search accounts and transactions")
        self._search.setMaximumWidth(420)
        top_layout.addWidget(self._collapse)
        top_layout.addWidget(self._search, 1)
        top_layout.addStretch(1)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(topbar)
        content_layout.addWidget(self._stack, 1)

        shell.addWidget(self._sidebar)
        shell.addWidget(content, 1)
        self.setCentralWidget(root)

        status_bar = QStatusBar(self)
        status_bar.showMessage("Local storage  ·  Ready")
        self.setStatusBar(status_bar)

        self._toast = Toast(root)

        self._collapse.clicked.connect(self.toggle_sidebar)
        self._search.returnPressed.connect(self._run_search)
        QShortcut(QKeySequence("Ctrl+N"), self, self.create_transaction)
        QShortcut(QKeySequence("Ctrl+Shift+N"), self, self.create_account)
        QShortcut(QKeySequence("Ctrl+K"), self, self._focus_search)
        QShortcut(QKeySequence("Ctrl+B"), self, self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+1"), self, lambda: self.show_page("overview"))
        QShortcut(QKeySequence("Ctrl+2"), self, lambda: self.show_page("accounts"))
        QShortcut(QKeySequence("Ctrl+3"), self, lambda: self.show_page("transactions"))
        QShortcut(QKeySequence("Ctrl+4"), self, lambda: self.show_page("settings"))

        self.show_page("overview")

    def show_page(self, name: str) -> None:
        self._stack.setCurrentWidget(self._page_hosts[name])
        for key, button in self._nav.items():
            button.setProperty("active", "true" if key == name else "false")
            button.style().unpolish(button)
            button.style().polish(button)
        self.refresh()

    def refresh(self, message: str | None = None) -> None:
        self._overview.refresh()
        self._accounts.refresh()
        self._transactions.refresh()
        self._settings.refresh()
        status_bar = self.statusBar()
        if status_bar is not None:
            status_bar.showMessage("Local storage  ·  Ready")
        if message:
            self._toast.show_message(message)

    def create_account(self) -> None:
        self.show_page("accounts")
        self._accounts.create_account()

    def create_transaction(self) -> None:
        self.show_page("transactions")
        self._transactions.create_transaction()

    def toggle_sidebar(self) -> None:
        self._collapsed = not self._collapsed
        self._sidebar.setFixedWidth(72 if self._collapsed else 220)
        self._brand.setVisible(not self._collapsed)
        self._caption.setVisible(not self._collapsed)
        self._version.setVisible(not self._collapsed)
        for key, button in self._nav.items():
            button.setProperty("collapsed", "true" if self._collapsed else "false")
            button.setText(self._nav_marks[key] if self._collapsed else self._nav_labels[key])
            button.style().unpolish(button)
            button.style().polish(button)
        self._collapse.setToolTip(
            "Expand sidebar (Ctrl+B)" if self._collapsed else "Collapse sidebar (Ctrl+B)"
        )

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if self._toast.isVisible():
            self._toast.show_message(self._toast.text())

    def _focus_search(self) -> None:
        self._search.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self._search.selectAll()

    def _run_search(self) -> None:
        query = self._search.text().strip()
        if not query:
            return
        self._accounts.set_search(query)
        self._transactions.set_search(query)
        account_hits = [
            account
            for account in self._context.accounts.list(include_archived=True)
            if query.lower() in account.name.lower()
        ]
        if account_hits and not self._transactions_match(query):
            self.show_page("accounts")
            return
        self.show_page("transactions")

    def _transactions_match(self, query: str) -> bool:
        needle = query.lower()
        accounts = {
            str(account.id): account.name.lower()
            for account in self._context.accounts.list(include_archived=True)
        }
        for transaction in self._context.transactions.history():
            if needle in transaction.description.lower() or needle in transaction.notes.lower():
                return True
            source = accounts.get(str(transaction.source_account_id or ""), "")
            destination = accounts.get(str(transaction.destination_account_id or ""), "")
            if needle in source or needle in destination:
                return True
        return False
