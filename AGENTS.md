# Agent rules — YUDX-Klipper

These rules are mandatory for every OpenCode session in this repository.

## 1. Work only in the GitHub repository

- Work exclusively against the GitHub repository that is the current workspace.
- Never reference, search for, read, or write any local `G:\projects` folder or
  other machine-specific path.
- The only source of truth is the tracked repository and `origin`. Use `git`
  and `gh` for status, history, issues and pushes. If `gh` or a token is
  unavailable, use `git` and the public GitHub API for reads; keep unpublished
  issue drafts in `Virtual Testing/KNOWN_LIMITS_ISSUES.md`.
- Do not assume untracked local folders exist. Rebuild work from tracked files.

## 2. Start every session with PROGRESS.md

- Before answering, planning, or editing any file, read `PROGRESS.md` in the
  repository root.
- Treat it as the current state record. If it conflicts with chat memory or an
  old summary, trust `PROGRESS.md`.

## 3. End every turn by updating and publishing

- Update `PROGRESS.md` in place with any new verified facts, decisions, bugs,
  or next steps. Keep it under 80 lines.
- Stage all changed tracked files, commit with a clear descriptive message,
  and push to `origin` on the current branch.
- If nothing changed, verify the tree is clean and do not create an empty
  commit.
- Never commit secrets, personal UUIDs, Wi-Fi credentials, or downloaded user
  configs from `Printer Config Converter/my_printer/`.
- If a push fails, report the exact error and retry once only if it is safe.

## 4. Working alongside other agents

- Pull from `origin` before starting any task so you work on the latest shared state.
- Keep one topic per commit. Do not mix unrelated changes into a single commit.
- Never force-push. If a push is rejected, stop and report it; do not rewrite shared history.
- Treat `PROGRESS.md` as the shared handoff between agents. Record what you verified, what changed, and the exact next step there before finishing.

## 5. Code and verification rules

- Do not change source or config files unless the user asks.
- Klipper gcode macro templates use single-brace `{ ... }` expressions, not
  `{{ ... }}`. Check that macro bodies compile with
  `jinja2.Environment('{%', '%}', '{', '}')` before changing config files.
- Treat `.github/workflows/virtual-test.yml` as the verification gate for
  config changes. Read failures from its check-run annotations — full logs
  are sign-in gated — and do not call a config verified until a run is green.
- Do not claim physical validation from simulation. Say what was and was not
  tested.
- Use GitHub Issues for help requests and point users to
  `Virtual Testing/GETTING_HELP.md`.
