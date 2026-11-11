"""
Builds themes/*.json and terminal/*.json from the VS Code themes in vscode/.

Source: Fedora GNOME light & dark themes by Oliver Fink (MIT),
https://github.com/olifink/vscode-fedora-gnome-theme

Usage: python3 tools/build.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 16384
MAX_SELECTORS = 64
# Dark terminal: a washed black; the chat follows it via Orca's "Match terminal interface"
TERMINAL_DARK = "#161616"

THEMES = [
    ("gnome-dark-github", "adwaita-gh-dark-color-theme.json"),
    ("gnome-light-github", "adwaita-gh-light-color-theme.json"),
    ("gnome-dark-atom", "adwaita-atom-dark-color-theme.json"),
    ("gnome-light-atom", "adwaita-atom-light-color-theme.json"),
]

# Chart colours: libadwaita named palette (blue, green, yellow, purple, orange)
CHARTS = {
    "dark": ["#62a0ea", "#57e389", "#f8e45c", "#c061cb", "#ffa348"],
    "light": ["#1c71d8", "#26a269", "#e5a50a", "#813d9c", "#c64600"],
}

# Neither source theme sets ANSI colours, so VS Code shows its defaults; keep those
ANSI = {
    "dark": {
        "black": "#000000", "red": "#cd3131", "green": "#0dbc79", "yellow": "#e5e510",
        "blue": "#2472c8", "magenta": "#bc3fbc", "cyan": "#11a8cd", "white": "#e5e5e5",
        "brightBlack": "#666666", "brightRed": "#f14c4c", "brightGreen": "#23d18b",
        "brightYellow": "#f5f543", "brightBlue": "#3b8eea", "brightMagenta": "#d670d6",
        "brightCyan": "#29b8db", "brightWhite": "#e5e5e5",
    },
    "light": {
        "black": "#000000", "red": "#cd3131", "green": "#107c10", "yellow": "#949800",
        "blue": "#0451a5", "magenta": "#bc05bc", "cyan": "#0598bc", "white": "#555555",
        "brightBlack": "#666666", "brightRed": "#cd3131", "brightGreen": "#14ce14",
        "brightYellow": "#b5ba00", "brightBlue": "#0451a5", "brightMagenta": "#bc05bc",
        "brightCyan": "#0598bc", "brightWhite": "#a5a5a5",
    },
}


def read_jsonc(path):
    """
    Parse JSON with comments and trailing commas, as VS Code themes allow
    """
    text = path.read_text()
    out = []
    i = 0
    in_string = False
    while i < len(text):
        ch = text[i]
        if in_string:
            out.append(ch)
            if ch == "\\":
                out.append(text[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
        elif ch == '"':
            in_string = True
            out.append(ch)
            i += 1
        elif text.startswith("//", i):
            while i < len(text) and text[i] != "\n":
                i += 1
        elif text.startswith("/*", i):
            i = text.index("*/", i) + 2
        else:
            out.append(ch)
            i += 1
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", "".join(out)))


def flatten(colour, under):
    """
    Blend #rrggbbaa onto an opaque background, since Orca tokens take plain hex
    """
    if colour is None or len(colour) != 9:
        return colour
    alpha = int(colour[7:9], 16) / 255
    mix = [
        round(int(colour[i:i + 2], 16) * alpha + int(under[i:i + 2], 16) * (1 - alpha))
        for i in (1, 3, 5)
    ]
    return "#" + "".join(f"{v:02x}" for v in mix)


def pick(colours, *keys, default=None):
    for key in keys:
        if colours.get(key):
            return colours[key]
    return default


def luminance(hex_colour):
    channels = []
    for i in (1, 3, 5):
        c = int(hex_colour[i:i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def app_tokens(c, mode):
    bg = pick(c, "editor.background")
    fg = pick(c, "editor.foreground", "foreground")
    side = pick(c, "sideBar.background", default=bg)
    side_fg = pick(c, "sideBar.foreground", default=fg)
    primary = pick(c, "badge.background", "focusBorder", "button.background")
    primary_fg = pick(c, "badge.foreground", default="#ffffff")
    border = pick(c, "sideBar.border", "panel.border", "editorGroup.border", default=side)
    muted_fg = pick(c, "descriptionForeground", "tab.inactiveForeground", default=fg)
    hover = flatten(pick(c, "list.hoverBackground", default=side), side)
    selected = flatten(pick(c, "list.activeSelectionBackground", default=hover), side)
    field = flatten(pick(c, "input.background", default=side), side)
    popover = pick(c, "menu.background", "dropdown.background", "editorWidget.background", default=side)
    ring = pick(c, "focusBorder", default=primary)
    tabs = pick(c, "editorGroupHeader.tabsBackground", "tab.inactiveBackground", default=side)
    added = pick(c, "gitDecoration.addedResourceForeground", default="#26a269")
    removed = pick(c, "gitDecoration.deletedResourceForeground", default="#c01c28")
    modified = pick(c, "gitDecoration.modifiedResourceForeground", default=primary)
    charts = CHARTS[mode]

    return {
        "--background": bg,
        "--editor-surface": bg,
        "--foreground": fg,
        "--card": side,
        "--card-foreground": side_fg,
        "--popover": flatten(popover, bg),
        "--popover-foreground": fg,
        "--primary": primary,
        "--primary-foreground": primary_fg,
        "--secondary": field,
        "--secondary-foreground": fg,
        "--muted": side,
        "--muted-foreground": muted_fg,
        "--accent": hover,
        "--accent-foreground": fg,
        "--border": border,
        "--input": pick(c, "input.border", default=border),
        "--ring": ring,
        "--chart-1": charts[0],
        "--chart-2": charts[1],
        "--chart-3": charts[2],
        "--chart-4": charts[3],
        "--chart-5": charts[4],
        "--sidebar": side,
        "--sidebar-foreground": side_fg,
        "--sidebar-primary": primary,
        "--sidebar-primary-foreground": primary_fg,
        "--sidebar-accent": selected,
        "--sidebar-accent-foreground": fg,
        "--sidebar-border": border,
        "--sidebar-ring": ring,
        "--worktree-sidebar": side,
        "--worktree-sidebar-foreground": side_fg,
        "--worktree-sidebar-accent": hover,
        "--worktree-sidebar-accent-foreground": fg,
        "--worktree-sidebar-border": border,
        "--worktree-sidebar-ring": ring,
        "--worktree-sidebar-active": selected,
        "--worktree-sidebar-active-border": ring,
        "--host-badge": field,
        "--host-badge-foreground": muted_fg,
        "--tab-bar": tabs,
        "--tab-active": pick(c, "tab.activeBackground", default=bg),
        "--tab-active-foreground": pick(c, "tab.activeForeground", default=fg),
        "--tab-active-indicator": pick(c, "tab.activeBorderTop", "tab.activeBorder", default=ring),
        "--tab-inactive": pick(c, "tab.inactiveBackground", default=tabs),
        "--tab-inactive-foreground": pick(c, "tab.inactiveForeground", default=muted_fg),
        "--split-divider": pick(c, "editorGroup.border", default=border),
        "--split-divider-hover": ring,
        "--chat-user-message": field,
        "--text-link": pick(c, "textLink.foreground", default=primary),
        "--diff-added": added,
        "--diff-added-background": flatten(pick(c, "diffEditor.insertedTextBackground", default=bg), bg),
        "--diff-removed": removed,
        "--diff-removed-background": flatten(pick(c, "diffEditor.removedTextBackground", default=bg), bg),
        "--git-decoration-added": added,
        "--git-decoration-modified": modified,
        "--git-decoration-deleted": removed,
        "--git-decoration-renamed": modified,
        "--git-decoration-untracked": pick(c, "gitDecoration.untrackedResourceForeground", default=added),
        "--git-decoration-copied": added,
        "--git-decoration-ignored": pick(c, "gitDecoration.ignoredResourceForeground", default=muted_fg),
    }


def terminal(c, mode):
    bg = TERMINAL_DARK if mode == "dark" else pick(c, "terminal.background", "editor.background")
    return {
        "schemaVersion": 1,
        "mode": mode,
        "terminal": {
            "background": bg,
            "foreground": pick(c, "terminal.foreground", "editor.foreground"),
            "cursor": pick(c, "terminalCursor.foreground", "editorCursor.foreground"),
            "selectionBackground": flatten(
                pick(c, "terminal.selectionBackground", "editor.selectionBackground"), bg
            ),
            **ANSI[mode],
        },
    }


def token_colours(rules):
    """
    Keep only the rule keys Orca accepts (it rejects background), then group
    selectors by colour so the larger themes fit Orca's 16 KB file limit
    """
    winner = {}
    order = []
    global_rules = []
    for rule in rules:
        settings = {k: v for k, v in rule.get("settings", {}).items() if k in ("foreground", "fontStyle")}
        if not settings:
            continue
        scope = rule.get("scope")
        if not scope:
            global_rules.append({"settings": settings})
            continue
        for selector in scope if isinstance(scope, list) else scope.split(","):
            selector = selector.strip()
            # A repeated selector takes its last colour, as in VS Code
            if selector in winner:
                order.remove(selector)
            winner[selector] = settings
            order.append(selector)

    # shortcut: grouping can reorder two different selectors of equal specificity
    # that match the same token; split groups back out if a colour looks wrong
    groups = {}
    for selector in order:
        key = json.dumps(winner[selector], sort_keys=True)
        groups.setdefault(key, {"scope": [], "settings": winner[selector]})["scope"].append(selector)

    # Orca allows at most 64 selectors per rule
    chunked = []
    for group in groups.values():
        for i in range(0, len(group["scope"]), MAX_SELECTORS):
            chunked.append({"scope": group["scope"][i:i + MAX_SELECTORS], "settings": group["settings"]})
    return global_rules + chunked


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2) + "\n"
    # Orca caps each theme file at 16 KB, so large themes are written compact
    if len(text.encode()) > MAX_BYTES:
        text = json.dumps(data, separators=(",", ":")) + "\n"
    assert len(text.encode()) <= MAX_BYTES, f"{path.name} is over {MAX_BYTES} bytes"
    path.write_text(text)


def selector_colours(rules, last_wins=False):
    """
    Map each selector to its kept settings, to check grouping changed no colour
    """
    result = {}
    for rule in rules:
        settings = {k: v for k, v in rule.get("settings", {}).items() if k in ("foreground", "fontStyle")}
        scope = rule.get("scope")
        if not settings or not scope:
            continue
        for selector in scope if isinstance(scope, list) else scope.split(","):
            selector = selector.strip()
            assert last_wins or selector not in result, f"{selector} appears twice"
            result[selector] = settings
    return result


def main():
    for theme_id, source in THEMES:
        vscode = read_jsonc(ROOT / "vscode" / source)
        mode = vscode.get("type", "dark")
        colours = vscode.get("colors", {})
        tokens = app_tokens(colours, mode)
        rules = token_colours(vscode.get("tokenColors", []))
        assert selector_colours(rules) == selector_colours(vscode.get("tokenColors", []), last_wins=True), (
            f"{theme_id}: a selector changed colour while grouping"
        )
        write(ROOT / "themes" / f"{theme_id}.json", {
            "schemaVersion": 1,
            "base": mode,
            "tokens": tokens,
            "tokenColors": rules,
        })
        write(ROOT / "terminal" / f"{theme_id}.json", terminal(colours, mode))

        missing = [k for k, v in tokens.items() if not v]
        assert not missing, f"{theme_id}: no colour for {missing}"
        for fg_key, bg_key in [("--foreground", "--background"), ("--text-link", "--background"),
                               ("--primary-foreground", "--primary")]:
            ratio = contrast(tokens[fg_key], tokens[bg_key])
            if ratio < 4.5:
                print(f"{theme_id}: {fg_key} on {bg_key} contrast {ratio:.1f}")
        print(f"built {theme_id}")


if __name__ == "__main__":
    main()
