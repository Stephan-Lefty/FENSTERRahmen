[Deutsch](CHANGELOG.md) | [English](CHANGELOG.en.md) | [Back to the README](README.en.md)

# Changelog

The version number lives solely in `fensterrahmen/__init__.py`.

## Unreleased

### Pinned applications can be reordered in the panel

Reported by Stephan on 9 Dec 2026: "I can't move the icons in the
panel."

The order has always come from GNOME's own list
(`org.gnome.shell favorite-apps`) and still does – a list of our
own would be a second truth. What was missing was a way to change
it **from the panel**; previously that needed `gsettings`, which
is not something to ask of someone switching over.

**Pinned ones only.** What follows them are running applications in
most-recently-used order – that comes from Mutter and could not be
stored. An icon you can move that jumps back at the next window
switch is worse than one that cannot be moved at all.

**Two bugs on the way, both at the same point.** First the icon
appeared **twice** after the drop, then **both were gone**. The
cause was dragging the button *itself*: DND unparents it, and after
the drop two things happen at once – DND puts it back, and the
panel rebuilds because the order changed. Whichever finishes first
decides between double and none.

GNOME's own dash does it the other way round, and so do we now: **a
copy is dragged**, the original stays put.

The arithmetic lives in `leistenrechnung.js` with 20 assertions.
The case that barely shows on screen: dragging an icon from slot 1
to slot 3 points at a gap the icon still occupies – without the
correction it lands one slot early, and only when dragging
backwards.

### Five findings at the device – four of them from Stephan's test

The context menu from 7 Dec 2026 had been built but never clicked.
On 9 Dec 2026 Stephan went through it, and it turned out how much
of it did not work at all.

**Right-click did nothing.** The journal held 14 errors – all from
`startmenue.js`, an older site. Not one came from the desktop,
because the handler was never called. The reason: `St.Button` only
reacts to the primary button by default. It passes the **press** of
the secondary button on, but the **release** then no longer travels
through the button – and that is what the menu hung on. It now
hangs on the press, the path that demonstrably arrives: the double
click uses it.

**Renaming did not work.** `St.BoxLayout` has not known `vertical`
since GNOME 49; it is `orientation`. The same rename caught us on
24 Nov 2026 already. The error only appears when the dialog is
built, not when the file loads – which is why it went unnoticed.

**The menu could not be closed** except by choosing something. A
`PopupMenu` on its own lacks the `PopupMenuManager` that catches
Escape and the click outside. A menu that forces an action you did
not want is worse than one that never opens.

**Icons did not move aside for a relocated panel.** The work area
was right all along – the panel reserves its space properly. Nobody
asked for it again: we listened to `monitors-changed`, which
reports a second monitor, not a moved panel. Now it is
`workareas-changed`.

**GNOME's overview was in the way after login.** It has shown on
every start without an open window since GNOME 40. For someone
switching over that is backwards: they log in and want a desktop,
not a full screen to dismiss first – and they do not even know
they are supposed to click. It is now closed on
`startup-complete`.

### New text file and folder colour in the desktop menu

**"New text file"**, right below "New folder" – on Windows, "New ▸
Text Document" is the most used entry there. With counting, and the
number goes before the extension.

**The folder colour** as a submenu on right-clicking a folder:
eight colours with a dot in front and "Default" to reset. It
already existed – in the file manager and on the command line –
just not where the folders you want to tell apart actually sit.

Colouring goes through `fensterrahmen ordnerfarbe`, the same tool
the file manager uses. Building it again in JavaScript would mean
maintaining one thing in two places – and the second would be the
worse one, because the extension has no tests.

Folders only: the coloured icon is a folder image.

The colour list now lives in two places – Python for the file
manager, GJS for the desktop. **A test compares them** so they
cannot drift apart.

### The plate behind the labels is adjustable

Stephan on 8 Dec 2026, right after it had been built: "Can the
shadow behind the text be adjusted with a slider?"

New key `schreibtischschild`, 0 to 100 percent, default 55. The
control sits in the preferences window among the icon sizes – where
you look next once the icons catch your eye.

**0 turns the plate off.** White text with a shadow remains, which
is exactly the previous state. That is spelled out in the
control's subtitle: a slider whose lower end means something other
than "less" leaves people guessing.

