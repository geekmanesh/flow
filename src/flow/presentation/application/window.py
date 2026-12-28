"""Main application window and navigation shell."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QKeySequence, QResizeEvent, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from flow import __version__
from flow.presentation.components.feedback import Toast
from flow.presentation.components.widgets import (
    ROW_HEIGHT,
    scroll_page,
    search_field,
    set_button_icon,
    styled_button,
)
from flow.presentation.context import AppContext
from flow.presentation.design.scale import current_scale, next_scale, scaled
from flow.presentation.pages.accounts import AccountsPage
from flow.presentation.pages.overview import OverviewPage
from flow.presentation.pages.settings import SettingsPage
from flow.presentation.pages.transactions import TransactionsPage

_PAGES = (
    ("overview", "Overview", "layout-dashboard"),
    ("accounts", "Accounts", "wallet-cards"),
    ("transactions", "Transactions", "arrow-left-right"),
    ("settings", "Settings", "settings"),
)


class MainWindow(QMainWindow):
    """Primary desktop window for flow."""

    def __init__(self, context: AppContext) -> None:
        super().__init__()
        self._context = context
        self._collapsed = False
        self._auto_collapsed = False
        self._compact = False
        self._applied_search = ""
        self._current_page = "overview"
        self.setWindowTitle("flow")
        self.setMinimumSize(scaled(800), scaled(560))
        self.resize(scaled(1280), scaled(840))

        root = QWidget(self)
        root.setObjectName("shellRoot")
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        self._sidebar = QFrame()
        self._sidebar.setObjectName("sidebar")
        self._sidebar.setFixedWidth(scaled(232))
        side_layout = QVBoxLayout(self._sidebar)
        side_layout.setContentsMargins(scaled(16), scaled(20), scaled(16), scaled(20))
        side_layout.setSpacing(scaled(6))
        self._side_layout = side_layout
        self._brand = QLabel("flow")
        self._brand.setObjectName("brand")
        self._caption = QLabel("Local finance")
        self._caption.setObjectName("muted")
        side_layout.addWidget(self._brand)
        side_layout.addWidget(self._caption)
        side_layout.addSpacing(scaled(18))

        self._nav: dict[str, QPushButton] = {}
        self._nav_labels: dict[str, str] = {}
        self._nav_icons: dict[str, str] = {}
        for key, label, icon_name in _PAGES:
            button = styled_button(label, f"nav{label}", kind="nav")
            button.setToolTip(label)
            button.setAccessibleName(label)
            # Clicking changes page; the focus ring is for keyboard users.
            button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
            button.clicked.connect(lambda _checked=False, page=key: self.show_page(page))
            side_layout.addWidget(button)
            self._nav[key] = button
            self._nav_labels[key] = label
            self._nav_icons[key] = icon_name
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

        self._topbar = QFrame()
        self._topbar.setObjectName("topbar")
        top_layout = QHBoxLayout(self._topbar)
        top_layout.setContentsMargins(scaled(16), scaled(12), scaled(20), scaled(12))
        top_layout.setSpacing(scaled(12))
        self._top_layout = top_layout
        self._collapse = styled_button("", "collapseSidebar", kind="icon")
        self._collapse.setToolTip("Collapse sidebar (Ctrl+B)")
        self._collapse.setAccessibleName("Collapse sidebar")
        self._search = search_field("globalSearch", "Search accounts and transactions")
        self._search.setMaximumWidth(scaled(420))
        top_layout.addWidget(self._collapse)
        top_layout.addWidget(self._search, 1)
        top_layout.addStretch(1)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(self._topbar)
        content_layout.addWidget(self._stack, 1)

        shell.addWidget(self._sidebar)
        shell.addWidget(content, 1)
        self.setCentralWidget(root)

        self._toast = Toast(root)

        self._collapse.clicked.connect(self.toggle_sidebar)
        self._search.returnPressed.connect(self._run_search)
        self._search.textChanged.connect(self._clear_search)
        QShortcut(QKeySequence("Ctrl+N"), self, self.create_transaction)
        QShortcut(QKeySequence("Ctrl+Shift+N"), self, self.create_account)
        QShortcut(QKeySequence("Ctrl+K"), self, self._focus_search)
        QShortcut(QKeySequence("Ctrl+B"), self, self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+1"), self, lambda: self.show_page("overview"))
        QShortcut(QKeySequence("Ctrl+2"), self, lambda: self.show_page("accounts"))
        QShortcut(QKeySequence("Ctrl+3"), self, lambda: self.show_page("transactions"))
        QShortcut(QKeySequence("Ctrl+4"), self, lambda: self.show_page("settings"))
        self._bind_zoom_shortcuts()

        self.show_page("overview")
        self.apply_scale()
        self._stack.setFocus()

    def show_page(self, name: str) -> None:
        self._stack.setCurrentWidget(self._page_hosts[name])
        self._current_page = name
        for key, button in self._nav.items():
            button.setProperty("active", "true" if key == name else "false")
            button.style().unpolish(button)
            button.style().polish(button)
        self.refresh()

    def refresh(self, message: str | None = None) -> None:
        self.apply_scale()
        self._overview.refresh()
        self._accounts.refresh()
        self._transactions.refresh()
        self._settings.refresh()
        if message:
            self._toast.show_message(message)

    def create_account(self) -> None:
        self.show_page("accounts")
        self._accounts.create_account()

    def create_transaction(self) -> None:
        self.show_page("transactions")
        self._transactions.create_transaction()

    def toggle_sidebar(self) -> None:
        self._auto_collapsed = False
        self._set_collapsed(not self._collapsed)

    def zoom_in(self) -> None:
        self._set_scale(next_scale(current_scale(), 1))

    def zoom_out(self) -> None:
        self._set_scale(next_scale(current_scale(), -1))

    def zoom_reset(self) -> None:
        self._set_scale(100)

    def apply_scale(self) -> None:
        """Resize chrome, tables, and page spacing for the current scale."""
        self.setMinimumSize(scaled(800), scaled(560))
        self._sidebar.setFixedWidth(scaled(76) if self._collapsed else scaled(232))
        self._side_layout.setContentsMargins(scaled(16), scaled(20), scaled(16), scaled(20))
        self._side_layout.setSpacing(scaled(6))
        self._top_layout.setContentsMargins(scaled(16), scaled(12), scaled(20), scaled(12))
        self._top_layout.setSpacing(scaled(12))
        self._search.setMaximumWidth(scaled(420))
        for table in self.findChildren(QTableWidget):
            table.verticalHeader().setDefaultSectionSize(scaled(ROW_HEIGHT))
            table.setMinimumHeight(scaled(180))
            table.setIconSize(QSize(scaled(18), scaled(18)))
        self._overview.apply_scale()
        self._accounts.apply_scale()
        self._transactions.apply_scale()
        self._settings.apply_scale()
        self._sync_icons()
        self._sync_responsive_layout()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._sync_responsive_layout()
        if self._toast.isVisible():
            self._toast.show_message(self._toast.text())

    def _bind_zoom_shortcuts(self) -> None:
        zoom_in = QShortcut(self)
        zoom_in.setKeys(
            [
                QKeySequence(QKeySequence.StandardKey.ZoomIn),
                QKeySequence("Ctrl+="),
                QKeySequence("Ctrl++"),
                QKeySequence("Ctrl+Shift+="),
                QKeySequence("Ctrl+Shift++"),
            ]
        )
        zoom_in.setContext(Qt.ShortcutContext.ApplicationShortcut)
        zoom_in.activated.connect(self.zoom_in)
        zoom_out = QShortcut(self)
        zoom_out.setKeys(
            [
                QKeySequence(QKeySequence.StandardKey.ZoomOut),
                QKeySequence("Ctrl+-"),
                QKeySequence("Ctrl+_"),
            ]
        )
        zoom_out.setContext(Qt.ShortcutContext.ApplicationShortcut)
        zoom_out.activated.connect(self.zoom_out)
        zoom_reset = QShortcut(self)
        zoom_reset.setKeys([QKeySequence("Ctrl+0"), QKeySequence("Ctrl+Shift+0")])
        zoom_reset.setContext(Qt.ShortcutContext.ApplicationShortcut)
        zoom_reset.activated.connect(self.zoom_reset)

    def _sync_icons(self) -> None:
        """Redraw shell icons for the current theme, scale, and page."""
        tokens = self._context.theme_tokens()
        size = scaled(20)
        for key, button in self._nav.items():
            color = tokens.accent_soft if key == self._current_page else tokens.text_muted
            gap = 0 if self._collapsed else scaled(8)
            set_button_icon(button, self._nav_icons[key], color, size, gap=gap)
        for button in self.findChildren(QPushButton):
            if button.property("role") == "create":
                button.setIconSize(QSize(scaled(18) + scaled(4), scaled(18)))
        set_button_icon(self._collapse, "panel-left", tokens.text_muted, size)

    def _set_scale(self, scale: int) -> None:
        saved = self._context.settings.set_ui_scale(scale)
        self._context.apply_scale(saved)
        self.refresh(f"Scale {saved}%")

    def _set_collapsed(self, collapsed: bool) -> None:
        self._collapsed = collapsed
        self._sidebar.setFixedWidth(scaled(76) if collapsed else scaled(232))
        self._brand.setVisible(not collapsed)
        self._caption.setVisible(not collapsed)
        self._version.setVisible(not collapsed)
        for key, button in self._nav.items():
            button.setProperty("collapsed", "true" if collapsed else "false")
            button.setText("" if collapsed else self._nav_labels[key])
            button.style().unpolish(button)
            button.style().polish(button)
        self._sync_icons()
        self._collapse.setToolTip(
            "Expand sidebar (Ctrl+B)" if collapsed else "Collapse sidebar (Ctrl+B)"
        )

    def _sync_responsive_layout(self) -> None:
        compact = self.width() < scaled(1040)
        # React only when crossing the breakpoint so a manual toggle is kept.
        if compact != self._compact:
            self._compact = compact
            if compact and not self._collapsed:
                self._auto_collapsed = True
                self._set_collapsed(True)
            elif not compact and self._auto_collapsed:
                self._auto_collapsed = False
                self._set_collapsed(False)
        self._overview.relayout_metrics()

    def _focus_search(self) -> None:
        self._search.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self._search.selectAll()

    def _run_search(self) -> None:
        query = self._search.text().strip()
        if not query:
            return
        self._applied_search = query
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

    def _clear_search(self, text: str) -> None:
        """Drop the page filters set by global search once its text is emptied."""
        if text.strip() or not self._applied_search:
            return
        for page in (self._accounts, self._transactions):
            if page.search_text() == self._applied_search:
                page.set_search("")
        self._applied_search = ""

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
