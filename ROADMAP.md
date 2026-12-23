# Roadmap

Planned features, grouped into releases. Versions follow [Semantic Versioning](https://semver.org/):
new features bump the minor number, fixes bump the patch number. Current release: **1.8.0**.
Update this file as items ship, and record what shipped in [CHANGELOG.md](CHANGELOG.md).

Effort: S = a day or less, M = a few days, L = a week or more.

## v1.2.0 - Know where you are (shipped)
| Feature | Effort | Notes |
|---|---|---|
| Mode indicator next to the text caret (U / L / EN badge) | M | Overlay window that follows the caret; optional in Options |
| Auto-update check | S | Query the GitHub Releases API on startup, show a tray notification when a newer version exists, link to the release page |
| Clipboard converter hotkey | S | One shortcut converts the clipboard between Unicode and legacy without opening a window |
| Per-app mode memory | M | Remember the last mode used in each program and restore it on focus; builds on the Smart rules |

## v1.3.0 - Conversion both ways (shipped)
| Feature | Effort | Notes |
|---|---|---|
| Legacy -> Unicode converter | L | Reverse of the current converter; add as a second tab in the converter window; needs regression tests like `tools/test_legacy.py` |
| Batch file conversion | M | Convert `.txt` (then `.docx`) files or folders in either direction |
| *Moved to unscheduled:* more legacy font families | M | Needs verified glyph tables and sample text for each family. Extend the glyph tables beyond FM Abhaya / Malithi (e.g. Kaputa, DL-Manel); selectable in Options |

## v1.4.0 - Faster typing (shipped)
| Feature | Effort | Notes |
|---|---|---|
| Word suggestions popup | L | Candidate list near the caret while typing; needs a bundled word list; accept with Tab/number keys |
| Fix-last-word hotkey | M | Re-convert the last word if it came out wrong (switch variant or mode) |
| Key-map overlay for beginners | S | Small floating pane showing the keys for the letters being typed |

## v1.5.0 - More layouts and polish (shipped)
| Feature | Effort | Notes |
|---|---|---|
| Alternative key schemes | L | Wijesekara and other phonetic variants, selectable in Options |
| Dark mode and refreshed UI | M | Theme the Options, Help, About and converter windows |
| First-run tutorial | S | Short interactive lesson on first launch |
| Sinhala UI language | M | Translate menus and dialogs; language setting in Options |

## v1.6.0 - Distribution (portable mode and winget manifests shipped)
| Feature | Effort | Notes |
|---|---|---|
| Portable mode | S | Keep settings beside the exe when a `portable` marker file is present |
| winget manifest | S | Publish to the Windows Package Manager on each release |
| *Not done:* submit to winget | S | Manual pull request to microsoft/winget-pkgs |
| *Not done:* Chocolatey / Microsoft Store packages | M | Need publisher accounts |

## v1.7.0 - Updates (shipped)
Daily update check and one-click **Update now**.

## v1.8.0 - Dictionary (shipped)
Splash screen, 50,000-word suggestions, optional meanings and a dictionary window.

## Ideas not yet scheduled
- Tamil phonetic layout
- Per-app custom shortcuts
- Cloud-free personal dictionary (words the user adds to suggestions)

## Order rationale
1.2 items are small and use code that already exists (tray state, release pipeline, converter), so users see quick wins.
1.3 comes next because legacy -> Unicode is the most requested missing conversion.
1.4 is the biggest typing upgrade but depends on choosing a word list, so it comes after the smaller releases.