**It takes effect immediately.** The opacity lives in each icon's
own style, so a change triggers a redraw – a slider that only works
after the next login is not a slider. Played through in the Arch
VM: 95 %, 0 % and back to the default, each time without logging
out and without a single error line in the journal.

Why adjustable rather than fixed: how much plate a desktop takes
before it looks like a grid of boxes depends on the wallpaper and
on taste.

### Desktop icon labels are legible now

Until 8 Dec 2026 this changelog claimed that white text with a
shadow was "legible on any wallpaper, light or dark". **It was
not** – and specifically not on
`blaue-wellenlandschaft-light-mode`, the very image FENSTERRahmen
sets by default. Its top-left corner is almost white, and that is
exactly where the icons sit. A black shadow carries little on
white.

Found by looking at the screen in the Arch VM, not by a test: a
test would only have repeated the claim.

There is now a **dark, semi-transparent plate** behind the text, as
on Windows and in DING. It works on any background because it
covers that background exactly where contrast matters. 55 % rather
than opaque – the desktop should keep a wallpaper, not become a
grid of boxes.

**Two small things had to come along:**

The label now gets a **maximum width instead of a fixed width.**
Previously it was always as wide as the cell; with a plate behind
it, that would have been a bar across the cell rather than a tag
around the name.

And it now wraps **inside a word as well** (`WORD_CHAR`). Pango's
default only breaks at spaces: "Persönlicher Ordner" went to two
lines, "Urlaubsbilder" became "Urlaubsbil…" although there was room
below. One-word folder names are the normal case, though.

### Ctrl+Alt+W toggles between GNOME and FENSTERRahmen

Requested by Stephan on 7 Dec 2026: "A key combination as the
standard way to switch from GNOME to FENSTERRahmen and back."

There is no new mechanism behind it, only a switch:
`fensterrahmen wechseln` asks the stored state and calls either
"anwenden" or "zurueck". **No dry run** – a key that prints a
report does nothing for the user; and it is not dangerous, because
the opposite direction sits on the same key.

**The key is measured, not guessed.** In the Debian VM every
gsettings schema of GNOME 51 was searched for `<Control><Alt>`.
What is taken there: arrow keys (workspaces), F1–F12 (VT switch),
Delete (logout dialog) and `Super+Ctrl+digit`. **Ctrl+Alt+letter:
zero hits.**

**Not Ctrl+Alt+D**, although that was the first suggestion: on
Cinnamon, MATE and Xfce it has meant "show desktop" for years, on
Windows it is Win+D, and FENSTERRahmen itself puts Super+D there. A
key that does something familiar, only much bigger, is the nastiest
kind of surprise.

**Two traps lay on the way, both of which strike silently:**

*The one-way street.* "zurueck" clears
`/org/gnome/settings-daemon/plugins/media-keys/` – exactly where
the shortcut lives. After the first press you would end up in GNOME
with no way back. The shortcut is therefore re-created after
"zurueck", but **only if it is missing**: anyone who moved or
deleted it themselves does not get it back against their will.

*The wrong PATH.* A custom shortcut is not launched by the login
shell but by the session daemon. After a user installation
`fensterrahmen` lives in `~/.local/bin` – present in the login
shell, not necessarily in the daemon's environment. The shortcut
therefore gets the **full path** instead of the name.

Changing or disabling it needs no help from us: custom shortcuts
appear in GNOME's settings under "Keyboard – Custom Shortcuts".

### The desktop has a context menu

Stephan found the gap on 7 Dec 2026, by way of a wrong hunch: "I
can't delete them any more." The permissions were fine – there was
simply **no way** to delete, rename or create anything on the
desktop. Anyone wanting to clear something away had to open the
file manager.

It had vanished silently when Desktop Icons NG was replaced,
because what got checked was whether icons are *drawn*. **A
replaced third-party extension is only replaced once you have gone
through how it is operated, not how it looks.**

| Right-click on | Menu |
|---|---|
| folder, file | Open · Rename… · Move to trash |
| launcher | Run · Rename… · Move to trash |
| trash | Open · Empty trash |
| home folder | **only** Open |
| empty desktop | New folder… · Change background… · Display settings… · Settings |

**The home folder gets no "Move to trash".** It is not an entry on
the desktop but a route to a place; renaming it would rename the
home directory. One click between the user and their data is not
enough distance – there is a test for exactly that.

