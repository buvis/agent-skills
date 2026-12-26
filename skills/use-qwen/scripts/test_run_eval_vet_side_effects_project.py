"""Tests for the vet side_effects check in a uv project (PRD 00230 task 5): the project-aware
candidate_cmd rule, the `uv sync` setup on the disposable clone, and the run-time refusal of a
vetting that predates the project check.

The uv here is a fake executable in a temp dir: `<dir>/uv sync` does what the fixture says and
`<dir>/uv run <cmd...>` executes `<cmd...>`. Every call is logged to `<dir>/calls.jsonl`, outside
the clone. No network and no real uv are needed.
"""
import json
import os
import shlex
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from eval_harness import attempt, records, vetting
from eval_harness_fixtures import (
    BROKEN_IMPL,
    FIXED_IMPL,
    IDENTITY,
    IMPL_NAME,
    ORACLE,
    TEST_NAME,
    _git,
)

# `scratch`, `shim` and `vetted` are fixtures: pytest resolves them from this module's namespace.
from eval_harness_run_helpers import (
    PREDATES,
    PYTEST_SEGMENT,
    _copy,
    _engine,
    _new_bundle,
    _read_json,
    _run_direct,
    _stub_dispatch,
    scratch,
    shim,
    vetted,
)


STRAY_LINE = "1-calc: the side_effects check failed; see vetting.json"
SIDE_EFFECTS_KEYS = {"command", "result", "stray", "setup", "refusal"}
PROJECT_PREDATES = "1-calc: vetting.json predates the project side-effect check; re-vet"
BYPASS_FLAGS = (
    "--no-project", "--isolated", "--no-sync", "--no-install-project", "--active", "--no-config",
    "--script", "--gui-script", "--project", "--directory", "--only-dev", "--only-group",
    "--no-workspace",
)
BYPASS_ENV = (
    "UV_NO_PROJECT", "UV_ISOLATED", "UV_NO_SYNC", "UV_NO_CONFIG", "UV_PROJECT", "UV_WORKING_DIR",
)
# Shares the UV_NO_PROJECT prefix, so it must still reach the segments.
PROBE_ENV = "UV_NO_PROJECT_PROBE"
BYPASS = "candidate_cmd bypasses the uv project with %s"
NO_UV_RUN = "candidate_cmd does not run the tests through uv run"
ISOLATED_TOOL = "candidate_cmd runs an isolated uv tool environment"
NO_CANDIDATE = "uv project: spec.json needs a candidate_cmd that runs the tests through uv run"
PROJECT_TOML = '[project]\nname = "calc"\nversion = "0.1.0"\n'
NOT_A_PROJECT_TOML = (
    "# no [project] table here\n[tool.ruff]\nline-length = 100\n\n"
    '[project.urls]\nHome = "https://example.invalid"\n'
)
PASSING_RUN = "{uv} run python -m pytest"

FAKE_UV = r'''
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ("UV_NO_PROJECT", "UV_ISOLATED", "UV_NO_SYNC", "UV_NO_CONFIG", "UV_PROJECT",
         "UV_WORKING_DIR", "UV_NO_PROJECT_PROBE")
args = sys.argv[1:]
with open(os.path.join(HERE, "calls.jsonl"), "a", encoding="utf-8") as log:
    log.write(json.dumps({"argv": args, "cwd": os.getcwd(),
                          "env": {name: os.environ.get(name) for name in NAMES}}) + "\n")
if args[:1] == ["sync"]:
    with open(os.path.join(HERE, "sync.json"), encoding="utf-8") as fh:
        sync = json.load(fh)
    if sync["touch"]:
        with open(sync["touch"], "a", encoding="utf-8") as fh:
            fh.write("# rewritten by uv sync\n")
    if sync["sleep"]:
        subprocess.run(["sleep", str(sync["sleep"])])
    sys.exit(sync["rc"])
if args[:1] == ["run"]:
    rest = args[1:]
    while rest and rest[0].startswith("-"):
        rest = rest[2:] if rest[0] == "--with" else rest[1:]
    if rest and rest[0] == "python":
        rest[0] = sys.executable
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
    # not exec: on Windows it ends this process at once, so bash would see exit 0
    sys.exit(subprocess.run(rest, env=env).returncode)
sys.exit(2)
'''


