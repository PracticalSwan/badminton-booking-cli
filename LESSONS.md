# Lessons Learned

Read at the start of every maintenance task. Add only evidence-backed findings.

## 2026-12-25

- Headless-by-default is production-proven: the 2026-12-24 07:59 scheduled send prepared and submitted invisibly (confirmed by cleared composer at 08:00:02) with no behavior difference from earlier headed runs.
- A missed day fails silently by design: with the host off at send time no run happens, and the StartWhenAvailable catch-up fires only when the machine returns — the five-minute cutoff then refuses (exit 3) and that day's booking is lost. Observed live 2026-12-25 (catch-up ran 20:28:37). README already requires an awake host near send time and documents `--send-now`; a wake-time notification would be the candidate improvement if missed days recur.
- Scheduled-task "Last Task Result: 3" after a catch-up run is the designed missed-window exit code (`booking.py`), not a crash.

## 2026-12-24

- UX correction: the user wants exactly **one** Desktop icon — the Enable menu launcher. The four-shortcut installer from earlier the same day was reverted on request; Desktop extras were removed and the installer test now pins single-launcher behavior. Install nothing on the Desktop beyond what was explicitly requested.
- Playwright 1.62 with `channel="chrome"` uses Chrome's new headless (the real Chrome binary; old headless was removed in Chrome 132). The persistent `chrome_profile` session worked identically headless: a live non-sending `--check-auth` passed in ~6 s, headed and headless both. Field research reported Facebook flagging headless sessions on older stacks (pre-2024 Selenium/pyppeteer), but the 07:59 scheduled send is fully unattended, so a visible window would not make a checkpoint recoverable anyway; invisible-by-default with `--headed` fallback was chosen. Re-verify if Facebook changes login/UI behavior.
- A unit test that calls the real `authenticate()` against a MagicMock page can unexpectedly reach the success path and write files: it rewrote the live `auth.ok` timestamp during this pass. Any test exercising login flows must patch `AUTH_MARKER` and `find_composer`. `auth.ok` is existence-checked only, so functional impact was nil — but tests must never touch live runtime files.
- Menu helpers must tolerate synthetic config stubs: the new next-booking header initially crashed `test_exit_without_modification` (KeyError on a minimal `{"version": 1}` dict). Preview helpers degrade to an empty hint instead of raising; validated configs always reach the rich preview.
- Repository visibility can drift silently: during this pass the GitHub remote answered 200 to an **unauthenticated** API probe (public) despite all docs assuming private. Restored private via `gh repo edit --visibility private`; the change propagated after ~30 s (probe 200 → 404). The push was held until private was re-verified. Push verification should include an unauthenticated probe, not only the authenticated view. **Correction (same day):** the owner confirmed the public state was deliberate — public is now the intended posture, and the repo was returned to public with the owner's explicit instruction. Protection comes from the privacy audit (`privacy_check.py --full`, now in CI), not visibility. Full-history fixed-string scans of the local identity markers plus credential patterns found no secrets in any of the 12 commits before publishing.
- `git log -p` metadata trips identity heuristics: author emails embed GitHub's numeric user IDs, and `index` lines carry pure-decimal blob-hash abbreviations. History scanning must use `--pretty=format:` and drop `index` lines. The remaining benign finding, `123456789`, is a sequential documentation placeholder removed in commit edffa35; strictly sequential digits are now exempted as placeholders (real IDs are never sequential).

## 2026-11-22

- The enabled task launched at 07:59 on Sunday and exited with result 4 after a Messenger `TimeoutError` at 07:59:41, before logging composer readiness. A fresh non-sending check at 09:00 verified an accessible composer; intermittent page/composer preparation is a plausible cause, while its precise step was not logged.
- An explicitly authorized `--send-now` at 09:01 submitted the configured Sunday 15:30–17:00 request once, cleared the composer and updated ignored `state.json`. A cleared composer is not an independent court confirmation.
- Playwright `fill()` focuses editable elements without a separate `click()`; remove that unnecessary interaction. A single bounded retry of preparation before Enter can recover transient errors without risking automatic duplicate submissions after Enter. Keep scheduled time-cutoff, pause and duplicate guards.

## 2026-11-04

- A working CMD launcher was verified from an isolated first-run directory: Python venv, pinned dependencies, ignored private example, and PAUSED were created; no auth marker, sent history, or message was generated. Reopening preserved schedule, private file, and PAUSED. The live existing launcher was also verified to exit without changing protected files.
- Windows PowerShell 5.1 treats some redirected Python-launcher stderr as terminating errors under `$ErrorActionPreference='Stop'`; the one-click setup checks installed `py` versions through a quiet `cmd.exe /d /c` probe, allowing safe 3.10 fallback when 3.12/3.11 are absent.
- Repeated status lookups through live Task Scheduler slowed unit tests. Mock `task_state` in CLI tests; test actual task status separately without mutating it.
- Main-menu grouping reduces first-run friction while preserving weekly, date-specific, and send-time editing in a schedule submenu. All visible booking status labels are RUNNING or PAUSED; private IDs stay fully visible only in the interactive local CLI.
- CodeGraph 1.6.2 was already installed; initialized a local project graph (11 source files, 215 nodes, 529 edges at initial index) and added `.codegraph/` to `.gitignore`. Graph indexes are local developer state and must never be staged.