**Trash, never delete**, everywhere. `Gio.File.trash()` puts the
file where it can be found again; it only becomes final via "Empty
trash". A desktop holds what you currently need, and a misclick
must not be irreversible.

**The empty desktop leads to GNOME's settings.** On Windows the
same right-click leads to "Display settings" and "Personalise";
both are separate pages in GNOME that can be opened directly
through their `.desktop` file. Not by calling
`gnome-control-center <page>`: the page name is an internal string
that is free to change between releases.

**Errors are reported visibly**, not written to the journal. That
is exactly why the broken double click went unnoticed for two
weeks.

The surface layer became `reactive` for this – but only the
right-click is consumed. Everything else keeps propagating
downwards, otherwise the layer would swallow clicks that GNOME or a
window underneath expects.

Which entry gets which menu lives in `schreibtischrechnung.js` and
is covered by 19 further assertions.

### GNOME's system settings now appear in the start menu

Stephan on 7 Dec 2026, after searching the menu for "benutzer" and
getting **"Nothing found"**: "We obviously need to make GNOME's
settings available under FENSTERRahmen as well. Otherwise you
always have to switch back to GNOME."

The cause was a decision that had been right for a long time.
FENSTERRahmen let `NoDisplay=true` exclude everything – that is how
a program says "I am a helper, not a menu entry". **GNOME's 27
settings panels carry it too**, because GNOME surfaces them through
its own search provider in the overview – and that is precisely
what FENSTERRahmen hides. So the route was closed, even though each
panel ships its own `.desktop` file with a localised name and
keywords: `gnome-users-panel.desktop` is called "Benutzer" and
knows "Anmeldung", "Passwort", "Kindersicherung".

**The resolution is not to ignore `NoDisplay`** but to admit
exactly one category: `X-GNOME-Settings-Panel`. Only the settings
panels carry it, and they land solely in the **Einstellungen**
group – where someone switching over looks for the control panel,
not among the applications.

This applies to the list **and** the search. And it is automatic:
whatever panels a future GNOME adds show up the next day. A
hand-maintained list would be exactly the kind of upkeep that goes
stale unnoticed at the next upgrade.

The button at the bottom of the menu stays as it is – it opens the
settings as a whole.

The rule lives in `menuerechnung.js`, without a `gi://` import and
checked by 15 assertions. That matters here because the fault does
**not** show on the running menu: a missing entry looks like a
program that is not installed.

### Fixed: double-clicking on the desktop opened nothing

Reported by Stephan on 7 Dec 2026: "The home folder and the trash
can't be opened either!"

```
TypeError: ereignis.get_click_count is not a function
```

**The same class of fault as `get_maximized()` in the corner snap** –
an interface that vanishes between two GNOME releases. And the same
trap: the exception lands in the journal, which is to say nowhere
anyone looks. On screen it looks like "does nothing".

Looked up rather than guessed, in `Clutter-51.typelib`: there is
neither `click_count` nor `ClutterClickAction`. What remains on the
event is `get_button`, `get_coords_abs`, `get_source`, `get_state`,
`get_time` and `get_time_us`.

The double click is therefore **counted ourselves**, from time and
pointer position. The arithmetic lives in `schreibtischrechnung.js`,
where it can be checked without a running shell, and gained nine
assertions. Three of them are the actual point:

- **Two quick clicks on two different icons** are not a double
  click. Without the position check the second entry would open.
- **The interval comes from GNOME**
  (`org.gnome.desktop.peripherals.mouse double-click`, 400 ms
  there), not from our code. Someone who raises it because their
  hand shakes means the desktop too.
- **The clock wraps.** `get_time()` is 32-bit and returns to zero
  after roughly 49 days. Without the check for a negative
  difference, a single click would become a double click afterwards.

**Why no test caught it:** what was tested was that icons are
*drawn* – and they were. Nobody had clicked. That is precisely why
"check the double click at the device" had been in the TODO since
25 Nov 2026.

### The wallpapers are now genuinely 4K

Stephan on 5 Dec 2026: "The wallpapers shouldn't go, they should be
optimised for 4K."

