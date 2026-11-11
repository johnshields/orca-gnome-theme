# Fedora GNOME Theme

GNOME dark and light themes for Orca, with a washed black terminal and chat and Adwaita-style blues.

## Installation

### Via Orca CLI (Recommended)

```bash
orca plugin install johnshields/orca-gnome-theme
```

### From a local clone

```bash
git clone https://github.com/johnshields/orca-gnome-theme.git
orca plugin install ./orca-gnome-theme
```

Then in Orca:

1. Open **Settings** → **Appearance** → **Interface**
2. Set **Dark theme** to **Gnome Dark (GitHub)** and **Light theme** to **Gnome Light (GitHub)**
3. Under **Terminal**, pick the matching **Gnome** terminal theme
4. Under **Chat UI**, turn on **Match terminal interface** so the chat uses the terminal's washed black

## Features

- Four app themes: Gnome Dark and Gnome Light, each in GitHub and Atom One syntax styles
- Washed black terminal (`#161616`) on the dark themes - easier on the eyes
- Matching terminal palettes for every theme
- Syntax colours carried over selector for selector from the VS Code originals
- Git and diff colours for added, modified and deleted files

## Colour Palette

Gnome Dark (GitHub):

| Colour     | Hex       | Usage                   |
|------------|-----------|-------------------------|
| Background | `#1e1e1e` | Editor and page         |
| Terminal   | `#161616` | Terminal and chat       |
| Sidebar    | `#2d2d2d` | Sidebar and panels      |
| Tabs       | `#323232` | Tab bar                 |
| Accent     | `#15539e` | Buttons and focus rings |
| Added      | `#34d058` | Git and diff            |
| Modified   | `#79b8ff` | Git                     |
| Deleted    | `#ea4a5a` | Git and diff            |

## Building

The themes are generated from the VS Code theme files in `vscode/`:

```bash
python3 tools/build.py
```

## Credits

Colours from [Fedora GNOME light & dark themes](https://github.com/olifink/vscode-fedora-gnome-theme) for VS Code by Oliver Fink.

## Contributing

Issues and pull requests are welcome! Feel free to suggest improvements or report bugs.

---

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
