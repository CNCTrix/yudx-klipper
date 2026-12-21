# Invite — YUDX 8-tool Klipper early build (`v0.1.14-test`)

The one invite, for everyone. Paste it as-is into an email, a DM or a forum
thread.

This folder is for whoever sends invitations. It is not part of the package:
readers start at [`docs/getting-started.md`](../docs/getting-started.md) and never
need anything here.

---

**Subject: Would you try this on your YUDX? (early build, mostly clicking)**

Hi — this is an early build of an 8-tool YUDX tool changer for Klipper, and I'm
putting together a pre-release test group: people with the real machine who can
try it and report back.

You don't need to be able to program. Most of it is clicking in the same web page
you use to start prints. Two parts need someone to type commands, and the page
below says exactly where they are, so you can get help for those rather than
guess.

**What it is.** Eight hotends on a board called a Hydra, one shared extruder, and
three ways to wire it. This build is the wiring, the board firmware and the
printer settings, in the order you do them. The printer itself - the printed
parts and the hardware - is a separate project:
https://github.com/dumplinglab/YUDX-tool-changer

**What it's for.** A setup someone can hand to a stranger and trust: install it,
say where the docks are, change tools, print. That can't be proven on a laptop;
your machine is what proves it. And there's one number I can only get from a real
printer: how much current all eight hotends pull together, measured with a clamp
meter.

**The honest part.** It has never been on a printer. It starts up without errors
in a pretend version of Klipper on a laptop, and that's everything anyone knows
about it. So there will be mistakes, and finding them is the point.

**Build:** https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.14-test
Open it on a computer rather than the phone app: it says what this build is and
isn't, the download is there, and it links the page to start from. Testers use
`v0.1.14-test` now; `v0.1.11-test` and older stay frozen for anyone already on
them, and the tags never move, so a report and the files it describes stay together.

**One line back when you reply:** which of the two carriage wirings you have - direct
wiring with nothing on the carriage, or the Mellow Fly Tool-Lite with a UTOC-1.
It decides which of my instructions apply to you, and I would like at least one of
each in the group.

**How it ends.** Report as you go - whenever a milestone passes, or something
stops you. You don't have to finish: "it got to step 8 and refused" is a useful
report. There's no deadline; the build stays put until the reports stop coming.

Don't start a print until the page says the first tool change has passed, and
don't try it on a machine you need working tomorrow. Thanks - even a short report
helps.

---

## Notes for whoever sends it

- Say which starting point they're in. If the machine is already built, wired and
  the boards flashed, tell them the page starts them at milestone 4.
- The real blockers for a non-terminal user are the board ID lookup, the flashing
  and the wiring. Budget help for those three; the rest genuinely is clicks.
- Don't send them a second download partway through; the tag is pinned for the
  window.
- Ask which wiring option they are on and keep a tally; aim for one of each of the
  three before treating the wiring as covered.
- Tell them a report can arrive mid-way; nobody is waiting for a finished run.
