# Changelog

## 2026-12-25 — First live headless send verified; missed-day guard exercised

- The 2026-12-24 07:59 scheduled run completed the first production send in headless mode: composer prepared invisibly, submitted at 08:00:00, confirmed by cleared composer at 08:00:02, and recorded in `state.json`. The headless default is now production-proven; court reservation beyond the cleared composer remains independently unverified, as always.
- The host was off or asleep at the 2026-12-25 send time, so no morning run occurred. Task Scheduler's StartWhenAvailable catch-up fired the missed instance at 20:28:37 when the machine returned; the five-minute cutoff guard correctly refused (log: "Nothing sent", exit code 3 — the designed missed-window code), so that day's 17:00–18:30 booking was not sent and the window had passed for recovery.
- Verified afterwards: task Ready with next run 2026-12-26 07:59, PAUSED absent, `booking.private.json` byte-identical; `state.json` changed only by the designed 2026-12-24 send record. Documentation-only pass; no code changed, task and live state untouched.

## 2026-12-24 — Back to a single Desktop launcher

- At the user's request, the Desktop carries exactly **one** launcher again: **Enable Badminton Booking.cmd** (opens the CLI menu). The Start/Stop/Reauthenticate Desktop shortcuts installed earlier today were removed; `scripts/install_desktop_launcher.ps1` installs only that menu shortcut, and a test now pins single-launcher behavior.
- The guarded **Start**, **Stop**, and **Reauthenticate Facebook** CMD files remain in the project folder for direct use and for other users, and the same actions stay available as CLI menu options 5, 6, and 3.
- README, AGENTS.md, LESSONS.md and project memory updated; Desktop cleanup verified (one icon remains). Suite: 68 tests green; full-history privacy audit clean; live booking state untouched.

## 2026-12-24 — Repository made intentionally public; audit hardened to full history

- The owner made the GitHub repository **public** by choice. Before publishing: a full-history audit scanned all commits with fixed-string markers built from the local private settings (URL, recipient ID, Student IDs) plus credential patterns — no secrets found anywhere in history. Tracked-file list and `.gitignore` verified; private runtime files were never committed.
- `scripts/privacy_check.py` gained `--full` (CI-enabled): scans every historical commit in addition to staged blobs. History scanning drops `git log -p` metadata (author emails embed GitHub numeric IDs; `index` lines carry pure-decimal blob hashes) and exempts strictly sequential documentation placeholders such as `123456789` (removed from the repo in commit edffa35).
- README, AGENTS.md, project memory and this changelog updated from the private-repository posture to the public one: anyone can clone, no collaborator access needed, and the privacy audit is the protection — never commit `booking.private.json`, `auth.ok`, `state.json`, `PAUSED`, logs, or browser profiles.
- Suite: 68 tests green (new regression test: `--full` blocks a leak that was added and later removed from history). Live task stayed Ready/RUNNING; local private files untouched.

## 2026-12-24 — One-click desktop operation and invisible scheduled sends

- Desktop launchers now cover the full daily loop: the installer places one-click **Start**, **Stop**, and **Reauthenticate Facebook** shortcuts beside the menu launcher; the CLI start confirmation is a single `y` instead of typing `YES`.
- The menu header previews the next configured booking (day, court time, send time) and shows a first-time setup hint until the synthetic private example is replaced.
- Scheduled sends and non-sending session checks run Chrome **headlessly by default** (`--headed` restores a visible window; `--login` stays visible). Evidence: a live, non-sending headless `--check-auth` passed against the saved session in ~6 s; the `--headed` path was re-verified the same way. Research context: Chrome's new headless is the real Chrome binary (Playwright 1.49+ channels), and the 07:59 send is unattended either way.
- README updated for the launchers, headless behavior, one-click start/stop and recovery fallback; fixed the stale `enable_booking.ps1`-first troubleshooting step and documented the previously unnamed Start/Stop/Reauthenticate CMDs.
- Tests extended: Y/n start confirmation (accept/reject), visible-browser login, headless scheduled-send default, and a guard that the Desktop Enable launcher maps only to the menu. Suite: 67 tests green. The live task stayed Ready/RUNNING with PAUSED absent; `state.json`, private settings and `schedule.json` were untouched.

## 2026-11-22 — Recover Sunday booking and reduce transient composer failures

- Diagnosed the scheduled 07:59 task: Messenger preparation timed out before submission; the Windows task and saved Facebook session were otherwise active.
- Added an explicit `booking.py --send-now` recovery path that bypasses the normal send cutoff only when intentionally invoked, retaining same-day duplicate, PAUSED, date-skip and stale-settings checks.
- Removed the redundant contenteditable click and allowed one retry of page/composer preparation on transient timeouts before Enter; no automatic retry after a possible submission.
- Completed a single authorized live recovery for the 15:30–17:00 Sunday slot; the script confirmed a cleared composer and recorded today's send in ignored local history. Court reservation/delivery beyond the composer check is not independently verified.
- Expanded non-sending regression tests for late explicit send and recovery retries.


