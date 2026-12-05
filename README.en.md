[Deutsch](README.md) | [English](README.en.md) | [Changelog](CHANGELOG.en.md) | [TODO](TODO.md)

# FENSTERRahmen

A familiar desktop for people switching over – on **GNOME**.

**For Debian 13 and Arch/Manjaro.** Both are intended targets from the
start.

![Desktop with a centred panel](docs/bilder/leiste-mittig.jpg)

The same setup with the panel aligned left – `--stil rand` instead of
`--stil zentriert`:

![Desktop with a left-aligned panel](docs/bilder/leiste-links.jpg)

What you see is the panel, start button, desktop icons and wallpaper
from FENSTERRahmen. The pinned applications are the system's own –
the panel reads GNOME's favourites list rather than keeping one of
its own.

## What it does

FENSTERRahmen configures the desktop so that people coming from
Windows can find their way around: taskbar at the bottom, start menu
with categories and a full application list, window buttons on the
right, Alt+Tab switching individual windows, double-click in the file
manager.

What it does **not** do: imitate Windows.

The two styles are called **klassisch** (icons at the left edge) and
**modern** (icons centred). Third-party trade marks deliberately do
not appear in the interface – here in the text they are a statement
of fact, in a menu entry they would read as a product name, and that
is the distinction that matters legally.

## Why no theme

This is the most important decision in this program, so it goes first.

There are ready-made themes that make GNOME look like another system.
They
have three problems, and any one of them would be disqualifying:

**They don't last.** A replaced stylesheet does not survive a GNOME
upgrade. A dconf setting does. FENSTERRahmen only touches settings –
which is why every improvement GNOME ships later stays intact.

**They only work halfway.** Modern GNOME applications (Files, Settings)
use libadwaita and ignore GTK themes entirely. The only lever would be
overriding libadwaita's CSS variables – which breaks dark mode and
individual applications. The result would be a visual break in the
middle of the system, affecting exactly the people who depend on
recognisability.

**They are legally awkward.** Redrawn third-party icons and protected
fonts do not belong in a repository.

Familiarity does not come from the colour of a button anyway, but from
finding it where you look for it. That is precisely what
FENSTERRahmen configures.

## Installing

```
git clone https://github.com/Stephan-Lefty/FENSTERRahmen.git
cd FENSTERRahmen
./installieren.sh
```

The script puts the three parts in their three places – and none of
them is guessable:

| Part | where |
|---|---|
| the program | as `fensterrahmen` on the `PATH` |
| the extension | with GNOME's extensions, **with a compiled schema** |
| the wallpapers | next to Debian's own |

Each part works without the others – it just does not show. Forget
the extension and you get the settings without a panel; forget the
images and you get a chooser with six empty tiles.

For all users rather than just your own:

```
sudo ./installieren.sh --system
```

The images then live in `/usr/share/backgrounds/fensterrahmen`,
right beside `/usr/share/backgrounds/gnome`.

Then:

```
fensterrahmen bericht
fensterrahmen anwenden --wirklich
```

**And log out and back in once.** GNOME does not pick up a new
extension while running – not even `gnome-extensions disable/enable`
is enough, the shell keeps the code in memory.

If `pip` is missing, the script says how to install it on *this*
system. Missing third-party packages are named by
`fensterrahmen bericht` – nothing is downloaded.

## Using it without a terminal

After the first run, FENSTERRahmen adds entries under **System
Tools**. Which ones depends on where you currently are:

| State | Entries |
|---|---|
| original desktop | Klassisch · Modern |
| switched over | Klassisch · Modern · back |

"Back" would be a click into the void while you are already there –
so that entry only appears once it can do something.

**Everything else lives on the right-click of the panel.** Style,
edge, visibility, workspaces and the way back to GNOME:

```
Klassisch
Modern
────────────────────────────
Leiste am Rand: Unten      ▸
────────────────────────────
Sichtbar 82 %   ▬▬▬▬▬▬▬●──
────────────────────────────
Arbeitsflächen anzeigen    ○
────────────────────────────
Weitere Einstellungen …
────────────────────────────
Zurück zu GNOME
```

Colour and the menu button's icon sit under *Weitere Einstellungen* –
a shell menu can show neither a colour picker nor a file dialog, a
window can.

This separates two things: **switching over** is a decision you make
once. **Setting up** is fine-tuning something you have in front of
you – and belongs where you point at it.

**Right-click on an application icon** shows that application's menu
instead: its open windows, new window, pin, quit. That is GNOME's own
app menu, the same one as in the overview.

The command line still offers it, see `--leiste` below.

**No need to log out.** Changes are visible within seconds. Only when
the shell does not yet know an extension – right after installing it –
does the program say so.