They were **3840 × 2161** – one pixel too tall. That sounds like
nothing and is the difference between "fits" and "gets rescaled": an
image that does not line up is scaled to the screen size by GNOME,
and that costs exactly the sharpness 4K images are shipped for. The
one row is **cropped**, not resampled – a resize would have
recomputed all 2160 remaining rows and softened the whole picture.

**And PNG became JPEG: 66 MB turn into 9.6 MB.** Measured, not
guessed – the distance from the original is **45.5 to 49.7 dB PSNR**,
and beyond 40 dB there is nothing left to see. Measured alongside for
comparison: a 256-colour PNG would have been *four times the size*
and, at 41 dB, *worse*. What mattered was 4:4:4 – JPEG's default
halves the colour resolution, and with these motifs it is the colour
that carries the image.

A lossless PNG would have been the more expensive kind of honesty
here: five times the space for a difference the screen does not
show.

**Two new tests hold that in place** – that each of the twelve images
measures exactly 3840 × 2160 and that none grows past 2 MB. The
reason is not today but the next image: one that is too small barely
shows on screen, it is merely a little softer. Which is precisely why
there needs to be a place that rejects it. The test reads the
dimensions out of the JPEG header, without a library – twenty lines
that run on any runner.

**Two further images are gone entirely.** `hintergrund-gnome.png`
and `hintergrund-vertraut.png` sat in the package at 1672 × 941 – a
bare quarter of 4K. Upscaling does not help there, and Stephan
scrapped them rather than have them regenerated.

What takes their place is **not another image but none at all**, and
that fits better: "original" means "the way GNOME means it" – so
GNOME's own image is the right answer. If the motifs are missing,
whatever the user has stays. And `zurueck` without a backup now
**resets** the two keys instead of writing an image of ours.

**The trap in that has its own test:** `hintergrund()` may now
return `None`. Fail to catch it and you write `file://None` into
dconf – GNOME accepts that without a murmur and shows the base
colour. A white desktop, without a single error message.

### Icons on the desktop – the last third-party extension falls away

FENSTERRahmen now works **without a single third-party shell
extension**. There were four: dash-to-panel and ArcMenu (20 Nov
2026), tiling-assistant (24 Nov 2026) and now Desktop Icons NG.

Of its **1,337 lines** FENSTERRahmen needed a fraction. What decided
the scope was a look at a real desktop – Stephan's, on 25 Nov 2026:
**7 application launchers and 5 folders.** A version along the lines
of "trash and home folder will do" would have made those twelve
entries disappear, and that is worse than no desktop icons at all.

What `schreibtisch.js` draws:

- **home folder and trash** first, always in the same place
- then everything in `~/Desktop` – **folders before files**, both
  alphabetically
- filled **column by column**, down first, then the next column. That
  is how Windows and DING do it, and it is the right choice because
  space downwards is scarce and space to the right is plentiful
- `.desktop` files show their **`Name=`**, not the file name, and a
  double-click **runs** them instead of opening them
- labels in white with a shadow – *that was not enough, see above;
  since 8 Dec 2026 there is a dark plate behind them*

**The sort order is not cosmetic.** With a plain `<`, "Ärger" would
end up after "Zettel", because Ä has a higher code point than Z. On a
German desktop that stands out immediately; in the VM it does not,
because a wrongly sorted desktop still looks like a desktop. Which is
why the arithmetic lives in `schreibtischrechnung.js` – without a
single `gi://` import – and `tests/schreibtisch.test.js` checks it
with 21 assertions on a runner with no desktop.

**A deliberate decision that went the other way than with the corner
snap:** drawing happens in `Main.layoutManager._backgroundGroup` – a
private interface. DING uses a separate process with its own window
for this, and that is exactly what forced two workarounds in
`fenster.js` and `faerbung.js` so its window would not show up as a
button in the panel. For the corner snap I left `_tilePreview` alone
and went without the preview; here there is no public route that does
the same job, and the alternative would be a second process with all
that follows from it.

**The size comes from the same setting as the panel's.** The "On the
desktop" row in the preferences window is therefore gone – it set
Desktop Icons NG's schema and would have had no effect after the
rewrite. Two sliders for the same feeling would be one slider too
many.

### Fixed: "log out once" for something FENSTERRahmen switched off itself

