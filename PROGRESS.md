# Progress — YUDX Klipper conversion

Agent rule: keep `PROGRESS.md` under 80 lines.

State when these agent files were added: `main` at commit `f9c497d`.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing.
- Python 3 helpers; MCU data dictionaries for simulated boards; Docker for UI testing.
- Hardware examples: Hydra STM32F446, optional Fly Lite RP2040, mainboard STM32F103; CAN/USB/direct wiring.
- Licence: GPL-3.0. KAMP is linked, not copied.

## What works now

- Repo layout: top-level `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`, `wiring/`, `mcu/`, `optional/`, `toolchanger/`.
- Main `README.md` has a full order-of-operations table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER` script, Spoolman macros, per-tool pressure advance.
- Virtual helpers exist: `prepare.py`, `yudx.test`, `check_conflicts.py`, `convert_config.py`, Docker UI guide.
- Verified locally: `prepare.py`, converter and conflict checker exit 0 on the SV08 example; converted copy reports zero clashes.
- `AGENTS.md` now includes multi-agent rules: pull first, one topic per commit, never force-push, and use `PROGRESS.md` as the shared handoff.
- All five owned repositories now have `AGENTS.md` and `PROGRESS.md`; `corexy-klipper-config-gen` was verified and its `PROGRESS.md` now under 80 lines.
- Documentation audit: statements implying Fly Lite USB mode were removed from `README.md`, `mcu/README.md`, `mcu/usb.cfg.example`, `mcu/mixed.cfg.example` and `wiring/README.md`; short "not with the Fly Lite" restrictions kept where needed. No config behaviour changed. Recorded in `CHANGELOG.md` as R20.
- Macro templates corrected for Klipper's Jinja delimiters: Klipper uses `{ ... }` (confirmed in v0.13.0 and master `gcode_macro.py`), but the package used `{{ ... }}` in 249 expressions across 8 config files. All converted; a local compile check of 94 macro bodies passes.
- README component table: the toolhead connection cell lists only the CAN-via-UTOC/U2C connection and the 24 V source.
- Formatting sweep: one H1 per Markdown file, no skipped heading levels, standalone label pseudo-headings converted to real headings, and peer table labels given consistent bold emphasis across `README.md`, `mcu/`, `wiring/` and all `Virtual Testing/` guides. Script check: 0 heading-level skips across 17 Markdown files. Recorded in `CHANGELOG.md` as R21.
- Link audit: 70 relative links across 17 Markdown files checked; 0 broken after fixing four stale paths in `Virtual Testing/` left by the R19 folder move. 0 broken heading anchors. Re-run after the docs split: 25 Markdown files, 77 links, 0 broken links or anchors.
- README split: landing page reduced from ~1,170 to 358 lines; seven reference pages added under `docs/` (interfaces, files, macros, printing, hardware, verify, references). All links rebased and audited. Recorded in `CHANGELOG.md` as R22.
- `Virtual Testing/KNOWN_LIMITS_ISSUES.md`: four draft issues for hardware validation, opt-in features, HelixScreen mapping and converter scope — drafts only, not published.
- `.github/workflows/virtual-test.yml` (new): runs Test 1 on Ubuntu on push, PR and manual dispatch — clones Klipper, builds three dictionaries from direct `.config` files, runs `prepare.py` and `test_klippy.py`. Verified through CI runs: #1 failed at `make` (exit 2), #2 annotations showed `arm-none-eabi-gcc: No such file or directory`, fixed by adding `gcc-arm-none-eabi` to the workflow and both install commands in `Virtual Testing/README.md`. Run #4 (`8ec0855`) passed dictionary builds and `prepare.py`; the smoke test failed with exit 255. Run #5 annotations showed a Jinja2 compile failure while loading a gcode macro; the cause was `{{ ... }}` template delimiters (Klipper uses single braces), fixed in `d0beaa9`. Run at `d0beaa9` then failed with `Unknown command:"SET_KINEMATIC_POSITION"`; Klipper gates it behind `[force_move] enable_force_move: True`, added to `Virtual Testing/printer.cfg` in `2766eb1`. The next run failed with `Move out of range: 10.000 -50.000 0.000` — the `dock_clearance` of 50 mm with a Y-direction dock needs negative Y — so `position_min: -100` was added to both X and Y in `Virtual Testing/printer.cfg` (`a5b3b68`). The following run reached MCU configuration but failed with no explicit error visible: the annotation grep was consuming its match limit on harmless `/proc/device-tree` messages, so it now filters those and reports the last 25 real error lines (`c0f503e`).

- End-of-session status: CI run `c0f503e` still fails with exit 255 in `test_klippy.py`; the filtered annotations show only `Test case ... FAILED` and the startup tail, so the remaining Klippy error is still unidentified. Dictionary builds, `prepare.py`, Jinja compilation and virtual config/MCU setup all pass; the failure is in the smoke-test commands.

## REA trial (2026-12-04)

- `reverse-engineer-anything` skill loaded; REA MCP server registered for OpenCode with a config backup. `binary_session` confirms 263 tools live in this session — no client restart was needed.
- No native engines (Ghidra, IDA, JADX, Kuna) installed. Browser/JS and artifact inspection tools are available; Chrome is installed on this host for launch-mode browser scenarios.
- Verified on Windows: launched Chrome with loopback CDP, REA `list_browser_targets` and `inspect_web_page` worked passively on the supplied public page (2,213 DOM nodes, 14 Next.js chunks, storage key names, no network/console events before attach). Evidence `ev_9ba3b18c5b...`.
- `analyze_web_bundle` also ran on this host (`ev_4bc21ac854...`); it reported bounded unknowns: 30 s per-script deadline on one script and the 512-state alias budget on two others. Static findings are observations/inferences, not observed execution.
- Temporary debug browser was closed afterwards. No clicks, navigation by REA, or form input were performed.
- Target identified: the page is a commercial cloud service for iOS simulators, Android emulators and Xcode builds aimed at AI agents, driven by API/SDK/CLI/MCP with browser screen streaming and per-minute billing. User wants an equivalent site published on GitHub Pages in a new repository.
- Blockers for that request: GitHub Pages is static-only (no backend, simulator fleet, streaming server, auth or billing); `gh` CLI is absent so a remote repo cannot be created here, though git credentials work for the existing CNCTrix repo. Do not copy the target's branding, text or code — build an original equivalent. Scope and empty repo URL await user decision.
- User later asked to store the new project under `G:\projects`. AGENTS.md rule 1 forbids referencing or writing that path; do not touch it until the user explicitly overrides that rule in chat. Alternative local folder and project name are still needed.
- Clarified iOS misconception: the inspected service runs simulators and builds apps on cloud Macs; it does not turn a phone plugged into a Windows PC into a build machine. iOS compile/sign needs macOS/Xcode or a cloud Mac build service. Source code can be authored locally; real-device deployment needs an Apple developer account.
- User's real goal is building an iOS app without needing a modern Mac; they own a 2009 Mac. A 2009 Intel Mac can only run old macOS/Xcode (model-dependent) and cannot build/sign for current iOS versions. Viable paths: write source on Windows and build via cloud Mac/CI (GitHub Actions macOS runner, Codemagic, EAS), or use cross-platform frameworks that still need a cloud macOS build. Need the Mac model and whether the goal is learning or App Store release before planning.
- User confirmed PWA route and said they already have a project on GitHub called CNC-Pendant; no new local folder is needed. `CNCTrix/CNC-Pendant` (and lowercase variant) return 404 on the public GitHub API, and a name search found no such repo under that account. Need the exact repo URL/owner to read it — it may be private or under a different account.
- Still unresolved: what the user wants changed/added in CNC-Pendant, and whether GitHub Pages is already enabled for it.

## Craft Anything install (2026-12-04)

- Official repo `storytold/craft-anything` (Apache-2.0, Rust, v0.6.1). Host is Windows x64.
- CLI at `%LOCALAPPDATA%\CraftAnything\0.6.1\craft-anything-cli.exe`; zip SHA-256 matched `SHA256SUMS.txt`; `doctor` healthy. Skill at `%USERPROFILE%\.agents\skills\craft-anything\`.
- MCP entry added by hand to `opencode.jsonc` (`mcp --all-tools`); backup `opencode.jsonc.craft-anything.backup`. Only 108 of 323 tools list because Clean room gates everything that reads inside a target; `list_toolsets`/`enable_toolset` do not exist in v0.6.1, Deep mode needs `settings_set deep_mode true` or `--deep`.
- Decision: REA is the tool of record. `craft-anything` MCP entry is disabled (`"enabled": false`); `opencode mcp list` shows `craft-anything disabled`, `rea connected`. Skill folder left in place for the day it is re-enabled.
- Missing optional engines: Ghidra, adb, JADX, apktool, Frida, GDB, LLDB, mitmdump, binwalk, unblob, ilspycmd, tshark, objdump, rizin, rtl_433, Vineflower. Chrome and Java found.

## iOS without a new Mac or developer fee (2026-12-04)

- 2009 iMac is a hard ceiling: iMac 9,1 (early/mid 2009) stops at El Capitan 10.11.6; iMac 10,1/11,1 (late 2009) at High Sierra 10.13.6. Best Xcode there is 10.1 (Swift 4.2.1, iOS 12.1 SDK): no SwiftUI, cannot deploy to or provision a modern iPhone. Community Catalina patches reach Xcode 12.4 but the GPU is non-Metal and Xcode is unlikely to be usable on 4 GB.
- Recommended path, no fee and no Mac: author Swift/SwiftUI on Windows, build an unsigned `.ipa` on GitHub's macOS runner, then Sideloadly on Windows signs it with a free Apple ID over USB. Free unlimited macOS minutes only on public repos (private = 10x minutes, ~200 macOS min/month on Free plan).
- Free-account limits (Apple, checked 2026-12-04): 7-day profile expiry, 3 apps per device, 3 devices, 10 App IDs per 7 days. No push, iCloud, IAP, Sign in with Apple, associated domains, TestFlight or App Store.
- Needs Developer Mode on iOS 16+ and trusting the certificate. AltStore/SideStore auto-refresh avoids manual weekly re-signing. Paid $99/yr is only required to distribute or stay installed longer than a year.

## 2026-12-05 review fixes (branch fix/toolchange-wipe-standby-preheat, PR #1)

- Four changes applied: per-tool wipe direction (`_VARS_Tn.wipe_dir`, 18 mm /
  3 passes, raise-Z-first), `wipe_set` guard, per-tool `standby_temp` with
  `SET_STANDBY_TEMP`, and `--lead` preheat insertion in
  `optional/orca_tools_order.py`.
- Verified locally: Jinja compile of every macro body, Klippy smoke test
  (`Virtual Testing`, three bundled dictionaries) and the post-processor on
  a synthetic export. Not verified: hardware — no heat, motion, CAN, fuse or
  wiper-clearance check.

## Known limits / bugs

- CI Test 1 is still red (exit 255). Do not claim a verified config pass until a run is green.
- This workspace has Python 3.15 but no WSL, Docker, gcc/make, `gh` CLI or GitHub token. `wsl --install -d Ubuntu-24.04` failed because the Windows Subsystem for Linux feature is not installed, so local Test 1/3 runs and issue publishing are unavailable — CI or a Linux host is needed.
- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests.
- KAMP adaptive mesh and inline filament motion sensors are opt-in and untested on hardware.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts; it cannot choose pins, docks, offsets, interface or firmware.
- Third-party macro packs such as Demon must be disabled, not merged.
- Historical CHANGELOG entries still mention old folder names; R19 documents the rename.

## Exact next step

Read the full Test 1 log from a signed-in GitHub Actions session (or add an artifact upload step to the workflow) to find the remaining Klippy error after MCU configuration; fix it from verified output, confirm a green CI run, then add the result to `CHANGELOG.md` as R23. If a Linux/WSL2 host becomes available, also run Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Decide whether to enable GitHub Pages for `docs/`; publish the four issue drafts once `gh` or a token is available. Report failures through GitHub Issues using `Virtual Testing/GETTING_HELP.md`; change this repo only from verified logs.
