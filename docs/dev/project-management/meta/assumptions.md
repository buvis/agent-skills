# Assumptions: PRD 00222 (template build grows with symlinks)

## 1: Build the archive link index and directory set once in use-qwen trees.py

- Tess: the failing test goes in `test_eval_tree_links_typed.py`; it counts `_fold` calls and `eval_harness` steps with `sys.settrace`.
- Tess: a directory walk done wholly in C counts as one step, so the tests cannot see it. Loop-pass counting was confirmed on Python 3.13 only; CI also runs 3.10 and Windows.
- Ivan: the new parameters of the private helpers are positional and required; `### Changed` goes before `### Fixed` in the changelog.
- Ivan (style fix): `_git`, `_git_bytes`, `_changes` and `_GIT_TIMEOUT_S` moved to `trees_git.py`; a patch of `trees._GIT_TIMEOUT_S` no longer changes the timeout, and no test does that.
- Orchestrator: the split-hygiene finding on `bare_ci` is a false positive; `built_repo` needs that fixture import.
- Orchestrator: the per-task review ran as a native Sonnet agent, because the CLI runner could not refresh its login inside the sandbox. It returned two LOW naming findings; neither is fixed.