A bug that only came into being with our own extensions. After a
completely successful run, the program asked the user to log out and
back in for tiling-assistant and Desktop Icons NG – that is, for
precisely the extensions FENSTERRahmen had switched off a line
earlier, because it takes over their job.

The check asked whether the state was **not** `ACTIVE`. For a
switched-off extension that is true. What was meant was
`INITIALIZED` – "the shell has never loaded it", the only case where
logging out helps. `DISABLED` is a decision, `INITIALIZED` an open
step.

On top of that: only the four **third-party** extensions were
queried. Our own – the only one whose absence leaves the desktop
empty – was not on the list. It is now first on it.

A wrong instruction is worse than none: anyone who logs out, comes
back and reads it again will look for the fault in themselves.

### Snapping into corners – without a third-party extension

Stephan on 24 Nov 2026: "I want as few third-party products in here
as possible!"

Corner snapping used to require
`tiling-assistant@leleat-on-github` – 671 lines, of which
FENSTERRahmen needed exactly **one idea**: drag a window into a
corner and it should get a quarter. That now lives in `ecken.js` and
costs about 90 lines.

**GNOME still does the halves.** Rebuilding them would mean two
mechanisms for the same thing, getting in each other's way. We only
touch what Mutter leaves alone.

If tiling-assistant is still installed it gets switched off –
otherwise both react to the same drag, and whichever writes last is
down to chance.

**The gesture is the one from Windows, in two steps:** first to the
edge (GNOME does that, half the screen), then grab the half again
and drag it up or down – that turns it into the quarter. Dragging
freely into a screen corner works too.

**Three bugs stood in the way, all found on the machine.** The first
version worked in not a single attempt, and each reason was a
different one:

1. **A crash.** `get_maximized()` is gone in GNOME 51 –
   `TypeError: fenster.get_maximized is not a function`. The corner
   was detected, then the Shell threw, and the window stayed half
   off screen. To the user that looks like "does nothing". We now
   ask instead of assume, so that one edition still covers 48
   through 51 – the same situation as `St.BoxLayout.vertical`
   between 48 and 49.

2. **`edge-tiling` was off.** The feature is called "windows snap at
   the edge **and** in the corners", yet it never touched the edges.
   The key was `false` in the Arch VM and in the GuideOS VM alike –
   half the promise had never been kept. Nobody noticed because
   tiling-assistant brought its own snapping and never needed
   Mutter's.

3. **Measured in the wrong place.** The first version looked for the
   pointer inside a 48×48 pixel square in the screen corner. On a 4K
   display that is 1.25 % of the width – and the user aims with the
   **window**, not with the pointer. The trace from the VM showed it:

   ```
   pointer=1921,31   window=0,0 1920x2116
   ```

   Mutter had long since tiled it left; the pointer sat in the
   middle of the title bar. When the window is already a half, only
   the pointer's **height** decides now – the side is already
   settled.

**Fully verified on the machine:** top-left and bottom-right snap,
and a half released halfway down stays a half. The last point
matters most – were the rule too eager, you could never just move a
half again.

**No preview, and the TODO says so.** Mutter shows a translucent
outline when you drag to an edge; there is none for corners. The
outline belongs to Mutter (`Main.wm._tilePreview`) – a private
interface that can vanish between two GNOME releases. So you only
see it worked once you let go.

That leaves **one** third-party extension: Desktop Icons NG for the
desktop icons.

### The first tests for the extension

The extension was roughly 3,800 lines of GJS and **completely
untested**. Every bug in it only showed up in a VM – and mouse
gestures not even there.

The arithmetic behind corner snapping therefore lives in its own
file without `gi://` imports (`eckenrechnung.js`), and
`tests/ecken.test.js` checks it with gjs: 19 assertions, including
the most important case – at the left edge halfway down there is
**no** corner, that is GNOME's half.

The CI run now also syntax-checks all ten modules. A typo otherwise
stops the extension from loading at all, and GNOME reports that only
in the user's journal – that is, nowhere anyone looks.

### KDE Plasma has been removed

Stephan's decision on 24 Nov 2026: **FENSTERRahmen is a GNOME tool** –
for Debian and for Arch.

There had been a second backend for KDE Plasma from the start. The
first real run on 23 Nov 2026 showed why it is better gone:

- Plasma brings **six of the nine** features out of the box. Click
  "FW: Classic" and nothing happens – and the program does not say why.
