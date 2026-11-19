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

## Usage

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

To undo:

```
fensterwechsel zurueck
```

The previous state is backed up before every run – with no switch to
turn that off. For a program that rearranges the desktop you operate it
through, this is not politeness: whoever loses the taskbar can no
longer find the terminal to get it back.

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

## On GNOME: four extensions

They come from Debian's package sources, not from this repository:

```
sudo apt install gnome-shell-extension-dash-to-panel \
                 gnome-shell-extension-arc-menu \
                 gnome-shell-extension-tiling-assistant \
                 gnome-shell-extension-desktop-icons-ng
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

## Test environment

`vm/` holds the recipes for two virtual machines to verify both
backends against:

```
vm/vm-anlegen.sh debian    # Debian 13 with GNOME
vm/vm-anlegen.sh arch      # Arch Linux with KDE Plasma
```

Both install unattended. They are throwaway machines with an open
password – none of that belongs on a real computer.

## Contributing

This is a private project. Bug reports are welcome.

## Licence

MIT – see [LICENSE](LICENSE).
