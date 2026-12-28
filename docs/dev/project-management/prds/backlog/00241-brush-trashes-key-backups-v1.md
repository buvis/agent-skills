---
design: skip
default_model: sonnet
model_tier_rationale: exact pattern and lists given and checked against 12 names, additive tests
---
# brush puts backup copies of private keys in the trash

Source: docs/dev/project-management/reviews/agoge-2026-12-27-triage.md, finding 9.

## Problem

brush never touches `server.key`. It does not see that `server.key.bak`, `server.key~`, `server.pem.orig` and `.server.key.swp` hold the same secret, and calls them junk. An unattended run moves them to the trash, and the trash is emptied after 30 days. The only backup of a key can be lost without a question. The trash script also accepts "cert.p12" and `app.keystore`, which the facts script does call secret.

## Solution

Match a name against the secret patterns also without its backup endings, and use the same patterns in both scripts.

## Requirements

### Must have
- `collect_facts.py` classifies these names as `secret`: `server.key.bak`, `server.key~`, `server.pem.orig`, `.server.key.swp`, `.id_rsa.swp`, `cert.p12.bak~`.
- `trash_untracked.py` refuses the same names and "cert.p12" and `app.keystore` as `protected name`, in upper case too.
- `notes.bak`, `key.log`, `monkey.bak` and `x.tmp` stay junk, and the trash script accepts them.
- A `CHANGELOG.md` entry under `Fixed`.

### Nice to have
- None.

## Implementation

### Module: facts
- **Location**: `skills/brush/scripts/collect_facts.py`
- **Responsibility**: classify untracked files
- **Exports**: `classify_path()`
- New symbols: `BACKUP_RE`, `is_secret`

```python
BACKUP_RE = re.compile(r"(?:~|\.(?:bak|orig|rej|tmp|temp|swp|swo))+$")

def is_secret(name: str) -> bool:
    """A backup or editor copy of a secret is a secret: server.key.bak, .server.key.swp."""
    base = BACKUP_RE.sub("", name)
    return any(fnmatch.fnmatch(n, g) for n in (name, base, base.removeprefix(".")) for g in SECRETS)
```

### Module: trash
- **Location**: `skills/brush/scripts/trash_untracked.py`
- **Responsibility**: move untracked files to the trash
- **Exports**: `veto_reason()`
- New symbols: `BACKUP_RE`

`PROTECT_GLOBS` gains `*.p12` and `*.keystore`. The check for a protected name uses the folded name, the folded name without its backup endings, and that name without a leading dot. The pattern lives in both scripts, because each one runs alone.

### Module: tests
- **Location**: `skills/brush/scripts/test_brush_facts.py`, `skills/brush/scripts/test_brush_vetoes.py`
- **Responsibility**: classification and refusal
- **Exports**: none

### Module: changelog
- **Location**: `CHANGELOG.md`
- **Responsibility**: user-visible changes
- **Exports**: none

### Dependencies
- facts: no dependencies
- trash: no dependencies
- tests: depends on [facts, trash]
- changelog: depends on [facts, trash]

## Tasks

### Phase 0: Foundation
- [ ] Classify backup copies of secrets in `skills/brush/scripts/collect_facts.py`, with one parametrized test in `skills/brush/scripts/test_brush_facts.py` over the names under "Must have". Acceptance: `uv run pytest skills/brush/scripts/test_brush_facts.py` passes, and the new test fails on the old code.
- [ ] Refuse the same names in `skills/brush/scripts/trash_untracked.py`, with one parametrized test in `skills/brush/scripts/test_brush_vetoes.py`, one test that both scripts hold the same backup pattern and that each secret pattern of the facts script is protected by the trash script, and the `CHANGELOG.md` entry. Acceptance: `uv run pytest skills/brush/scripts/test_brush_vetoes.py` passes, and the new tests fail on the old code.

## Success Criteria

- No name that the facts script calls `secret` is accepted by the trash script.