- Of the remaining three, **two never arrived**: Dolphin's details view
  and Super+E. Both were written into files while the responsible
  service keeps them in memory and writes the file itself.
  `kglobalaccel` was not even running.
- It still reported "4 of 4 done".

Half a backend that reports success is worse than none.

**Anyone starting FENSTERRahmen on KDE now** gets a sentence from
`BEKANNT_UNPASSEND` – as with Cinnamon, Xfce, MATE, LXQt and Budgie,
with a reason: Plasma can do six of the nine itself.

Removed: `fensterrahmen/plasma.py`, `tests/test_plasma.py`,
`vm/arch-kde-setup.sh`, the `arch` VM target, and the Plasma branches
in `sicherung.py` and `__main__.py`. 198 tests, green – even without
GNOME installed.

What was once there lives in the history:
`git log -- fensterrahmen/plasma.py`.

Two findings from the first real run on Debian 13 (GNOME 48) and Arch
(GNOME 51) on 23 Nov 2026. Both affect machines that previously ran
FENSTERWechsel.

### The old UUID stayed forever

`enabled-extensions` still held
`fensterleiste@fensterwechsel.stephanlefty.de` while its folder was
long gone. GNOME looked for a missing extension at every login and
reported "does not exist".

The cleanup hung on the wrong condition: the entry was removed **only
if the folder was still there**. Anyone who lost the folder another way
– a fresh install, say – kept the entry. The list is now cleaned
regardless of the folder.

`gnome-extensions disable` is no help here: it requires the extension
to exist and otherwise answers "does not exist" without doing anything.

### "zurueck" brought it back

The backup dates from before the first run – and the old UUID was still
in it. So `fensterrahmen zurueck` dutifully restored it, right after
`anwenden` had removed it. The cleanup now runs again after restoring.

A backup should restore the state of that day – but not an entry that
already pointed nowhere back then.

### CI had been red since 21 Nov 2026

Noticed during the push on 23 Nov 2026. Four tests failed – **none of
them because of a bug in the program**; all four because they silently
assumed `magick`, `kwriteconfig6`, `gsettings` and `dconf` were
installed. They are on the development machine, not on the CI runner:
green locally, red there, unnoticed for two days.

The cause behind the cause is a Python trap:

```python
def hole_gnome_zurueck(ordner, ausfuehren=subprocess.run):
```

The default is bound **at import time**. A later `monkeypatch` on
`subprocess.run` never reaches it – the test patched nothing and
actually tested the machine. Four functions were built that way; they
now bind late.

Also: the icon test skips itself when ImageMagick is missing, and the
CI run installs it so that it really runs there.

### Also

- `zurueck` now says that the wallpaper stays when it is one of ours.
  It is only ever set where none was configured; restoring would mean
  restoring *empty*. Why `/org/gnome/desktop/background/` is
  deliberately absent from `GNOME_PFADE` is now explained in the source.
- Three more tests (215).

## 0.3.0 – 20 November 2026

**FENSTERRahmen now runs on GNOME 48 through 51** – from a single
edition.

### The Super key opens the start menu

The last foreign body: on the familiar system this key opens the
start menu; under GNOME it opens the overview – precisely what
FENSTERRahmen sets out to hide.

**Rehung, not rebuilt**, the same principle as for the clock and
system icons. GNOME reads the key via `org.gnome.mutter
overlay-key` and then calls `Main.overview.toggle()`. We replace
that single method. A keybinding of our own was not an option –
Mutter only accepts combinations containing at least one ordinary
key.

**A second press closes it again**, which took a second change:
GNOME permits the key only in certain action modes, and **POPUP is
not among them** – which is exactly the mode the shell is in while
a menu is open. Mutter then swallows the press entirely. Stephan's
observation – "not even a flicker" – was the clue: a delivered but
ignored keypress would have left a trace somewhere.

Switchable, on by default. Also: **Super+D shows the desktop.**

### GNOME 48 to 51 from one edition

A third test environment – Arch with GNOME Shell 51.1 – found three
bugs that were invisible on Debian:

- **`St.BoxLayout.vertical` is gone.** The extension would not even
  start under GNOME 51. `orientation` works in both: GNOME's own
  code already uses it 42 times under 48, and `vertical` not once.