# -- helpers ---------------------------------------------------------------


def _fake_uv(directory, touch=None, rc=0, sleep=0):
    """Write the fake `uv` into `directory`; its `sync` appends to `touch`, sleeps, exits `rc`.

    The commands run in bash, which eats the backslashes of a Windows path: name it with
    `.as_posix()` there. A shell wrapper starts Python, because a shebang cannot hold every path.
    """
    directory.mkdir()
    uv = directory / "uv"
    script = directory / "fake_uv.py"
    script.write_text(FAKE_UV, encoding="utf-8")
    command = shlex.join([Path(sys.executable).as_posix(), script.as_posix()])
    uv.write_text(f'#!/bin/sh\nexec {command} "$@"\n', encoding="utf-8", newline="\n")
    uv.chmod(0o755)
    (directory / "sync.json").write_text(
        json.dumps({"touch": touch, "rc": rc, "sleep": sleep}), encoding="utf-8"
    )
    return uv


def _calls(uv):
    log = uv.parent / "calls.jsonl"
    if not log.exists():
        return []
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]


def _verbs(uv):
    return [call["argv"][0] for call in _calls(uv)]


def _uv_repo(pyproject):
    """A repo builder: the fixture task plus tracked README.md, .gitignore and pyproject.toml."""
    def build(root):
        _git(root, *IDENTITY, "init")
        (root / IMPL_NAME).write_text(BROKEN_IMPL, encoding="utf-8", newline="")
        (root / TEST_NAME).write_text(ORACLE, encoding="utf-8", newline="")
        (root / "README.md").write_text("docs\n", encoding="utf-8")
        (root / ".gitignore").write_text("ignored/\n", encoding="utf-8")
        (root / "pyproject.toml").write_text(pyproject, encoding="utf-8")
        _git(root, "add", IMPL_NAME, TEST_NAME, "README.md", ".gitignore", "pyproject.toml")
        _git(root, *IDENTITY, "commit", "-m", "base")
        first = _git(root, "rev-parse", "HEAD")
        (root / IMPL_NAME).write_text(FIXED_IMPL, encoding="utf-8", newline="")
        _git(root, "add", IMPL_NAME)
        _git(root, *IDENTITY, "commit", "-m", "task")
        last = _git(root, "rev-parse", "HEAD")
        return {"repo": root, "first": first, "last": last, "impl": IMPL_NAME, "test": TEST_NAME}
    return build


def _vet_uv(scratch, monkeypatch, name, uv, *, pyproject=PROJECT_TOML, bound=1800.0,
            **spec_kwargs):
    """Vet one task with the project setup pointed at the fake `uv`."""
    # raising=False: on code without the attribute the vet still runs, so the test
    # reproduces the hidden write instead of erroring in its own setup.
    monkeypatch.setattr(vetting, "PROJECT_SETUP", f"{uv.as_posix()} sync", raising=False)
    bundle = _new_bundle(scratch, name, {"1-calc": spec_kwargs}, build=_uv_repo(pyproject))
    task = bundle.root / "tasks" / "1-calc"
    rc = attempt.vet(bundle.root, bound)
    return rc, task, _read_json(task / "vetting.json"), bundle.infos["1-calc"]["repo"]


def _assert_refused(rc, task, record, err, refusal):
    assert rc == 1, err
    assert STRAY_LINE in err
    assert not (task / "ready").exists()
    assert record["ready"] is False
    assert set(record["side_effects"]) == SIDE_EFFECTS_KEYS
    assert record["side_effects"]["refusal"] == refusal
    assert record["necessity"] == {}


# -- the contract names ------------------------------------------------------


def test_the_project_setup_and_bypass_lists_match_the_contract():
    assert vetting.PROJECT_SETUP == "uv sync"
    assert sorted(vetting.UV_BYPASS_FLAGS) == sorted(BYPASS_FLAGS)
    assert sorted(vetting.UV_BYPASS_ENV) == sorted(BYPASS_ENV)
    assert "-s" not in vetting.UV_BYPASS_FLAGS  # pytest uses -s


# -- is_uv_project -----------------------------------------------------------


