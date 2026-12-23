# Changelog

All notable changes to Akuru are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/).

Add entries under **Unreleased** as you work. `python tools/bump_version.py <patch|minor|major>` turns them into a release section.

## [Unreleased]

## [1.8.2] - 2026-12-23

### Fixed
- Suggestion, meaning, key-hint and badge pop-ups no longer flash a button on the taskbar, and can no longer take the keyboard away from the program you are typing in.
- Pop-ups near the edge of the screen are no longer cut off.

## [1.8.1] - 2026-12-23

### Fixed
- 1.8.0: the Options window did not open and the Dictionary search did nothing. Every window now runs on one UI thread.
- The Options window was too tall for small or scaled screens; shortcuts have their own tab.
- Errors in Akuru's windows are now written to `errors.log` in the settings folder.

## [1.8.0] - 2026-12-23

### Added
- Splash screen at startup (can be turned off in Options).
- Word suggestions now use a list of about 50,000 common Sinhala words from [sinhala-para-dict](https://github.com/kasunw22/sinhala-para-dict) (MIT), ranked by how often they are used.
- **Show meanings**: the meaning of the word being typed appears under the cursor. Off by default.
- **Dictionary...** window: look up Sinhala or English words. Meanings are downloaded once (about 11 MB, from [OSDB](https://github.com/ipmanlk/OSDB)) after you agree, then work offline.

## [1.7.0] - 2026-12-23

### Added
- **Update now** in the tray menu when a newer version exists: downloads the installer, checks it against the SHA-256 GitHub publishes, then runs it. The portable exe opens the download page instead.

### Changed
- The automatic update check now runs once a day as well as at startup.

## [1.6.0] - 2026-12-23

### Added
- Portable mode: put an empty file named `portable` beside `Akuru.exe` to keep settings and learned words in `AkuruData` next to it.
- Each release now includes winget manifests (`Akuru-winget-X.Y.Z.zip`). Akuru is not in the winget catalogue yet.

## [1.5.0] - 2026-12-23

### Added
- Wijesekara keyboard layout (Options -> Keyboard layout), following the FM font key positions. Keys that need AltGr are not covered.
- Dark mode: follows Windows, or choose light or dark in Options.
- Sinhala interface for the tray menu, Options, converter and tutorial (Help and About are still in English).
- A short tutorial on the first run, also available from the tray menu.

## [1.4.0] - 2026-12-23

### Added
- Word suggestions under the cursor (off by default). `Tab` takes the first, `Ctrl+2`...`Ctrl+5` the others, `Esc` closes. Ships with a small common-word list and learns the Sinhala words you type; they stay on your PC and can be cleared.
- `Ctrl+Alt+Z` fixes the last word: switches it between Unicode and legacy output or back to the English letters.
- Key hints for beginners (off by default): shows how each vowel key changes the consonant you just typed.

### Fixed
- Clicking elsewhere in the same window now starts a new word, so later keys can no longer rewrite the previous one.

## [1.3.0] - 2026-12-23

### Added
- Legacy -> Unicode conversion in the converter window. Text inside `$*$` markers is kept as English.
- Convert `.txt` and `.docx` files, one or a whole folder, in either direction. Originals are left untouched.
- `Ctrl+Alt+U` converts legacy text on the clipboard to Unicode.

### Known limits
- English that is not inside `$*$` markers cannot be told apart from legacy glyph codes when converting text to Unicode.
- In Word files, only text whose font is set directly to an FM or DL font is converted to Unicode (fonts inherited from styles are skipped).

## [1.2.0] - 2026-12-23

### Added
- Mode badge (U / L / S / EN) next to the text cursor when you switch mode or start a word. Some apps do not report the cursor position; the badge then appears at the lower right of the window.
- Update check on startup and **Check for updates** in the tray menu.
- `Ctrl+Alt+V` converts the clipboard from Unicode to legacy font text.
- Optional per-program mode memory.
- Options for all of the above.

## [1.1.0] - 2026-12-23

### Changed
- Project renamed from Sinhala Typer to Akuru (new exe, installer and Start Menu names; existing settings are copied over on first run).
- License is Apache 2.0.
- New logo and default tray icons for each mode.

## [1.0.0] - 2026-12-23

### Added
- Real-time phonetic (Helakuru style) Sinhala Unicode typing with tray icon and mode shortcut.
- Legacy font output (FM Abhaya / Malithi family) and Smart per-program mode.
- Help (key map) and About windows, customizable icons.
- Unicode to Legacy converter window; English words wrapped in `$*$`.
- Inno Setup installer with optional start with Windows.

### Fixed
- Legacy output: `රේ` uses a single glyph; kombuva is placed before the whole yansaya/rakaransaya cluster.