- **`metadata.json` listed only `48`.** GNOME 51 therefore marked
  it *out of date* and refused to enable it. It now lists 48 to 51
  – but only after it actually ran there. A version list is a
  promise, not a wish.
- **The check for the Nautilus binding** pinned `4.0`. Arch ships
  `4.1`, so the check reported "missing" while the binding was
  there. The extension itself pins nothing.

Verified on both: Debian 13 with 48.7 and Arch with 51.1, both
ACTIVE, panel present, no errors.

### One copy that masked everything

`~/.local/share/gnome-shell/extensions` takes **precedence** over
`/usr/share`. With an older version sitting there, the shell loaded
that one – and every system-wide install looked as though it had
done nothing. This invalidated several checks over a full day, and
one of them had carried a decision.

`installieren.sh --system` now warns about it and names the command
to remove it; `deinstallieren.sh` clears both locations.

The worst kind of bug in this project is not the setting that does
nothing – it is the **check** that measures nothing and still
returns a result.

### Three decisions that led nowhere

Recorded so nobody reopens them:

- **Ctrl+Alt+Del stays the logout dialog.** On Windows the sequence
  does not open the task manager but an intermediate screen with
  *Lock, Sign out, Task Manager*. GNOME's dialog is closer to that.
  The system monitor sits on Ctrl+Shift+Esc.
- **The three quick-settings icons stay.** Since GNOME 43 they are
  one button; merging them would have changed the looks, not the
  behaviour.
- **Dragging windows in the workspace preview is dropped.** Three
  windows in a 51 × 30 pixel tile yield three handles that overlap.

### Numbers

209 tests, CI against Python 3.11 and 3.13. Three test
environments: Debian 13 with GNOME 48, Arch with GNOME 51, Arch
with Plasma 6.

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

### Icon themes