## 2026-11-03

- Live state can change between handoffs. Never assume the Windows task or PAUSED marker still matches an old report, and never alter an existing task to test first-run setup; use an isolated directory and read-only inspection.
- Registering a new task without first creating PAUSED could enable sending by default. The installer must write PAUSED before registration and verify that the task remains Disabled; explicit start is the only activation path.
- A structurally valid numeric-only synthetic private example simplifies setup, but it must be rejected as operational configuration until both the URL and IDs are replaced. A separate --validate-config command is non-sending and safe for onboarding.
- Playwright's channel="chrome" uses installed Google Chrome; a separate Playwright Chromium browser download is unnecessary. Unit tests do not establish a live Facebook delivery or reservation.
- Initializer must leave any existing booking.private.json and pause state untouched; it is tested with a temporary directory and no Task Scheduler changes.
- `auth.ok` only proves a previous Messenger login; it does not establish that the current Facebook session is usable. A fresh, non-sending `--check-auth` before enabling prevents a stale marker from activating an unusable task. Isolated Windows PowerShell tests mock task cmdlets to verify both the rejected-auth and successful-enable paths, and that newly registered tasks are disabled with PAUSED present.
- An actual clean private GitHub clone created a new Windows Python 3.10 venv, installed pinned dependencies, initialized PAUSED, rejected synthetic placeholders and validated safely replaced synthetic values. Live `--check-auth` independently found a Messenger composer without sending a message; actual message delivery remains untested.

## 2026-11-01

- Follow-up usability correction: the user must see the full existing Student IDs to select the right ID for editing. Showing them in the local interactive CLI is intentional; this does **not** authorize copying them into source, GitHub, logs, or remote diagnostic output. The previous masking recommendation is superseded for the local CLI.
- Ordinary `input()` makes typed IDs visible during replacement, unlike `getpass()`; retain confirmation and all existing validation and local-only persistence.

- Historical note (superseded 2026-11-01): Student IDs belong only in ignored local private JSON, not in source, versioned schedules, logs, or the Git remote. Current CLI deliberately uses full-ID display and visible double-entry.
- Tests against isolated temporary private files verified replace/add/remove, duplicate and nonnumeric rejection, confirmation mismatch, cancellation, and preservation of the recipient URL without changing Task Scheduler.
- A prepared Messenger request must compare the private configuration again before Enter; mocked sender regression confirmed that an ID change prevents stale submission.
- The user's schedule.json has pre-existing local changes, so feature commits must stage explicit paths and leave those unrelated choices untouched.
- Historical note (superseded 2026-11-01): an older read-only Desktop check used masking; the current CLI instead displays full IDs locally without changing scheduler state.

## 2026-10-15

- The Desktop launcher previously ran task installation directly, bypassing pause/resume semantics. The new launcher must open the menu rather than implicitly enabling the task.
- The send time was previously duplicated in Python (08:00) and Task Scheduler (07:59). Editing the send time requires synchronizing the trigger and preserving its Disabled state.
- Private repository visibility alone is insufficient: Facebook profile data, recipient/student identifiers and logs must remain untracked.
- The safety test for a paused sender must exit without launching a browser or sending a message.
- Real Task Scheduler integration confirmed the send-time edit moved the trigger from 07:59 to 08:04 (send 08:05), then restored 07:59 (send 08:00); PAUSED and Disabled remained unchanged.
- Default-time assertions in self-tests would break after users customize their slots; test current config validity and keep fixed sample expectations in a dedicated test fixture.
- Reproduced: invalid JSON in local state.json was interpreted as an empty state, allowing another booking attempt. Fail closed when existing history is unreadable/invalid.
- Reproduced: the initial Git privacy script inspected working files instead of staged blobs, allowing a staged identifier leak to pass when the worktree was cleaned. Scan the Git index and test index/worktree divergence.
- GitHub CI needs pinned Playwright installed because synthetic sender tests import booking.py; Windows should also parse PowerShell scripts in CI.
- Real Windows enabled-state roundtrip: setting send to 08:07 produced Task Scheduler 08:06 without disabling it; 08:00/07:59 and Disabled + PAUSED were restored. For PowerShell empty objects, inspect property counts using @($obj.PSObject.Properties).Count rather than relying on ambiguous property enumeration.
- Read-only Messenger --check-auth verified the composer was available; this is **not** evidence that actual Enter submission or court reservation succeeded.
- Security regexes need regression tests for false positives: embedded numeric substrings of immutable hexadecimal GitHub Action commit SHAs are not student identifiers. CI actions can use SHA pinning to avoid mutable release tags.