## 2026-11-04 — One-click CLI setup and simpler booking status

- Added root `Enable Badminton Booking.cmd` and safe PowerShell bootstrap that creates `.venv` and installs pinned requirements when necessary, then opens the CLI without automatically starting a booking.
- Reduced the main CLI to status, schedule, Facebook setup/login, Student IDs, start, and pause. Kept detailed weekly/date/time operations in a schedule submenu.
- Standardized the user-facing booking status to RUNNING or PAUSED, based on the Windows task and PAUSED marker.
- Added a local Facebook configuration/login flow; validated and atomically saved private settings, preserving existing state on repeated launches.
- Expanded synthetic CLI regression coverage, exercised root CMD and isolated fresh-install workflows without sending messages, and added CI PowerShell parsing for the new launcher.
- Initialized project CodeGraph and excluded `.codegraph/` from Git. Updated README, maintainer instructions, lessons, and project memory.


## 2026-11-03 — Follow-up activation safety and clean-clone verification

- Rechecked the published repository via a clean Windows clone, fresh virtual environment, pinned dependencies, and non-sending synthetic configuration workflow.
- Require a fresh non-sending Messenger authentication check before explicitly enabling the Windows task; a stale auth.ok marker alone is insufficient.
- Added Windows PowerShell integration tests that mock Task Scheduler to verify registration remains paused and failed authentication cannot enable a task; tested the successful explicit enable path with synthetic inputs.

## 2026-11-03 — Safe first-time onboarding for other authorized users

- Expanded the GitHub README with Windows prerequisites, venv installation, private local configuration, Messenger login and non-sending authentication checks, schedule/Student ID editing, paused task registration, and troubleshooting.
- Added idempotent, non-sending scripts/initialize_booking.ps1; it creates a local-only sample and PAUSED on new installations without modifying existing private configurations.
- Made example Student IDs syntactically valid yet intentionally synthetic, and introduced --validate-config and operational placeholder rejection.
- Changed task registration to create PAUSED before registration and verify Disabled state; explicit enabling also validates local settings and requires an authentication marker.
- Added isolated first-run regression checks and Windows CI PowerShell syntax coverage. The existing local task and custom schedule were not altered.

## 2026-11-01 — Visible Student ID editing correction

- Updated Student ID menu to display full current IDs with their list positions, rather than asterisks.
- Replaced hidden password-style input with visible double-entry, preserving validation, local-only storage, and all automation safety controls.
- Updated regression tests and CLI instructions. No Student ID values are committed.

## 2026-11-01 — Local Student ID management

- Added CLI option 8 to replace, add, and remove Student IDs using hidden double-entry and masked listings.
- Added validated, atomic writes to local Git-ignored private settings, preserving the Messenger conversation URL, other IDs, schedule, and pause status.
- Sender rechecks private settings just before message submission to avoid stale student lists.
- Added isolated private-file and CLI tests for valid edits, duplicate/invalid IDs, cancellation, minimum one ID, privacy masking, and stale-data send guard.
- Preserved pre-existing user edits to schedule.json without staging them.

## 2026-10-15 — Verification and safety maintenance

- Reproduced and fixed corrupted booking-history fail-open, preventing duplicate sends when state.json cannot be parsed.
- Reproduced and fixed privacy checker staged-versus-worktree mismatch; added numeric identifier detection for CI without private settings.
- Added synthetic no-network sender boundary tests (pause, duplicate, stale settings, skip day, expired time and nominal submission).
- Expanded CI to install pinned runtime dependencies and test on Linux and Windows, including Windows PowerShell script parsing.
- Verified a real enabled-state CLI toggle and live Task Scheduler send-time update, then restored the default schedule and indefinite pause.
- Verified saved Messenger login with the read-only --check-auth path; composer was available, with no booking sent.
- Updated official GitHub Actions to immutable current Node 24 release commits and pinned Ubuntu 24.04 to avoid scheduled ubuntu-latest migration; adjusted numeric-ID privacy detection to exclude hex SHA substrings.

## 2026-10-15 — Configurable CLI and private repository preparation

- Added a text-only booking menu for weekly slots, calendar-date overrides/skips, send time, and enable/disable actions.
- Moved recipient/student IDs into local Git-ignored configuration; source configuration contains only booking schedule.
- Updated sender for configurable timing/slots and added a final stale-config guard.
- Added scheduler trigger synchronization, Desktop launcher installer, tests, CI and privacy checks.
- Updated project instructions and created lessons and durable project memory.
- Verified CLI send-time scheduling adjustment/restoration in a disabled Windows task without sending any Messenger message.

## 2026-09-29 — Indefinite manual pause

- Added start/stop scripts and PAUSED marker; confirmed the Windows task disabled and no message on paused run.
