# Agent Instructions — Badminton Booking CLI

## Mandatory start of every task

1. Identify the workspace, Git root and status. Read AGENTS.md, LESSONS.md, CHANGELOG.md and MEMORY.md **every time**.
2. Inspect the relevant scripts, tests, Desktop launcher, Windows scheduled task and PAUSED state. Never expose private configuration values.
3. Preserve unrelated work and the local booking state. Define verification and privacy boundaries before changes.
4. At the end, update CHANGELOG.md and document verified lessons in LESSONS.md; update MEMORY.md and these instructions for durable changes. Do not fabricate lessons.

## Architecture and contracts

- Windows PowerShell 5.1 and the task named Badminton Court Booking.
- Root and Desktop `Enable Badminton Booking.cmd` must open the CLI menu, **never** directly enable sending. The root CMD calls `Manage Badminton Booking.cmd`, which uses `scripts/launch_booking.ps1` to create `.venv`/install pinned dependencies only if needed, initialize safe local settings, and open the manager. Existing private settings and pause state must remain unchanged on repeated launches. The Desktop gets exactly **one** launcher (the Enable menu shortcut); `scripts/install_desktop_launcher.ps1` installs nothing else, and Start/Stop/Reauthenticate stay as project-folder CMDs and menu options. Never install extra Desktop shortcuts without an explicit user request.
- Main menu: 1 status (header previews the next configured booking), 2 schedule submenu, 3 Facebook setup/login, 4 Student IDs, 5 explicit start (single `y`/`n` confirmation), 6 indefinite pause, 0 exit. A first-time hint shows until the synthetic private example is replaced. The only displayed booking status values are `RUNNING` (task Ready/Running and no PAUSED) and `PAUSED` (otherwise). Local Student IDs remain fully visible in the interactive CLI.
- booking_manager.py is the CLI, including a Student ID sub-menu. booking_config.py validates schedule.json and validates/atomically saves the ignored local booking.private.json. Keep the actual chat URL unchanged when editing IDs.
- schedule.json version 1: send_time as HH:MM, weekly with all seven lowercase weekdays as slot/start/end or null, overrides with YYYY-MM-DD keys pointing to slot or null.
- Date overrides win; 00:00 send time and overnight court intervals are not supported.
- Scheduler starts one minute before send; five-minute send cutoff, Asia/Bangkok timezone, duplicate-date prevention.
- Scheduled sends and non-sending auth checks run Chrome **headless by default**; `--headed` restores a visible browser for checks or recovery sends, and `--login` is always visible for manual sign-in. Keep the persistent `chrome_profile/` shared by both modes; never run two instances of the same profile concurrently.
- Sender checks PAUSED at startup and immediately before Enter; abort if schedule **or private Student IDs** change while preparing. Invalid or unreadable booking history **must block sending** to avoid an accidental duplicate. `--send-now` is an explicitly authorized recovery path for *today's configured slot only*: it bypasses the scheduled cutoff but not pause/skip, stale-settings or same-day duplicate guards. Never automatically repeat a send after Enter; allow at most one retry of composer preparation before Enter.
- Editing settings must not unpause. stop_booking.ps1 creates PAUSED and disables; start_booking.ps1 explicitly enables and removes PAUSED. sync_schedule.ps1 updates the trigger while preserving disabled state.
- New installs use scripts/initialize_booking.ps1 to create ignored, synthetic private settings and PAUSED without affecting the scheduler. Once booking.private.json exists, initialization must not change it or the current pause state. enable_booking.ps1 always registers paused; start_booking.ps1 requires auth.ok, successful --validate-config, and a fresh non-sending --check-auth before enabling. booking.py rejects the untouched synthetic example when authenticating or preparing a send.

- CodeGraph is an optional local developer index; `codegraph status` and `codegraph sync` are allowed after source edits. Keep `.codegraph/` ignored, never commit/generated indexes or copy local private runtime state into the graph or tests.

## Protected and forbidden data

Never commit, upload, or expose browser profiles, cookies, sessions, booking.private.json, auth.ok, PAUSED, state.json, logs, credentials, real student IDs or real recipient URL. **Exception for local usability:** the interactive CLI displays complete student IDs and accepts visible double-entry as expressly requested. Do not echo IDs through remote diagnostic tool output, log them, or put them in Git. The GitHub repository is **intentionally PUBLIC** (owner decision, 2026-12-24): treat every push as a publication and sanitize source at all times; the privacy audit, not repository visibility, is the protection. Inspect .gitignore, use explicit Git staging, and run `scripts/privacy_check.py --full` (staged blobs plus all history) before every push. No Codex CLI; use the user-selected CodexPro connector.

## Verification and publication

- Parse and test Python and PowerShell; test valid/invalid times, date overrides, skipped dates, CLI edits, visible Student ID replace/add/remove/cancel, private-file atomicity/validation, and explicit enable guard. Test private files in isolated temporary directories only.
- Verify both CMD entry points and the PowerShell launcher (including isolated first-run Python bootstrap), and preserve live task/private state. Do not send actual Facebook messages in automated tests. Live UI/send behavior is not proven by local tests. The live task may be Ready with no PAUSED: check fresh state and never change it just for an onboarding test. Test initialization, mocked registration, and activation failure paths in isolated temporary directories.
- Inspect intended changes and staging, privacy audit, then commit/push when authorized (this maintenance pass includes authorization). The privacy audit must inspect **staged Git blobs**, not just working-tree files, reject real-looking numeric identifiers even when no private config exists (such as on CI), and use `--full` to cover all historical commits.
- Verify the remote is the owner-intended PUBLIC visibility (unauthenticated API probe returns 200) and the remote HEAD matches. No force-push or history rewriting.
- Report concrete verification limits and unfinished work. Do not claim remote success unless verified.
