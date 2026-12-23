"""Fail CI/push if private runtime files or identity values were staged or committed."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BLOCKED = (
    "booking.private.json", "auth.ok", "state.json", "PAUSED",
    "booking.log", "task_console.log", "browser_profile/", "chrome_profile/",
    ".venv/", ".ai-bridge/", "__pycache__/",
)
SUSPECT = (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
           re.compile(r"(?i)(?:gho_|ghp_|github_pat_|sk-proj-)[A-Za-z0-9_-]{8,}"))
IDENTIFIER = re.compile(r"(?<![0-9a-fA-F])[0-9]{7,16}(?![0-9a-fA-F])")


def load_sensitive() -> list:
    """Identity markers from the local private settings, if present (empty on CI)."""
    private = ROOT / "booking.private.json"
    if not private.exists():
        return []
    data = json.loads(private.read_text(encoding="utf-8-sig"))
    sensitive = list(data.get("student_ids", []))
    sensitive.append(data.get("chat_url", ""))
    # Extract messenger recipient ID as well, not only full URL.
    sensitive.append(data.get("chat_url", "").rstrip("/").split("/")[-1])
    return [m for m in sensitive if m]


def scan_text(content: str, context: str, sensitive: list, errors: list) -> None:
    for marker in sensitive:
        if marker in content:
            errors.append(f"Private identity value found in: {context}")
            break
    if any(pattern.search(content) for pattern in SUSPECT):
        errors.append(f"Possible credential in: {context}")
    if any(set(m.group()) != {"0"} and not _is_sequential(m.group())
           for m in IDENTIFIER.finditer(content)):
        errors.append(f"Possible student or conversation numeric identifier in: {context}")


def _is_sequential(digits: str) -> bool:
    """True for obvious documentation placeholders such as 123456789."""
    return all(ord(b) - ord(a) == 1 for a, b in zip(digits, digits[1:]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true",
                        help="Also scan every historical commit, not only staged content")
    args = parser.parse_args()

    result = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True)
    paths = [x.decode("utf-8") for x in result.stdout.split(b"\0") if x]
    errors = []
    if not paths:
        errors.append("Privacy gate needs Git-tracked files; nothing to audit.")
    sensitive = load_sensitive()
    for path in paths:
        normalized = path.replace("\\", "/")
        if normalized in BLOCKED or any(normalized.startswith(prefix) for prefix in BLOCKED if prefix.endswith("/")):
            errors.append(f"Forbidden tracked path: {normalized}")
            continue
        # Audit the exact staged Git blob, not the potentially different worktree file.
        try:
            blob = subprocess.run(["git", "show", ":" + normalized], cwd=ROOT,
                                  check=True, capture_output=True).stdout
            content = blob.decode("utf-8")
        except (UnicodeError, OSError, subprocess.CalledProcessError):
            errors.append(f"Unreadable/binary staged file: {normalized}")
            continue
        scan_text(content, normalized, sensitive, errors)
    if args.full:
        # --pretty=format: drops commit metadata (author emails embed GitHub numeric
        # IDs); dropping "index" lines removes pure-decimal blob hash abbreviations.
        patch = subprocess.run(["git", "log", "-p", "--all", "--pretty=format:"], cwd=ROOT,
                               check=True, capture_output=True).stdout
        content = "\n".join(line for line in patch.decode("utf-8", errors="ignore").splitlines()
                            if not line.startswith("index "))
        scan_text(content, "historical commits", sensitive, errors)
        added = subprocess.run(["git", "log", "--all", "--name-only", "--pretty=format:"], cwd=ROOT,
                               check=True, capture_output=True).stdout
        added_paths = {line.strip().replace("\\", "/")
                       for line in added.decode("utf-8", errors="ignore").splitlines() if line.strip()}
        for path in sorted(added_paths):
            if path in BLOCKED or any(path.startswith(p) for p in BLOCKED if p.endswith("/")):
                errors.append(f"Forbidden path in history: {path}")
    if errors:
        print("PRIVACY CHECK FAILED:\n" + "\n".join(errors), file=sys.stderr)
        return 1
    scope = " and full history" if args.full else ""
    print(f"Privacy gate PASS: inspected {len(paths)} tracked files{scope}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
