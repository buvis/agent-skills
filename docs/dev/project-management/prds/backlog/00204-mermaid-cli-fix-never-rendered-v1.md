---
design: skip
default_model: sonnet
model_tier_rationale: one CI job, one fixture and two pin tests, all given as exact text; every check fails loudly.
---
# The mermaid-cli 12 fix is never rendered in a test

Source: agoge run 2026-12-06, finding 34 of 34 (LOW, unverified, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

The `[Unreleased]` entry "Mermaid rendering works with mermaid-cli 12, which removed `-w`; `--width` now sets the PNG's largest side (before scale)" rests on one argv assertion, `test_mermaid_passes_size_because_cli_12_dropped_width` in `skills/publish-confluence-docs/tests/test_confluence_portability.py`. That test patches the subprocess call, so it proves what `render` in `skills/publish-confluence-docs/scripts/mermaid_to_png.py` passes to `mmdc`, not that `mmdc` accepts it. CI never installs `mmdc`. A change in the real CLI, or a wrong claim about what `--size` does, would ship unnoticed.

## Solution

Add a CI job named `mermaid` that installs the mermaid-cli version the skill's `package.json` pins (today exactly 12.2.0), renders one committed diagram through `mermaid_to_png.py` at two widths, and checks the PNG sizes. The version comes only from `skills/publish-confluence-docs/package.json`, never from an ad hoc `@latest`, so CI tests what a Renovate bump proposes. A pin test keeps that dependency on an exact 12.x release, so a major bump fails until someone re-checks the flags.

The size check does not assume the exact pixel rule, which is the unverified part. It asserts what the flag must do in any case: at `--width 300` the largest side is at most 300 px, and at `--width 600` it is larger than at 300. The fixture is a left-to-right chain of eight nodes, far wider than 600 px at its natural size, so a `--width` that does not reach the PNG fails the second assertion, and a rejected flag fails the render itself.

Create `skills/publish-confluence-docs/tests/fixtures/wide-diagram.md` with this content (the heading names the output file Wide.png):

````markdown
# Wide

```mermaid
graph LR
  A[Parse] --> B[Extract] --> C[Write mmd] --> D[Run mmdc] --> E[Check PNG] --> F[Attach] --> G[Embed] --> H[Publish]
```
````

Add this job to `.github/workflows/ci.yml`, after the `node` job, with the same pinned action SHAs the other jobs use:

```yaml
  # The mermaid-cli 12 fix (--size replaced -w) is otherwise checked only by
  # an argv assertion. Render a real diagram with the CLI version the skill's
  # package.json pins, and check that --width reaches the PNG.
  mermaid:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7

      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7
        with:
          node-version: 26

      - name: Install the pinned mermaid-cli
        run: npm install --prefix skills/publish-confluence-docs --no-audit --no-fund

      # Ubuntu 24.04 runners forbid the unprivileged user namespaces that
      # Chromium's sandbox needs, so mmdc's headless browser would not start.
      - name: Allow Chromium's sandbox
        run: |
          if [ -e /proc/sys/kernel/apparmor_restrict_unprivileged_userns ]; then
            sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
          fi

      - name: Render one diagram at two widths
        run: |
          python3 skills/publish-confluence-docs/scripts/mermaid_to_png.py skills/publish-confluence-docs/tests/fixtures/wide-diagram.md --output-dir "$RUNNER_TEMP/w300" --width 300 --scale 1
          python3 skills/publish-confluence-docs/scripts/mermaid_to_png.py skills/publish-confluence-docs/tests/fixtures/wide-diagram.md --output-dir "$RUNNER_TEMP/w600" --width 600 --scale 1

      - name: Check that --width bounds the PNG
        run: |
          python3 - "$RUNNER_TEMP/w300/Wide.png" "$RUNNER_TEMP/w600/Wide.png" <<'EOF'
          import struct, sys
          def largest(path):
              with open(path, "rb") as f:
                  head = f.read(24)
              if head[:8] != b"\x89PNG\r\n\x1a\n":
                  sys.exit(f"{path} is not a PNG")
              return max(struct.unpack(">II", head[16:24]))
          small, large = largest(sys.argv[1]), largest(sys.argv[2])
          print(f"largest side: {small} px at --width 300, {large} px at --width 600")
          if not 0 < small <= 300:
              sys.exit(f"--width 300 gave a largest side of {small} px")
          if large <= small:
              sys.exit(f"--width 600 gave {large} px, not more than {small} px")
          EOF
```

Add `test_mermaid_job_renders_the_fixture_with_the_pinned_cli` to `tests/test_ci_workflow.py`, using the existing `jobs` and `steps_of` helpers. It asserts:

- `jobs()` has the key `mermaid`, and neither the job nor any of its steps sets `continue-on-error`;
- the job's `run:` blocks, joined, contain `npm install --prefix skills/publish-confluence-docs` and do not contain `@mermaid-js/mermaid-cli@`;
- they contain `skills/publish-confluence-docs/scripts/mermaid_to_png.py skills/publish-confluence-docs/tests/fixtures/wide-diagram.md` once with `--width 300 --scale 1` and once with `--width 600 --scale 1`;
- they contain both `w300/Wide.png` and `w600/Wide.png`;
- the fixture file exists.

Add `test_mermaid_cli_is_pinned_to_an_exact_12_release` to the `PortabilityTests` class in `skills/publish-confluence-docs/tests/test_confluence_portability.py`. It reads `package.json` beside the `scripts/` directory and asserts that its `dependencies` value for `@mermaid-js/mermaid-cli` fully matches the regular expression `12\.\d+\.\d+`.

## Requirements

### Must have

- CI has a `mermaid` job that installs mermaid-cli from the skill's `package.json`, renders the fixture through `mermaid_to_png.py` at `--width 300` and `--width 600`, and fails unless the 300 render's largest side is at most 300 px and the 600 render's is larger.
- `uv run pytest tests/test_ci_workflow.py -k mermaid_job` fails on the unmodified workflow and passes after the change.
- `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py -k exact_12_release` passes.
- No CHANGELOG entry: the change is CI and tests only, which the changelog rule exempts.

### Nice to have

- None.

## Implementation

### Module: mermaid render check
- **Location**: `.github/workflows/ci.yml`, `skills/publish-confluence-docs/tests/fixtures/wide-diagram.md`, `tests/test_ci_workflow.py`, `skills/publish-confluence-docs/tests/test_confluence_portability.py`
- **Responsibility**: prove in CI that the pinned mermaid-cli renders a diagram with the flags `mermaid_to_png.py` passes, and keep the CLI pinned to one major version.
- **Exports**: none
- New symbols: `test_mermaid_job_renders_the_fixture_with_the_pinned_cli`, `test_mermaid_cli_is_pinned_to_an_exact_12_release`
- **Risk**: the job adds npm install and a Chromium download to CI time, about a minute or two. The sandbox step is the expected fix on Ubuntu 24.04 runners but has not run here; if the render still fails with a sandbox error, report it rather than adding a no-sandbox flag to the product script inside this PRD. If the first real run shows that mermaid-cli 12.2.0 rejects `--size`, or that `--width` does not bound the PNG, the job has found the regression it exists to find: leave the check as written and file the product fix as its own PRD.

### Dependencies
- mermaid render check: No dependencies (foundation)

## Test Strategy

The regression check is `test_mermaid_job_renders_the_fixture_with_the_pinned_cli`, which fails today because `.github/workflows/ci.yml` defines no `mermaid` job, and the `mermaid` job itself, which runs the real CLI on every push and pull request.

The evidence is **unverified**: no `mmdc` was installed where the audit ran, so nobody has run `--size` against mermaid-cli 12.2.0. Nothing local proves the fix either; the first green `mermaid` job run in GitHub Actions is the first real check. If `npm` and network access are available where this PRD is built, the two render commands and the size check from the job can also run locally after `npm install --prefix skills/publish-confluence-docs`.

The finding's evidence, verbatim:

```
`mmdc` is not installed here, so `--size` was not run against mmdc 12.2.0.
```

## Tasks

### Phase 0: Fix
- [ ] Create the fixture `skills/publish-confluence-docs/tests/fixtures/wide-diagram.md` and add `test_mermaid_job_renders_the_fixture_with_the_pinned_cli` to `tests/test_ci_workflow.py` as specified; watch it fail (no deps) - Acceptance: `uv run pytest tests/test_ci_workflow.py -k mermaid_job` fails on the unmodified `.github/workflows/ci.yml`.
- [ ] Add the `mermaid` job from the Solution to `.github/workflows/ci.yml` (depends on: previous task) - Acceptance: `uv run pytest tests/test_ci_workflow.py` passes; `rg -n "^  mermaid:$" .github/workflows/ci.yml` matches one line; `rg -c -F "npm install --prefix skills/publish-confluence-docs" .github/workflows/ci.yml` prints 1.
- [ ] Add `test_mermaid_cli_is_pinned_to_an_exact_12_release` to `skills/publish-confluence-docs/tests/test_confluence_portability.py` as specified (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py -k exact_12_release` passes.

## Success Criteria

- `uv run pytest tests/test_ci_workflow.py -k mermaid_job` and `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py -k exact_12_release` pass; the full gate passes: `uv run python scripts/gate.py` ends with `FAIL 0`.
- After the change reaches master, the `mermaid` job of the latest CI run on master concluded `success` (read it with `gh run list --repo buvis/agent-skills --workflow ci.yml --branch master --limit 1 --json databaseId`, then `gh run view <databaseId> --repo buvis/agent-skills --json jobs`).
