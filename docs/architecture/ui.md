# Desktop UI

The presentation layer owns the Qt window, pages, dialogs, theme, and bundled assets.

## Type

flow ships Nunito Sans under the SIL Open Font License. Font files live in `src/flow/presentation/assets/fonts/` and are registered at startup. The app does not load fonts from a CDN.

The default body size is 16px at 100% scale, with medium weight for readability.

## Scale and layout

Interface scale is a persisted setting from 80% to 200%. `Ctrl++` and `Ctrl+Shift++` enlarge the whole window, `Ctrl+-` reduces it, and `Ctrl+0` restores 100%. Fonts, spacing, sidebar width, tables, and dialogs follow the same scale.

When the window is narrower than the compact breakpoint, the sidebar collapses so the ledger pages keep usable width. It can still be expanded by hand, and stays expanded until the window crosses the breakpoint again. Overview totals wrap onto extra rows when the content area is tight.
