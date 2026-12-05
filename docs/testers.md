# For testers

This package has not been run on a physical printer yet. If you are thinking
about being the first, this page is what it involves, in plain language and in
the order you actually do it.

You do not need to be able to program, and most of it is clicking in the same web
page you use to start prints. There are two moments that genuinely need a
terminal - finding the new board's ID and flashing it - and they are called out
below so you can get twenty minutes of help for those two rather than stalling
halfway.

## What you are signing up for

- **About two hours** for the install, the first tool change and the heating
  check. The rest of the validation can be done over several evenings.
- **A browser on the same network as the printer,** and the printed machine.
- **A clamp meter** rated for at least 10 A. One measurement needs it, and it is
  the most useful number in the whole exercise.
- **A machine you can afford to have offline.** Nothing here has printed
  anything. Do not try it the night before a deadline.

Expect it to have mistakes. Finding them is the job, and a report that says
"it broke here" is a success, not a failure.

## The two moments that need a terminal

1. **Finding each board's ID.** The Hydra (and the toolhead board, if you have
   one) is identified by a long hex number that Klipper can only read with a
   command on the printer's own computer. There is no button for it in the web
   page.
2. **Flashing the Hydra.** Building the firmware is `make menuconfig` and
   `make`, then flashing the board. This is a terminal job.

Everything else below is clicking. If you have never opened a terminal, ask
whoever gave you this package to do those two steps with you - it is about
twenty minutes - and you can carry on alone afterwards. If your printer already
runs Klipper and the boards are flashed for the same connection type, you may
not need a reflash at all; the install notes say not to reflash boards that
already match.

## Step by step

**1. Download it.** On a computer, not the phone app (the app hides the button),
open the [test release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.0-test),
read the top, click the green **Code** button and choose **Download ZIP**.
Right-click the file and choose **Extract All** on Windows, or double-click it on
a Mac. Inside is a folder called `toolchanger` - that folder is the settings.

**2. Open your printer's web page.** The same address you use to start prints,
something like `192.168.1.50`. That is Mainsail or Fluidd. If your printer only
has a touchscreen and no web page, this package cannot be installed that way yet
- say so in the issue rather than fighting it.

**3. Put the folder on the printer.** In Mainsail click **Machine**, then
**Configuration**; in Fluidd it is the file/folder icon in the left bar.
Right-click in the list (or use **Create folder**) and make a folder called
exactly `toolchanger` - lowercase, no spaces. Open it and drag the extracted
files straight into the browser window. Wait until they have all finished
uploading.

**4. Tell Klipper to use them.** Click your own `printer.cfg` (not the one in
the new folder), click **Edit**, go to the very bottom, and add one line:

```ini
[include toolchanger/*.cfg]
```

Click **Save & Restart**. If it refuses to start, that is expected - the
settings still have blanks in them. Nothing is broken yet.

**5. Fill the blanks.** In each file in `toolchanger`, press Ctrl+F (Cmd+F on a
Mac) and search for two underscores: `__`. Every one has to be replaced with a
real value. There are two kinds: board and pin names, which are documented in
the [wiring guide](../wiring/README.md), and the board IDs from the terminal
step above. When no `__` is left anywhere, click **Restart Klipper** (the
circular arrow, top right) and it should come up ready.

**6. Tell it where the docks are.** At the bottom of the screen there is a
console box. It is just a text box, not a terminal - clicking in it and typing
is safe. Type this with your own numbers and press Enter:

```
SET_DOCK_ROW X=10 Y=200 PITCH=40
```

`X` and `Y` are the middle of the first dock; `PITCH` is the distance between
neighbouring docks. It answers with eight lines, one per tool. Until you do
this, changing tools is refused with a message about the dock not being
calibrated - that is the safety catch working, not a fault.

**7. First tool change, cold.** Work through [First tool change](first-change.md)
one dock at a time, with your hand near the stop button. It says what to type,
what the machine should do, and what each error message means. Do not print
anything until it passes end to end.

**8. The heating measurement.** [Hardware validation runbook](validation.md)
is the full sequence; if you only do one thing from it, do the heating part:
start all eight hotends and hold the clamp meter around the wire that feeds
them, and write down the highest number it shows. The settings assume it stays
under about 5 amps. Your reading either backs that up or proves it wrong.

**9. Report back** in
[Hardware validation (#7)](https://github.com/CNCTrix/yudx-klipper/issues/7).
Include your printer and boards, what your heaters are rated at, the Klipper
version (`cd ~/klipper` then `git describe --tags --always`), the package version
`v0.1.0-test`, which steps you did, and what happened versus what the page said
should happen. If something fails, copy the text out of the console box and
paste it - a photo of a screen cannot be searched or compared.

Stopping halfway is fine: "it got to the fourth tool and then did this" is a
good report.

## Two things that look like bugs and are not

- **Tool changes refused, "dock is not calibrated".** You have not run
  `SET_DOCK_ROW` yet. See step 6.
- **The dock row is off the bed.** The shipped row is a placeholder at Y = 0, so
  the standoff point can be outside the axis limits. Saving your real row fixes
  it; the bounds check says which coordinate and which limit.

## If you are the one inviting someone

Copy this and send it with the release link:

> This is a test build of an 8-tool YUDX Klipper configuration. It has never run
> on a real printer - it only loads in a virtual Klipper - so expect bugs, and
> finding them is the job. Read the release page first, then the "For testers"
> page in the repo, which walks through it click by click. Please don't print
> anything until the first tool change checklist passes, and don't try it on a
> machine you need working tomorrow. Report results in issue #7.
