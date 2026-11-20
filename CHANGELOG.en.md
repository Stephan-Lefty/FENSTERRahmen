[Deutsch](CHANGELOG.md) | [English](CHANGELOG.en.md) | [Back to the README](README.en.md)

# Changelog

The version number lives solely in `fensterrahmen/__init__.py`.

## 0.2.0 – 20 November 2026

Up to this release the program was called **FENSTERWechsel** ("window
change"). The new name matches the new icon and names the part that
stays: a frame is what remains when you change the window.

More important than the name is what happened underneath: **the
taskbar and the start menu now come from this repository.** Two of
the four third-party extensions are no longer needed.

### Our own foundation

Decided after Stephan asked whether dash-to-panel could not be
rebuilt in-house: "The goal has to be that FENSTERRahmen needs no
third-party tools."

The extension under `erweiterung/` provides:

- **A panel on all four edges**, classic (icons at the edge) or
  modern (centred). Vertically it is not merely rotated: entries
  carry no window titles there, and the clock wraps.
- **One icon per application**, not per window. A pinned application
  always sits in the same place – whether it runs or not. When it
  runs, it gets a label and a running indicator.
- **A start menu** with categories from the `.desktop` files, search
  via GNOME's own search (finds Firefox under "browser") and a full
  application list.
- **Clock and system icons** taken from GNOME's top bar – **moved,
  not rebuilt**. Calendar, volume, network and logout keep working
  unchanged.
- **Workspaces**, switchable off, as numbers or as a floor plan in
  which open windows appear as rectangles.
- **Right-click on the panel**: style, edge, visibility, workspaces
  and the way back to GNOME.
- **Right-click on an application icon**: GNOME's own `AppMenu` –
  windows, new window, pin, app details, quit.

### Colour

- **The panel** in any colour and from 0 to 100 % visibility.
- **Text colour follows the panel**, not the system style: a white
  panel needs dark text, even in dark mode. Computed with relative
  luminance per WCAG 2.1 – green averages 57 and still needs dark
  text.
- **Application icons** as original, greyscale, or monochrome in a
  chosen tint. Applies to panel and start menu; no effect reaches
  what other windows draw themselves.
- **Folder icons** system-wide in one colour, individual folders
  differently. The hue is rotated rather than the colour replaced –
  each of Adwaita's five tones keeps its lightness, and the grey
  outlines stay grey because grey has no hue.

### In the file manager

A separate extension (needs `python3-nautilus`) adds two entries to a
folder's context menu:

- **Folder colour** with GNOME's eight palette colours and "default
  colour" to remove it.
- **Show on the desktop** – a symbolic link that carries the folder's
  colour along. Nautilus used to have this and removed it.

### Small things that matter

- **Screenshot as a menu entry.** Since GNOME 42 it lives inside the
  shell and has no application – anyone looking for it looks among
  the applications. Invoked through the portal, because the shell
  rejects foreign callers.
- **The bundled wallpapers** appear in GNOME's chooser next to
  Debian's own.
- **Our own panel takes precedence.** Where it is installed,
  dash-to-panel and ArcMenu are *switched off* – not bypassed.
  Anyone who had used them before ended up with two panels stacked.

### What did not move during the rename

The settings schema is still called
`org.gnome.shell.extensions.fensterleiste` and lives under
`/org/gnome/shell/extensions/fensterleiste/` – neither contains the
product name. Renaming a schema costs every user their settings;
that needs a reason, and "the product name is in there" is not one
when it is not in there.

What did have to move – icon theme, extension, menu entries,
wallpaper description – is cleaned up by `umzug.py` on the first
`anwenden`. The order matters: `icon-theme` is reset *first*, then
the old set is deleted. The other way round the setting briefly
pointed at a theme that no longer exists – and that does not mean
"default icons", it means **none at all**.

### Eleven bugs of one kind

The list in the README has grown from five to eleven. All share one
shape: **a value that is set and does nothing**, with no error
message. Six were added while building the extension:

- `x_align` only takes effect in Clutter together with `x_expand` –
  otherwise content ends up centred. Applications and clock
  overlapped.
- In a `FixedLayout` a child gets the size it *asks for*. An empty
  `St.Widget` asks for nothing; the window rectangles were one pixel.
- Handlers registered with `connect` run **after** the built-in one.
  The menu was already open before our `EVENT_STOP` was read.
- `skip_taskbar` is an X11 hint and does nothing under Wayland. The
  desktop-icons window appeared as a button in the panel.
- `should_show()` belongs to `Gio.AppInfo`, not `Shell.App`. Search
  threw an exception on every keystroke and looked like it found
  nothing.
- Drawn rectangles without a stylesheet rule are invisible.

Plus a lesson that is not in the code: three times the logic sat in
the Nautilus extension instead of the command. That extension is
only loaded when the file manager starts – so it worked sometimes
and sometimes not. **What has an effect belongs in the command; what
merely points at it belongs in the menu.**

### Numbers

176 tests, CI against Python 3.11 and 3.13. The extension has been
exercised on the Debian 13 VM – panel on all four edges, both styles,
start menu, search, both context menus, colours, and the way back to
GNOME.

## 0.1.0 – 19 November 2026

First release, then under the name FENSTERWechsel. The Plasma backend
has been tried on Plasma 6.7.5; the GNOME backend has not yet run on
a live GNOME – anyone using it should look at the dry run first.

**What it does**

- Configures nine features that help people switching over:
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

- **ArcMenu renames its layouts.** v65 (Debian trixie) capitalises
  `Mint`, `Redmond`, `Eleven`; current master uses lower case. An
  invalid value is not rejected – the menu silently falls back to
  `Default`. The name is therefore read from the schema at runtime.
- **`kwriteconfig6` needs repeated `--group`** for nested groups, not
  `][` as written in the file itself. And `--type bool` for booleans,
  otherwise the string "false" is written.
- **Alt+Tab needs both keys.** Setting only `switch-windows` is not
  enough: the shortcut would be bound twice, and GNOME resolves the
  clash in favour of `switch-applications`.

**Test environment**

- `vm/` holds recipes for two unattended virtual machines: Debian 13
  with GNOME, Arch with KDE Plasma.