**What is offered is what is installed** – recognised by content,
not by name: a directory is an icon theme if it has an
`index.theme` and a folder icon somewhere under `places/`. What is
missing is named together with the install command for *this*
distribution (`papirus-icon-theme`, `numix`, `faenza` – all three
in Debian's `main` and therefore DFSG-free). Nothing is installed.

**The folder colour moves along when you switch themes.** That was
the knot: our coloured theme *is* an icon theme, so it is the same
switch. Choosing Papirus lost the colour; keeping the colour
brought Adwaita back. One of the two always disappeared, and
neither said why.

Inheriting from the chosen theme is not enough – then Papirus wears
our Adwaita folders, two visual languages in one theme. It took
three parts: inherit from the chosen theme, **take the folders from
the chosen theme**, and have the theme remember its base and colour
in its own `index.theme` – otherwise both are forgotten the moment
it is switched on, because `icon-theme` then points at itself.

For that, the folder hue had to be **learned** rather than entered:
read from `folder.svg`, the most saturated of its colours. Adwaita
`#62a0ea`, Papirus `#5294e2`, Breeze `#3daee9`. As a list of
constants it would need updating for every new theme – and until
then FENSTERRahmen would colour nothing and not say why.

Two decisions you cannot see in the result: **symbolic icons are
not coloured**, they follow the text colour – nailing that down
would make the folder hard to see in one of the two styles. And
**symlinks stay symlinks**: Papirus stores every folder colour as a
link to the same file; written out that would be the same content
1098 times.

### The Super key opens the start menu

The last foreign body: on the familiar system this key opens the
start menu; under GNOME it opens the overview – precisely what
FENSTERRahmen sets out to hide.

**Rehung, not rebuilt**, the same principle as for the clock and
system icons. GNOME reads the key via `org.gnome.mutter
overlay-key` and then calls `Main.overview.toggle()`. We replace
that single method; the key handling itself stays GNOME's job. A
keybinding of our own was not an option – Mutter only accepts
combinations containing at least one ordinary key.

If the overview is already open, GNOME wins. Otherwise the key
would be a trap: it could open the overview by another route and
then not close it.

**A second press closes the menu again** – which took a second
change. GNOME permits the key only in certain action modes, and
**POPUP is not among them**; that is exactly the mode the shell is
in while a menu is open. Mutter then swallows the press entirely:
no signal, no key event, nothing to intercept. Stephan's
observation – "not even a flicker" – was the clue: a delivered but
ignored keypress would have left a trace somewhere. The default is
restored on disable.

Switchable, on by default. Also: **Super+D shows the desktop.**

### Sizes in one place

Three rows beneath each other: **in the panel** (in pixels, 16 to
32), **on the desktop** (four steps) and **in the file manager**
(five steps). The same question is asked in three places in the
system and named differently three times.

**The units are not reconciled.** Turning them into one slider
would be tempting and wrong: four steps and five steps do not
divide into each other, and "Normal" means something different in
each place. Three honest rows beat one that guesses.

**Start button and workspaces grow along.** The start button stays
four pixels larger than an application icon – it is not an
application but the way to all of them – but never larger than 32:
it has no running indicator beneath it and may be taller, just not
taller than the panel. The workspace preview gets the icon height
minus two and keeps its aspect ratio. At the default of 22 this
yields exactly the previous values – a change that changes nothing
at the old value is easier to check than one that shifts everything
a little.

Measured in the 44-pixel panel, so it does not stay a matter of
eyeballing:

```
before                 after
applications   3-40    start button    3-40
workspaces     8-35    applications    3-40
                       workspaces      3-40
```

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

### Installing

There is now an `installieren.sh` at the top level. Before, there
was one for the extension only – and three parts belong in three
places, none of them guessable: the program, the extension with its
compiled schema, and the wallpapers.

**The images now live where Debian's do**, under
`/usr/share/backgrounds/fensterrahmen` beside
`/usr/share/backgrounds/gnome` – or, without privileges, under
`~/.local/share/backgrounds/fensterrahmen`. The search looks for *a
file*, not for the directory: an empty directory first in line – the
remains of an uninstall, say – would otherwise win, and the chooser
would show six empty tiles.

If `pip` is missing, the script names the command for *this*
distribution instead of failing with "command not found" – the same
rule as everywhere else in the program.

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

### Sixteen bugs of one kind

The list in the README has grown from five to sixteen. All share
one shape: **a value that is set and does nothing**, with no error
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

Four more arrived while building the size settings, and one of
them had consequences at every login:

- **The pinned applications were missing after every start.**
  `_leisteAufbauen()` calls `_auffrischen()` at the end, but
  `this._einstellungen` was created *afterwards*. It read from an
  object that did not exist yet – and `?.` together with `?? []`
  does not report that, it returns an empty list. The panel only
  filled up once something else triggered a rebuild.
- **The workspace switcher touched disposed objects.** Disconnecting
  the signals was guesswork: try the `workspace_manager`, fall back
  to `display` in the `catch`. But GObject does not throw there – it
  prints a warning and does nothing, so the `catch` branch was dead
  code.
- **The icon theme grew with every switch.** It was written into the
  existing theme; after Papirus → Adwaita it held 5503 SVGs in 18 MB,
  of which `index.theme` named exactly 14. It is now built alongside
  and swapped in: 80 KB.
- **The preview only grew on the inside.** The stylesheet pins
  `.vorschau` to 38 × 24, and a class rule beats the size a child
  asks for. Measured afterwards: unchanged.

Plus another that stayed hidden for so long for one reason: `_rufe`
was missing from the preferences window – the method that invokes
the command. The same deletion script that took `_symbole` had
removed it too. `_symbole` showed up at once because the window no
longer opened; `_rufe` did not, because the two buttons beside the
folder colour only reach for it on *click*. That is the quietest
form of the same bug: no wrong value, the button was there, the
behaviour was not.

Plus a lesson that is not in the code: three times the logic sat in
the Nautilus extension instead of the command. That extension is
only loaded when the file manager starts – so it worked sometimes
and sometimes not. **What has an effect belongs in the command; what
merely points at it belongs in the menu.**

### Numbers

204 tests, CI against Python 3.11 and 3.13. The extension has been
exercised on the Debian 13 VM – panel on all four edges, both styles,
start menu, search, both context menus, colours, and the way back to
GNOME. The theme switch was played through there with Papirus
installed: 5489 folder icons in the same colour, `folder-red.svg`
stays red.

**A lesson about checking itself:** `gnome-extensions disable/enable`
does **not** reload the JavaScript modules – the shell keeps them in
memory. Three checks therefore ran against the old state and looked
as though the change had no effect. Only a fresh login shows what is
really running.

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