On GNOME the entries are additionally grouped in the application
overview and pinned in the start menu.

## On the command line

First look at what would happen:

```
fensterrahmen bericht
```

Then, if it fits:

```
fensterrahmen anwenden --wirklich
```

Without `--wirklich`, nothing happens. The dry run is the default and
shows every command that would be executed.

Style and panel position are independent of each other:

```
fensterrahmen anwenden --wirklich --stil zentriert --leiste links
```

| Option | Values |
|---|---|
| `--stil` | `rand` (default), `zentriert` |
| `--leiste` | `unten` (default), `oben`, `links`, `rechts` |

What you leave out stays as it was. Moving the panel keeps your style,
and vice versa.

To undo:

```
fensterrahmen zurueck
```

A backup is taken before the **first** run, and only then. Later runs
leave it alone – otherwise the "before" state would itself be a
switched-over one after the second run.

If there is no backup, `zurueck` restores the factory settings rather
than refusing. Someone sitting in front of a desktop they cannot work
with is not helped by "no backup found".

Why each feature is included:

```
fensterrahmen erklaeren
```

## The nine features

| | how |
|---|---|
| Taskbar at the bottom | **our own extension** |
| Start menu with app list | **our own extension** |
| Window buttons on the right | setting |
| Alt+Tab switches single windows | setting |
| Windows snap into corners | **our own extension** |
| Double-click in the file manager | setting |
| List view with columns | setting |
| Icons on the desktop | **our own extension** |
| Familiar keyboard shortcuts | setting |

**Why GNOME only?** There was a second backend for KDE Plasma until
24 Nov 2026. Plasma brings six of these nine along out of the box –
and of the remaining three, two never arrived at all, because they
were written into files behind the back of running services. Half a
backend is worse than none. Anyone starting FENSTERRahmen on Plasma
now gets a sentence explaining that.

On GNOME there is more: a wallpaper matching the style, a custom start
button icon and a nearly transparent panel.

## Our own extension

The panel and the start menu come from this repository, under
`erweiterung/`. Install them with:

```
erweiterung/installieren.sh
```

The script does more than copy – it also compiles the settings
schema. That is not optional: as soon as an extension names a
`settings-schema`, it loads **only** with a compiled schema. Not
"without settings", but not at all. The script therefore checks
afterwards that the shell really finds it.

What the extension brings:

- a panel on all four edges, classic or centred
- pinned applications and open windows, one icon per application
- a start menu with categories, search and an application list
- clock and system icons **moved** out of GNOME's top bar
- workspaces, switchable off, as numbers or as a floor plan
- icons on the desktop: home folder, trash and everything in
  `~/Desktop`, filled column by column as on Windows
- windows snap into the corners – the halves are GNOME's own
- icon size for panel, desktop and file manager in one place –
  start button and workspaces grow along
- choose an icon theme, from what is installed
- the Super key opens the start menu instead of GNOME's overview
- right-click on the panel: every setting
- right-click on an icon: GNOME's own app menu

**Moved, not rebuilt** – that is the principle behind it. Writing a
clock is quick; writing a calendar, a volume control, a network menu
and a logout dialog is not. All of that hangs off GNOME's `dateMenu`
and `quickSettings`, and it keeps working when you put them
elsewhere. Same for the app menu: GNOME's `AppMenu` does more than a
rebuild would, and it is identical everywhere in the system.

## No third-party extension

All nine features work without a single third-party shell
extension. There were four, and they fell away one after another:

| was | since | is now |
|---|---|---|
| dash-to-panel | 20 Nov 2026 | `leiste.js` |
| ArcMenu | 20 Nov 2026 | `startmenue.js` |
| tiling-assistant | 24 Nov 2026 | `ecken.js` |
| Desktop Icons NG | 25 Nov 2026 | `schreibtisch.js` |

The reason is Stephan's sentence from 24 Nov 2026: "I want as few
third-party products in there as possible!" Behind it is not pride
but arithmetic – of tiling-assistant's 671 lines FENSTERRahmen
needed exactly **one idea**, of Desktop Icons NG's 1,337 lines a
**fraction**. Carry a third-party extension and you inherit its
entire upkeep: its settings, its bugs, and its failure on the day
GNOME changes an interface.

Two packages remain recommended – neither of them an extension. The
first because GNOME 48 dropped the category icons from Adwaita:

```
sudo apt install adwaita-icon-theme-legacy
```

For the folder colours in the file manager's context menu:

```
sudo apt install python3-nautilus
```

FENSTERRahmen contains no third-party code. It installs nothing and
only configures what is present – anything missing appears in the
report as a note, together with the command to install it.

