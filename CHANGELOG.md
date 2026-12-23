# Changelog

All notable changes to Akuru are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/).

Add entries under **Unreleased** as you work. `python tools/bump_version.py <patch|minor|major>` turns them into a release section.

## [Unreleased]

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
