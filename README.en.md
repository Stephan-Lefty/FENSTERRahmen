[Deutsch](README.md) | [English](README.en.md) | [Changelog](CHANGELOG.en.md) | [TODO](TODO.md)

# FENSTERWechsel

A familiar desktop for people switching over – on GNOME **and**
KDE Plasma.

**For Debian 13 and Arch/Manjaro.** Both are intended targets from the
start.

## What it does

FENSTERWechsel configures the desktop so that people coming from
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
upgrade. A dconf setting does. FENSTERWechsel only touches settings –
which is why every improvement GNOME and Plasma ship later stays
intact.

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
FENSTERWechsel configures.

## Using it without a terminal

After the first run, FENSTERWechsel adds entries under **System
Tools**. Which ones depends on where you currently are:

| State | Entries |
|---|---|
| original desktop | Klassisch · Modern |
| switched over | Klassisch · Modern · back |

"Back" would be a click into the void while you are already there –
so that entry only appears once it can do something.

**Where the panel sits is dash-to-panel's own setting:** right-click
the panel, then *Dash to Panel Settings*. Four buttons at the top –
bottom, top, left, right – with the panel thickness next to them. It
shows the effect immediately and does more than FENSTERWechsel would
offer. Duplicating a feature the original handles better does not
make a program more helpful, only bigger.

The command line still offers it, see `--leiste` below.

**No need to log out.** Changes are visible within seconds. Only when
the shell does not yet know an extension – right after installing it –
does the program say so.

On GNOME the entries are additionally grouped in the application
overview and pinned in the start menu.

## On the command line

First look at what would happen:

```
fensterwechsel bericht
```

Then, if it fits:

```
fensterwechsel anwenden --wirklich
```

Without `--wirklich`, nothing happens. The dry run is the default and
shows every command that would be executed.

Style and panel position are independent of each other:

```
fensterwechsel anwenden --wirklich --stil zentriert --leiste links
```

| Option | Values |
|---|---|
| `--stil` | `rand` (default), `zentriert` |
| `--leiste` | `unten` (default), `oben`, `links`, `rechts` |

What you leave out stays as it was. Moving the panel keeps your style,
and vice versa.

To undo:

```
fensterwechsel zurueck
```

A backup is taken before the **first** run, and only then. Later runs
leave it alone – otherwise the "before" state would itself be a
switched-over one after the second run.

If there is no backup, `zurueck` restores the factory settings rather
than refusing. Someone sitting in front of a desktop they cannot work
with is not helped by "no backup found".

Why each feature is included:

```
fensterwechsel erklaeren
```

## The nine features

| | GNOME | Plasma |
|---|---|---|
| Taskbar at the bottom | Dash-to-Panel | built in |
| Start menu with app list | ArcMenu | built in |
| Window buttons on the right | setting | built in |
| Alt+Tab switches single windows | setting | built in |
| Windows snap into corners | Tiling Assistant | built in |
| Double-click in the file manager | setting | setting |
| List view with columns | setting | setting |
| Icons on the desktop | Desktop Icons NG | built in |
| Familiar keyboard shortcuts | setting | setting |

Plasma already does six of the nine by itself. That is not a shortcoming
of the program but the result – and the report says so, to stop anyone
hunting for a fault that isn't there.

On GNOME there is more: a wallpaper matching the style, a custom start
button icon and a nearly transparent panel.

## On GNOME: four extensions

They come from Debian's package sources, not from this repository:

```
sudo apt install gnome-shell-extension-dash-to-panel \
                 gnome-shell-extension-arc-menu \
                 gnome-shell-extension-tiling-assistant \
                 gnome-shell-extension-desktop-icons-ng
```

Also recommended, because GNOME 48 dropped the category icons for the
start menu from Adwaita:

```
sudo apt install adwaita-icon-theme-legacy
```

FENSTERWechsel contains no third-party code. It installs nothing and
only configures what is present – anything missing appears in the
report as a note, together with the command to install it.

## How it is built

A **feature catalogue** describes *what* makes a desktop familiar –
without a word about how to configure it. Two **backends** answer every
feature for their desktop, including with "not possible here".

A backend **executes nothing**. It returns which commands would be
needed. This has three consequences:

- The dry run is not a reimplementation but the same code as the real
  thing, minus the last step.
- The tests run without GNOME and without Plasma – including on
  GitHub's runner, which has no desktop.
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

That is why the source carries long explanations. Not because the code
is complicated, but because the reason for these lines becomes
invisible the moment you forget it.

## Test environment

`vm/` holds the recipes for two virtual machines to verify both
backends against:

```
vm/vm-anlegen.sh debian    # Debian 13 with GNOME
vm/vm-anlegen.sh arch      # Arch Linux with KDE Plasma
```

Both install unattended. They are throwaway machines with an open
password – none of that belongs on a real computer.

`vm/in-vm.sh` runs commands inside them, `vm/datei-in-vm.sh` copies
files in – both through the qemu guest agent, without SSH.

## Status

Both backends run on real systems: GNOME 48 on Debian 13, Plasma 6.7.5
on Arch. 134 tests that need no desktop.

Open points are listed in [TODO.md](TODO.md). The biggest: the Plasma
backend does not know the styles and panel positions yet – there the
panel is still only "already correct".

## Contributing

This is a private project. Bug reports are welcome.

## Licence

MIT – see [LICENSE](LICENSE).
