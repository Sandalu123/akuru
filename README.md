<p align="center"><img src="assets/icons/main.png" width="96" alt="Akuru logo"></p>

# Akuru

Akuru is a lightweight Windows tray app for typing Sinhala anywhere. Type phonetically in English letters
(`ammaa` -> අම්මා) using the Helakuru key map, and Akuru writes the Sinhala as you go, in any application.

**[Download the latest version](https://github.com/Sandalu123/akuru/releases/latest)** · [සිංහලෙන් කියවන්න](#sinhala)

- **One typing style, two outputs** - learn the Singlish (phonetic) pattern once and use it for both
  **Sinhala Unicode** and **legacy FM fonts** (Abhaya / Malithi family). The same keys, `ammaa`, give
  real Unicode in one mode and the matching legacy glyph codes in the other.

  ![One typing pattern, two outputs](docs/screenshots/one-pattern.png)

- **Intelligent mode switching** - **Smart mode** picks the right output per program, so you never switch by hand:
  Unicode in Word, legacy in CorelDRAW, and plain English in toolbars, find boxes and every other app.
  You can still switch manually from the tray menu or a global shortcut.

  ![Smart mode rules in Options](docs/screenshots/options-smart.png)

- **Two-way converter** - Unicode -> legacy and legacy -> Unicode, for pasted text or whole `.txt` / `.docx`
  files and folders. Originals are never overwritten.
- **Mode badge** - a small U / L / S / EN tag appears by the text cursor, so you always know what will be typed.
- **Clipboard conversion** - copy Unicode Sinhala, press `Ctrl+Alt+V`, paste it as legacy font text (`Ctrl+Alt+U` goes back).
- **Per-program memory** - optionally restore the mode you last used in each program.
- **Updates** - Akuru checks GitHub at startup and once a day (turn it off in Options; nothing about you is sent) and
  installs a new version from **Update now** in the tray menu.
- **Word suggestions** (optional) - pick the whole word with `Tab`; Akuru learns the words you use, on your PC only.
- **Fix the last word** - `Ctrl+Alt+Z` flips it between Unicode, legacy and the English letters you typed.
- **Key hints** (optional) - beginners see which vowel keys make which letters as they type.
- **Two layouts** - phonetic (Singlish) or Wijesekara.
- **Sinhala or English interface**, **dark mode** and a first-run **tutorial**.
- **Meanings and dictionary** (optional) - see what a word means while typing, or look it up in either direction.
- **Splash screen** at startup, which you can turn off.
- **Customizable** - set your own icons per mode and choose which modes are enabled.

## Screenshots
| Unicode -> Legacy converter | Help (key map) |
|---|---|
| ![Converter](docs/screenshots/converter.png) | ![Key map](docs/screenshots/help-keymap.png) |

![About](docs/screenshots/about.png)

| Tutorial in Sinhala, dark mode |
|---|
| ![Tutorial](docs/screenshots/tutorial-dark-sinhala.png) |

<a id="sinhala"></a>
## සිංහලෙන්

Akuru යනු Windows වල ඕනෑම මෘදුකාංගයක සිංහල ටයිප් කිරීමට නොමිලේ ලැබෙන, විවෘත මූලාශ්‍ර (open source) මෙවලමකි.

- **එකම Singlish ක්‍රමයෙන් Unicode සහ Legacy (FM) අකුරු දෙකම** - `ammaa` ටයිප් කළ විට "අම්මා".
- **ස්මාර්ට් ක්‍රමය** - Word හි Unicode, CorelDRAW හි Legacy, අනෙක් තැන්වල ඉංග්‍රීසි.
- **පරිවර්තකය** - Unicode සහ Legacy අතර දෙපැත්තටම; `.txt` සහ `.docx` ගොනු ද ඇතුළුව.

**ආරම්භ කිරීමට:** [නවතම සංස්කරණය](https://github.com/Sandalu123/akuru/releases/latest) වෙතින් `Akuru-Setup-X.Y.Z.exe` බාගත කර ධාවනය කරන්න.
taskbar එකේ දකුණු පස ඇති අයිකනය මත දකුණු ක්ලික් කර ක්‍රමයක් තෝරන්න. `Ctrl+Alt+Space` මගින් ක්‍රම මාරු කළ හැක.

ගැටලුවක් හෝ යෝජනාවක් ඇත්නම් [Issues](https://github.com/Sandalu123/akuru/issues) හි සිංහලෙන් හෝ ඉංග්‍රීසියෙන් ලියන්න.

## Install
Download `Akuru-Setup-X.Y.Z.exe` from the [Releases](../../releases) page and run it (no admin rights needed).
**"Windows protected your PC"?** The installer is not code-signed yet, so Windows SmartScreen may warn you. If you
downloaded it from this repository's Releases page, choose **More info** -> **Run anyway**. Akuru reads your
keystrokes in order to turn them into Sinhala. It saves nothing you type, except the Sinhala words it learns on your
PC if you turn word suggestions on. The source is all here for you to check.

Tick **Start with Windows** if you want it to launch at login. A portable `Akuru.exe` is attached to each release too.

**Portable mode:** create an empty file named `portable` next to `Akuru.exe` (in a folder you can write to); settings
and learned words are then kept in `AkuruData` beside it. "Start with Windows" still writes a registry entry.

## Usage
Akuru runs in the system tray. Right-click the icon to switch mode, open **Help (key map)**, **Options** or **About**.

## Modes
- **Sinhala Unicode** - real-time phonetic -> Unicode.
- **Sinhala Legacy font** - phonetic -> FM Abhaya / Malithi family glyph codes.
- **Smart** - per-program rules; Sinhala only on the page of Word (Unicode) / CorelDRAW (Legacy), English elsewhere.
- **English (off)** - normal keyboard.

Switch with the tray menu or the shortcut (default `Ctrl+Alt+Space`). Modes can be disabled in Options ->
**Modes & Smart**, and all shortcuts changed in Options -> **Shortcuts**.

## Layout
- `src/engine.py` - phonetic transliteration and Unicode -> legacy conversion
- `src/legacy_data.py` - legacy glyph tables (generated by `tools/gen.py`)
- `src/app.py` - keyboard hook, tray icon, options dialog
- `src/overlay.py` - mode badge and other pop-ups that never take focus
- `src/reverse.py`, `src/files.py` - legacy -> Unicode and file conversion
- `src/suggest.py` - word suggestions and key hints
- `src/theme.py`, `src/i18n.py`, `src/tutorial.py` - appearance, translations, first-run lesson
- `src/meanings.py`, `src/dictdlg.py` - downloaded meanings and the dictionary window
- `src/updates.py`, `src/winclip.py` - update check and clipboard access
- `tools/screenshots.py` - regenerates `docs/screenshots/`
- `tools/test_*.py`, `tools/check_keymap.py` - tests run by `build.bat` and CI; `test_ui.py` opens the real windows
- `tools/` - scripts used to verify the legacy output against helakuru.lk's converter

## Build
`build.bat` (needs Python, `pystray`, `pillow`, `pyinstaller`; Inno Setup 6 for the installer).

### Releasing
1. Add entries under `## [Unreleased]` in `CHANGELOG.md` as you work.
2. `python tools/bump_version.py patch` (or `minor` / `major` / `X.Y.Z`) - bumps `src/version.py` and dates the changelog section.
3. `git commit -am "Release vX.Y.Z" && git tag vX.Y.Z && git push && git push origin vX.Y.Z`

Pushing the tag runs `.github/workflows/release.yml`: tests, PyInstaller build, Inno Setup installer, then a GitHub
Release with `Akuru-Setup-X.Y.Z.exe`, the portable exe and the changelog section as notes. `ci.yml` runs the tests on every push/PR.
The version lives only in `src/version.py`; `build.bat` and the installer read it from there.

### winget
Releases include `Akuru-winget-X.Y.Z.zip`. To publish, unzip it into a fork of
[microsoft/winget-pkgs](https://github.com/microsoft/winget-pkgs) at `manifests/s/Sandalu123/Akuru/X.Y.Z/`
and open a pull request.

## Help, About, icons
Tray menu -> **Help (key map)** shows the phonetic key map (checked against the engine by
`tools/check_keymap.py`), **About** shows the version and license. Options -> **Icons** lets you set
your own main icon and one per mode.

## License
Apache License 2.0 - see [LICENSE](LICENSE).

## Layout, language and appearance
Options -> General:
- **Keyboard layout** - `phonetic` (default) or `wijesekara`. The Wijesekara mapping is derived from the FM font key
  positions; keys that need AltGr are not covered. In legacy mode your keys pass straight to the FM font.
- **Appearance** - `system`, `light` or `dark`.
- **Language** - `en` or `si`. Reopen windows after changing it. Help and About are in English.

## Suggestions and key hints
Turn them on from the tray menu or Options. In the list, `Tab` takes the first word, `Ctrl+2`...`Ctrl+5` the others
and `Esc` closes it. About 50,000 common words are built in, and the words you use move to the top. Learned words are saved in
`%APPDATA%\Akuru\words.json` and **Forget learned words** deletes them. Nothing is uploaded.
Some apps do not report the cursor position; the list then appears at the lower right of the window.

## Updates
When a newer release exists you get a notification and **Update now** appears in the tray menu. It downloads the
installer from this repository, checks its SHA-256, closes Akuru and opens the installer. A portable copy opens the
download page instead. **Check for updates** checks at once. Untick **Check for updates automatically** in Options
to stop the startup and daily checks.

## Meanings and dictionary
Turn on **Show meanings** in the tray menu to see the meaning of the word you are typing, or open **Dictionary...**
to search Sinhala, English or Singlish. The first time, Akuru asks before downloading about 11 MB from
[ipmanlk/OSDB](https://github.com/ipmanlk/OSDB); after that it works offline. That data is not part of Akuru and its
repository has no licence file, which is why it is not bundled. Not every word has a meaning.

The built-in word list comes from [kasunw22/sinhala-para-dict](https://github.com/kasunw22/sinhala-para-dict) (MIT,
see `assets/dict/NOTICE.txt`) and is rebuilt with `tools/build_dictionary.py`.

## Problems
If a window does not open or misbehaves, look in `%APPDATA%\Akuru\errors.log` (or `AkuruData` in portable mode)
and include it in a [bug report](https://github.com/Sandalu123/akuru/issues/new/choose).

## Converter
Tray menu -> **Converter (Unicode / Legacy)...**. Choose a direction, then paste text or use **Convert files...** /
**Convert folder...** (`.txt`, `.docx`). Copies are saved beside the originals as `name-legacy` / `name-unicode`.

- To legacy, English words are wrapped so they can be found and restyled: `cat` -> `$*$cat$*$`, `(cat dog)` ->
  `$*$(cat dog)$*$`. In Word files English keeps its own font instead, so nothing is wrapped.
- To Unicode, text inside `$*$` markers is kept as English. Unmarked English in plain text cannot be told apart from
  legacy glyph codes. In Word files only text set to an FM / DL font is converted.
- Clipboard shortcuts: `Ctrl+Alt+V` (to legacy), `Ctrl+Alt+U` (to Unicode).
