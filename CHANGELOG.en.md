[Deutsch](CHANGELOG.md) | [English](CHANGELOG.en.md) | [Back to the README](README.en.md)

# Changelog

The version number lives solely in `fensterwechsel/__init__.py`.

## 0.1.0 – 19 November 2026

First release. The Plasma backend has been tried on Plasma 6.7.5; the
GNOME backend has not yet run on a live GNOME – anyone using it should
look at the dry run first.

**What it does**

- Configures nine features that help people arriving from Windows:
  taskbar at the bottom, start menu with categories and a full
  application list, window buttons on the right, Alt+Tab for single
  windows, snapping into corners, double-click and list view in the
  file manager, icons on the desktop, familiar keyboard shortcuts.
- Two desktops from one description: GNOME 48 and KDE Plasma 6.
- `bericht` shows for every feature whether it can be applied, is
  already the case, needs a package, or is not possible here.
- `erklaeren` gives the reasoning behind each feature.

**What does not happen**

- No theme. No icons, no fonts, no stylesheet. Settings only – those
  survive a desktop upgrade, a replaced stylesheet does not.
- Nothing gets installed. Missing extensions are reported, together
  with the command to install them.
- Without `--wirklich` nothing changes. The dry run is the default and
  shows every command that would run.
- A backup is taken before every run, with no switch to disable it.

**How it is built**

- A neutral feature catalogue describes the *what*; two backends answer
  it per desktop – including with "not possible here".
- A backend executes nothing, it returns the commands needed. This
  makes the dry run the same code as the real thing, and lets the tests
  run without a desktop.
- 75 tests, CI against Python 3.11 and 3.13.

**Three traps found by checking rather than remembering**

All three would have produced a setting that *looks* applied and does
nothing:

- **ArcMenu renames its layouts.** v65 (Debian 13) capitalises `Mint`,
  `Redmond`, `Eleven`; current master uses lower case. An invalid value
  is not rejected – the menu silently falls back to `Default`. The name
  is therefore read from the schema at runtime.
- **`kwriteconfig6` needs repeated `--group`** for nested groups, not
  `][` as written in the file itself. And `--type bool` for booleans,
  otherwise the string "false" is written.
- **Alt+Tab needs both keys.** Setting only `switch-windows` is not
  enough: the shortcut would be bound twice, and GNOME resolves the
  clash in favour of `switch-applications`.

**Test environment**

- `vm/` holds recipes for two unattended virtual machines: Debian 13
  with GNOME, Arch with KDE Plasma.