@pytest.mark.parametrize("files, expected", [
    pytest.param({}, False, id="no-project-files"),
    pytest.param({"uv.lock": "version = 1\n"}, True, id="uv-lock-only"),
    pytest.param({"pyproject.toml": PROJECT_TOML}, True, id="project-table"),
    pytest.param({"pyproject.toml": "[tool.uv]\n  [project]   # the table\nname = 'x'\n"}, True,
                 id="indented-project-table-with-comment"),
    pytest.param({"pyproject.toml": NOT_A_PROJECT_TOML}, False, id="project-urls-and-comment"),
    pytest.param({"pyproject.toml": "[projects]\n[project.optional-dependencies]\n"}, False,
                 id="near-miss-table-names"),
])
def test_is_uv_project_detects_a_lock_or_a_project_table(tmp_path, files, expected):
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")

    assert vetting.is_uv_project(tmp_path) is expected


def test_is_uv_project_ignores_a_uv_lock_that_is_not_a_file(tmp_path):
    (tmp_path / "uv.lock").mkdir()
    (tmp_path / "pyproject.toml").write_text(NOT_A_PROJECT_TOML, encoding="utf-8")

    assert vetting.is_uv_project(tmp_path) is False


@pytest.mark.skipif(not hasattr(os, "geteuid") or os.geteuid() == 0,
                    reason="needs a user that file modes can lock out")
