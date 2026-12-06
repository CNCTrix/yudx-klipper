## R28 — Documentation for a first hardware tester (`8b8a728`–`0e2357a`, 2026-12-06, shipped in `v0.1.0-test`)

No config or script changes; this pass makes the package something a
non-developer can build, wire and report on.

- **The tester guide is in build order.** `docs/testers.md` (new in
  `8b8a728`, rewritten in `a4b4015`) now runs assemble, wire, flash the
  boards and record their IDs, install the settings, set the docks, cold
  first tool change, heating measurement, report. The earlier draft started
  at the Klipper install, which names boards and pins that do not exist
  until the wiring and firmware are done.
- **The build has an address.** The page links the upstream
  `dumplinglab/YUDX-tool-changer` for STLs, bill of materials, CAD and the
  assembly instruction PDF (`3b32514`), and a ready-to-assemble AliExpress
  kit in basic, expansion and all-inclusive versions (`5b7e342`), with a
  note to check the box against the published BOM. It also states what the
  package does not cover: the machine itself and the Hydra mounting.
- **Release page and invite match it.** "Start here" now precedes "Download",
  the kit is linked in the release notes, and the copy-paste invite is three
  short paragraphs instead of one that implied a settings-only package
  (`c2b4924`).
- **No prices.** The stale `~US$10` Nudge figure became "low-cost"
  (`cb3fa1a`); no tracked doc carries a price now.
- **Nothing unrelated in a public repo.** `PROGRESS.md` lost its iOS,
  REA-trial and Craft Anything sections plus the Apple developer fee note
  (`9db80e5`, `63ac88d`) and no longer names other repositories
  (`8e00812`). `AGENTS.md` gained the rules that keep it that way.
- **Agent handoff kept current.** `AGENTS.md` and `PROGRESS.md` record the
  release convention (`0e2357a`): the `v0.1.0-test` prerelease serves its
  zip from the tag of that name, which is moved on every change a tester
  reads, so the download matches the docs it links to.
- Smaller fixes: the tester page's download step no longer points at a green
  "Code" button a release page does not have, the README order table starts
  at step 0 (assemble), and the references page's closing warning line was put
  back after an earlier edit had replaced it (`1d39d85`).

Why: a package nobody can build, wire or report on is not testable, and the
first draft of the tester page sent a reader into the Klipper config before
the hardware existed.

---

## R29 — Invite links and a shorter changelog (2026-12-06)

- **The invite carries its own links.** The copy-paste block on
  `docs/testers.md` now ends with the release and issue URLs, and the line
  above it reads "Copy this as it is", so the page can be sent without the
  sender adding a link by hand (`57b885e`).
- **This file is split.** Entries R1-R22 moved to `CHANGELOG-archive.md`,
  unchanged; the summary table stays here and the full entries continue from
  R23. Why: one long file meant every new entry was a whole-file rewrite, and
  that is how transcription slips get in.
- `docs/files.md` lists the archive in the file tree, and `PROGRESS.md` notes
  the split.

Why: the invite was the last piece of the tester page that still needed
editing before sending, and the changelog had grown past the size where
appending one entry is a safe edit.

*Entries are appended at the bottom as new revisions land.*