**Where our own extension is present, it wins.** All four from the
table are then switched off, not bypassed: anyone who has used
FENSTERRahmen with them before would otherwise end up with two
panels stacked on top of each other – or two sets of desktop icons,
one of them drawn by an extension that knows nothing about ours.

## How it is built

A **feature catalogue** describes *what* makes a desktop familiar –
without a word about how to configure it. A **backend** answers every
feature for its desktop, including with "not possible here". There was
a second one for KDE Plasma until 24 Nov 2026; the separation still
earns its keep – it is the reason the tests run without a desktop.

The backend **executes nothing**. It returns which commands would be
needed. This has three consequences:

- The dry run is not a reimplementation but the same code as the real
  thing, minus the last step.
- The tests run without GNOME – including on GitHub's runner, which
  has no desktop.
- The user can read beforehand what is going to happen.

## A recurring class of bug

Almost everything that went wrong during development had the same
shape: **a setting that is applied and has no effect.** None of them
produced an error message – the program reported success every time.

- ArcMenu's layout names are `Mint` or `mint` depending on the
  version; an unknown value silently falls back to `Default`.
- Debian's ArcMenu package puts its schema in the wrong directory, so
  a plain `gsettings set` cannot find it.
- An installed extension is not an enabled one.
- `disable-user-extensions` silences every extension regardless of
  what else is configured.
- dash-to-panel stores per screen under the monitor's identifier; a
  value under `"0"` is discarded on its next save.
- **Clutter only evaluates `x_align` when `x_expand` is set.**
  Otherwise content ends up centred – applications and clock
  overlapped.
- **In a `FixedLayout` a child gets the size it asks for.** An empty
  `St.Widget` asks for nothing; `width` in the constructor had no
  effect and the rectangles were one pixel wide.
- **Handlers registered with `connect` run after the built-in one.**
  The menu was already open before our `EVENT_STOP` was read.
- **`skip_taskbar` is an X11 hint.** It does nothing under Wayland –
  the desktop-icons window appeared as a button in the panel.
- `should_show()` belongs to `Gio.AppInfo`, not `Shell.App`. Search
  threw an exception on every keystroke and looked like it found
  nothing.
- Drawn rectangles without a stylesheet rule are invisible. The code
  was right, a colour was missing.
- **`?.` and `?? []` report nothing.** `_auffrischen()` read the
  favourites from an object created only afterwards – the result was
  an empty list and a panel without pinned applications, after every
  login.
- **GObject does not throw when you disconnect a foreign signal id**,
  it prints a warning. A `catch` branch relying on that was dead
  code – the connections stayed open.
- **A class rule beats the size a child asks for.** The workspace
  preview only grew on the inside; the button stayed as it was.
- **An icon theme written into grows.** After one switch it held
  5503 files in 18 MB, of which 14 were used. It is now built
  alongside and swapped in.
- **A button without the method behind it looks healthy.** `_rufe`
  was missing for weeks; the two buttons only reach for it on click.

That is why the source carries long explanations. Not because the code
is complicated, but because the reason for these lines becomes
invisible the moment you forget it.

**And one about checking itself:** `gnome-extensions disable/enable`
does not reload the JavaScript modules – the shell keeps them in
memory. Checking that way checks the old state. Only a fresh login
shows what is really running.

## Test environment

`vm/` holds the recipes for two virtual machines:

```
vm/vm-anlegen.sh debian      # Debian 13 with GNOME 48
vm/vm-anlegen.sh arch-gnome  # Arch Linux with current GNOME
```

**Why GNOME twice:** Debian 13 ships GNOME 48 and will keep shipping
it until the next stable. Arch has the current one. What breaks there
will break on Debian in two years – but you can find it today, while
the code is still fresh in your head.

All install unattended. They are throwaway machines with an open
password – none of that belongs on a real computer.

`vm/in-vm.sh` runs commands inside them, `vm/datei-in-vm.sh` copies
files in – both through the qemu guest agent, without SSH.

## Status

Verified on real systems: GNOME 48 on Debian 13 and GNOME 51 on Arch –
both run for real, not just as a dry run. 198 tests that need no
desktop.

The extension supports **GNOME 48 through 51** – verified at both
ends: Debian 13 with 48.7 and Arch with 51.1.

The extension has been exercised on the Debian VM – panel, start
menu, search, both context menus, icon sizes, switching icon theme
together with the folder colour, the workspace preview and the way
back to GNOME.

Open points are listed in [TODO.md](TODO.md).

## Contributing

This is a private project. Bug reports are welcome.

## Licence

MIT – see [LICENSE](LICENSE).