def test_is_uv_project_counts_an_unreadable_pyproject_as_a_project(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(NOT_A_PROJECT_TOML, encoding="utf-8")
    pyproject.chmod(0)
    try:
        assert vetting.is_uv_project(tmp_path) is True
    finally:
        pyproject.chmod(0o644)


# -- candidate_refusal -------------------------------------------------------


@pytest.mark.parametrize("candidate", [
    pytest.param(("uv run pytest",), id="plain"),
    pytest.param(("uv run -- pytest",), id="end-options"),
    pytest.param(("uv run --no-dev pytest",), id="no-dev"),
    pytest.param(("/opt/tools/uv run --offline pytest -q",), id="absolute-uv-with-an-option"),
    pytest.param(("uv.exe run pytest",), id="uv-exe"),
    pytest.param(("uv --offline run pytest",), id="option-before-run"),
    pytest.param(("echo start", "uv run pytest -q"), id="uv-run-in-a-later-segment"),
    pytest.param(("uv run pytest -s -k no_sync_isolated --no-projects",), id="near-miss-tokens"),
    pytest.param(("UV_NO_SYNC_PROBE=1 uv run pytest",), id="near-miss-variable"),
])
def test_candidate_refusal_accepts_a_project_aware_uv_run(candidate):
    assert vetting.candidate_refusal(candidate) is None


@pytest.mark.parametrize("candidate, refusal", [
    pytest.param(("uv run 'unterminated",),
                 "candidate_cmd segment %r does not parse" % "uv run 'unterminated", id="parse"),
    pytest.param(("uv run --offline --no-project --with pytest python -m pytest",),
                 BYPASS % "--no-project", id="00183-shape"),
    pytest.param(("env UV_WORKING_DIR=/elsewhere uv run pytest",), BYPASS % "UV_WORKING_DIR",
                 id="variable-after-env"),
    pytest.param(("uv run pytest", "env uv tool run pytest"), ISOLATED_TOOL, id="env-tool"),
    pytest.param(("uv run pytest", "uv run -s foo.py"), BYPASS % "-s", id="short-script"),
    pytest.param(("uv tool run pytest",), ISOLATED_TOOL, id="uv-tool-run"),
    pytest.param(("uv --offline tool run pytest",), ISOLATED_TOOL, id="uv-option-tool-run"),
    pytest.param(("uvx pytest",), ISOLATED_TOOL, id="uvx"),
    pytest.param(("/opt/bin/uvx pytest",), ISOLATED_TOOL, id="absolute-uvx"),
    pytest.param(("pytest -q",), NO_UV_RUN, id="no-uv"),
    pytest.param(("uvicorn run app",), NO_UV_RUN, id="uv-prefixed-binary"),
    pytest.param(("/opt/bin/fuv run pytest",), NO_UV_RUN, id="uv-suffixed-binary"),
    pytest.param(("uv pip install pytest",), NO_UV_RUN, id="uv-without-run"),
    pytest.param(("echo uv", "run pytest"), NO_UV_RUN, id="uv-and-run-in-two-segments"),
    pytest.param((), NO_UV_RUN, id="empty"),
    pytest.param(("UV_NO_SYNC=1 uv run --isolated pytest",), BYPASS % "--isolated",
                 id="flag-before-variable"),
    pytest.param(("UV_PROJECT=/elsewhere uvx pytest",), BYPASS % "UV_PROJECT",
                 id="variable-before-tool"),
    pytest.param(("uvx --no-project pytest",), BYPASS % "--no-project", id="flag-before-tool"),
    pytest.param(("uvx pytest", "uv run pytest"), ISOLATED_TOOL, id="uvx-then-clean-segment"),
    pytest.param(("uv tool run pytest", "uv run pytest"), ISOLATED_TOOL,
                 id="uv-tool-run-then-clean-segment"),
])
def test_candidate_refusal_names_why_a_candidate_cannot_stand_for_the_project(candidate, refusal):
    assert vetting.candidate_refusal(candidate) == refusal


@pytest.mark.parametrize("flag", BYPASS_FLAGS)
def test_candidate_refusal_names_each_bypass_flag_bare_or_with_a_value(flag):
    assert vetting.candidate_refusal((f"uv run {flag} pytest",)) == BYPASS % flag
    assert vetting.candidate_refusal(("echo ok", f"uv run {flag}=x pytest")) == BYPASS % flag
    # the offending segment comes first and a clean one follows: every segment is checked
    assert vetting.candidate_refusal((f"uv run {flag} pytest", "uv run pytest")) == BYPASS % flag
    assert vetting.candidate_refusal((f"uv run {flag}=x pytest", "uv run pytest")) == BYPASS % flag


@pytest.mark.parametrize("name", BYPASS_ENV)
def test_candidate_refusal_names_each_bypass_variable(name):
    assert vetting.candidate_refusal((f"{name}=1 uv run pytest",)) == BYPASS % name
    # the offending segment comes first and a clean one follows: every segment is checked
    assert vetting.candidate_refusal((f"{name}=1 uv run pytest", "uv run pytest")) == BYPASS % name


# -- vet: the side_effects check in a uv project ------------------------------


@pytest.mark.parametrize("candidate, refusal", [
    pytest.param("{uv} run --offline --no-project --with pytest python -m pytest",
                 BYPASS % "--no-project", id="00183-isolated-candidate"),
    pytest.param("UV_NO_SYNC=1 " + PASSING_RUN, BYPASS % "UV_NO_SYNC", id="no-sync-variable"),
    pytest.param("{uv} tool run pytest", ISOLATED_TOOL, id="uv-tool-run"),
    pytest.param("{dir}/uvx pytest", ISOLATED_TOOL, id="uvx"),
    pytest.param(PYTEST_SEGMENT, NO_UV_RUN, id="no-uv-run"),
])
def test_vet_refuses_a_candidate_that_bypasses_the_uv_project_and_runs_nothing(
    scratch, monkeypatch, capsys, request, candidate, refusal
):
    name = "uvp-refuse-" + request.node.callspec.id
    uv = _fake_uv(scratch / f"{name}-uv", touch="README.md")
    command = candidate.format(uv=uv.as_posix(), dir=uv.parent.as_posix())

    rc, task, record, _repo = _vet_uv(scratch, monkeypatch, name, uv, candidate_cmd=[command])

    _assert_refused(rc, task, record, capsys.readouterr().err, refusal)
    side_effects = record["side_effects"]
    assert side_effects["command"] == "candidate"
    assert side_effects["setup"] is None and side_effects["result"] is None
    assert side_effects["stray"] == []  # the README-rewriting setup never ran
    assert _calls(uv) == []


def test_vet_refuses_a_uv_project_with_no_candidate_cmd_and_runs_nothing(
    scratch, monkeypatch, capsys
):
    uv = _fake_uv(scratch / "uvp-no-candidate-uv", touch="README.md")

    rc, task, record, _repo = _vet_uv(scratch, monkeypatch, "uvp-no-candidate", uv)

    _assert_refused(rc, task, record, capsys.readouterr().err, NO_CANDIDATE)
    side_effects = record["side_effects"]
    assert side_effects["command"] == "raw"
    assert side_effects["setup"] is None and side_effects["result"] is None
    assert side_effects["stray"] == []
    assert _calls(uv) == []


@pytest.mark.parametrize("touched", ["README.md", "pyproject.toml"])
def test_vet_fails_when_the_project_setup_rewrites_a_tracked_file(
    scratch, monkeypatch, capsys, touched
):
    name = "uvp-setup-writes-" + touched.replace(".", "-")
    uv = _fake_uv(scratch / f"{name}-uv", touch=touched)

    rc, task, record, repo = _vet_uv(
        scratch, monkeypatch, name, uv, candidate_cmd=[PASSING_RUN.format(uv=uv.as_posix())]
    )

    _assert_refused(rc, task, record, capsys.readouterr().err, None)
    side_effects = record["side_effects"]
    assert side_effects["stray"] == [touched]
    assert side_effects["setup"]["rc"] == 0 and side_effects["setup"]["timed_out"] is False
    assert side_effects["result"]["rc"] == 0
    calls = _calls(uv)
    assert [call["argv"][0] for call in calls] == ["sync", "run"]
    # one disposable clone for both segments, never the source repo
    assert calls[0]["cwd"] == calls[1]["cwd"]
    assert os.path.realpath(calls[0]["cwd"]) != os.path.realpath(repo)
    assert (repo / "README.md").read_text(encoding="utf-8") == "docs\n"
    assert (repo / "pyproject.toml").read_text(encoding="utf-8") == PROJECT_TOML


@pytest.mark.parametrize("setup_rc", [4, 7])
def test_vet_refuses_a_failed_project_setup_without_running_the_candidate(
    scratch, monkeypatch, capsys, setup_rc
):
    name = f"uvp-setup-rc-{setup_rc}"
    uv = _fake_uv(scratch / f"{name}-uv", rc=setup_rc)

    rc, task, record, _repo = _vet_uv(
        scratch, monkeypatch, name, uv, candidate_cmd=[PASSING_RUN.format(uv=uv.as_posix())]
    )

    refusal = f"project setup `uv sync` failed with rc {setup_rc}"
    _assert_refused(rc, task, record, capsys.readouterr().err, refusal)
    side_effects = record["side_effects"]
    assert side_effects["setup"]["rc"] == setup_rc
    assert side_effects["result"] is None
    assert side_effects["stray"] == []
    assert _verbs(uv) == ["sync"]


def test_successful_setup_with_no_time_left_never_starts_the_candidate(scratch, monkeypatch):
    uv = _fake_uv(scratch / "uvp-no-time")
    ticks = iter([0.0, 10.0])
    monkeypatch.setattr(vetting, "time", SimpleNamespace(monotonic=lambda: next(ticks)))
    monkeypatch.setattr(vetting, "PROJECT_SETUP", f"{uv.as_posix()} sync")
    report = vetting._project_run([PASSING_RUN.format(uv=uv.as_posix())], scratch, 10.0)
    assert report["refusal"] == "project setup used the whole gate bound"
    assert _verbs(uv) == ["sync"]


def test_vet_refuses_a_project_setup_that_uses_the_bound_without_starting_the_candidate(
    scratch, monkeypatch, capsys
):
    uv = _fake_uv(scratch / "uvp-setup-slow-uv", sleep=60)

    rc, task, record, _repo = _vet_uv(
        scratch, monkeypatch, "uvp-setup-slow", uv, bound=3.0,
        candidate_cmd=[PASSING_RUN.format(uv=uv.as_posix())],
    )

    refusal = "project setup `uv sync` timed out"
    _assert_refused(rc, task, record, capsys.readouterr().err, refusal)
    assert record["side_effects"]["setup"]["timed_out"] is True
    assert record["side_effects"]["result"] is None
    assert _verbs(uv) == ["sync"]


@pytest.mark.parametrize("code", [3, 5])
def test_vet_refuses_a_candidate_that_exits_nonzero_in_a_uv_project(
    scratch, monkeypatch, capsys, code
):
    name = f"uvp-candidate-exit-{code}"
    uv = _fake_uv(scratch / f"{name}-uv")

    rc, task, record, _repo = _vet_uv(
        scratch, monkeypatch, name, uv, candidate_cmd=[f"{uv.as_posix()} run sh -c 'exit {code}'"]
    )

    refusal = f"candidate_cmd exited {code} in the uv project"
    _assert_refused(rc, task, record, capsys.readouterr().err, refusal)
    side_effects = record["side_effects"]
    assert side_effects["result"]["rc"] == code
    assert side_effects["result"]["timed_out"] is False
    assert side_effects["setup"]["rc"] == 0
    assert side_effects["stray"] == []
    assert _verbs(uv) == ["sync", "run"]


def test_vet_fails_when_the_candidate_rewrites_a_tracked_file_in_a_uv_project(
    scratch, monkeypatch, capsys
):
    uv = _fake_uv(scratch / "uvp-candidate-writes-uv")

    rc, task, record, repo = _vet_uv(
        scratch, monkeypatch, "uvp-candidate-writes", uv,
        candidate_cmd=[f"{uv.as_posix()} run sh -c 'echo x >> README.md'"],
    )

    # stray is measured after the candidate, not only after `uv sync`
    _assert_refused(rc, task, record, capsys.readouterr().err, None)
    side_effects = record["side_effects"]
    assert side_effects["stray"] == ["README.md"]
    assert side_effects["setup"]["rc"] == 0 and side_effects["setup"]["timed_out"] is False
    assert side_effects["result"]["rc"] == 0 and side_effects["result"]["timed_out"] is False
    assert _verbs(uv) == ["sync", "run"]
    assert (repo / "README.md").read_text(encoding="utf-8") == "docs\n"


@pytest.mark.parametrize("sync_sleep, candidate_sleep, bound", [
    # the candidate alone overruns the bound
    pytest.param(0, 60, 3.0, id="candidate-overruns-the-bound"),
    # the candidate fits the full bound but not what `uv sync` left of it
    pytest.param(3, 4.5, 6.0, id="candidate-gets-only-what-setup-left"),
])
def test_vet_fails_a_uv_project_candidate_that_times_out(
    scratch, monkeypatch, capsys, request, sync_sleep, candidate_sleep, bound
):
    name = "uvp-candidate-timeout-" + request.node.callspec.id
    uv = _fake_uv(scratch / f"{name}-uv", sleep=sync_sleep)

    rc, task, record, _repo = _vet_uv(
        scratch, monkeypatch, name, uv, bound=bound,
        candidate_cmd=[f"{uv.as_posix()} run sleep {candidate_sleep}"],
    )

    err = capsys.readouterr().err
    assert rc == 1, err
    assert STRAY_LINE in err
    assert not (task / "ready").exists()
    assert record["ready"] is False
    side_effects = record["side_effects"]
    assert set(side_effects) == SIDE_EFFECTS_KEYS
    assert side_effects["setup"]["rc"] == 0 and side_effects["setup"]["timed_out"] is False
    assert side_effects["result"]["timed_out"] is True
    assert side_effects["stray"] == []
    assert _verbs(uv) == ["sync", "run"]


def test_vet_marks_a_clean_uv_project_ready_and_records_the_setup(scratch, monkeypatch, capsys):
    uv = _fake_uv(scratch / "uvp-clean-uv")

    rc, task, record, _repo = _vet_uv(
        scratch, monkeypatch, "uvp-clean", uv, candidate_cmd=[PASSING_RUN.format(uv=uv.as_posix())]
    )

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    assert record["ready"] is True
    side_effects = record["side_effects"]
    assert set(side_effects) == SIDE_EFFECTS_KEYS
    assert side_effects["command"] == "candidate"
    assert side_effects["refusal"] is None
    assert side_effects["stray"] == []
    assert side_effects["setup"]["rc"] == 0 and side_effects["setup"]["timed_out"] is False
    assert side_effects["result"]["rc"] == 0 and side_effects["result"]["timed_out"] is False
    assert [call["argv"] for call in _calls(uv)] == [["sync"], ["run", "python", "-m", "pytest"]]
    assert records.validate_record("vetting", record) is None


@pytest.mark.parametrize("value", [
    pytest.param("1", id="one"),
    pytest.param("/elsewhere", id="path"),
    pytest.param("true", id="true"),
    pytest.param("0", id="zero"),
    pytest.param("", id="empty"),
])
def test_vet_keeps_inherited_uv_bypass_variables_out_of_the_project_segments(
    scratch, monkeypatch, capsys, request, value
):
    # every value is removed, not only "1": uv reads some of these as paths or other truths
    for name in BYPASS_ENV:
        monkeypatch.setenv(name, value)
    monkeypatch.setenv(PROBE_ENV, "kept")
    name = "uvp-env-" + request.node.callspec.id
    uv = _fake_uv(scratch / f"{name}-uv")

    rc, task, _record, _repo = _vet_uv(
        scratch, monkeypatch, name, uv, candidate_cmd=[PASSING_RUN.format(uv=uv.as_posix())]
    )

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    calls = _calls(uv)
    assert [call["argv"][0] for call in calls] == ["sync", "run"]
    for call in calls:
        assert {name: call["env"][name] for name in BYPASS_ENV} == dict.fromkeys(BYPASS_ENV)
        assert call["env"][PROBE_ENV] == "kept"


def test_vet_keeps_todays_rule_for_a_pyproject_without_a_project_table(
    scratch, monkeypatch, capsys
):
    uv = _fake_uv(scratch / "uvp-not-a-project-uv", touch="README.md")

    rc, task, record, _repo = _vet_uv(
        scratch, monkeypatch, "uvp-not-a-project", uv, pyproject=NOT_A_PROJECT_TOML,
        candidate_cmd=["exit 3"],
    )

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    side_effects = record["side_effects"]
    assert side_effects["setup"] is None and side_effects["refusal"] is None
    assert side_effects["result"]["rc"] == 3  # the exit code decides nothing here
    assert side_effects["stray"] == []
    assert _calls(uv) == []


# -- run: a vetting that predates the project check is refused ----------------


def test_run_refuses_a_vetting_whose_side_effects_predate_the_project_check(
    tmp_path, vetted, shim, capsys, monkeypatch
):
    root = _copy(vetted.root, tmp_path.resolve() / "bundle")
    path = root / "tasks" / "1-calc" / "vetting.json"
    record = _read_json(path)
    record["side_effects"] = {key: record["side_effects"][key]
                              for key in ("command", "result", "stray")}
    path.write_text(json.dumps(record, sort_keys=True), encoding="utf-8")
    dispatches = _stub_dispatch(monkeypatch)

    rc = _run_direct(root, "legacy-project", [_engine(shim, "pass")], "description")

    err = capsys.readouterr().err
    assert records.validate_record("vetting", record) is None  # the legacy block still validates
    assert rc == 1
    assert f"run refused: {PROJECT_PREDATES}" in err, err
    assert PREDATES not in err
    assert not (root / "runs" / "legacy-project").exists()
    assert dispatches == []


def test_run_admits_a_freshly_vetted_five_key_side_effects_block(
    tmp_path, vetted, shim, capsys, monkeypatch
):
    root = _copy(vetted.root, tmp_path.resolve() / "bundle")
    record = _read_json(root / "tasks" / "1-calc" / "vetting.json")
    _stub_dispatch(monkeypatch)

    rc = _run_direct(root, "fresh-project", [_engine(shim, "pass")], "description")

    assert set(record["side_effects"]) == SIDE_EFFECTS_KEYS
    assert record["side_effects"]["refusal"] is None
    assert rc == 0, capsys.readouterr().err
    assert (root / "runs" / "fresh-project").is_dir()


@pytest.mark.parametrize("command", ["echo uv run pytest", "uv run", "uv run --help",
                                     "uv run -h pytest", "uv run -s foo.py", "uv run --with pytest"])
def test_candidate_requires_a_project_executable(command):
    assert vetting.candidate_refusal((command,))


def test_project_table_with_inner_spaces_requires_project_vetting(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[ project ]\n", encoding="utf-8")
    assert vetting.is_uv_project(tmp_path)
