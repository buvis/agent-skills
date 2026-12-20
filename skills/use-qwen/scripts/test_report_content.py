"""Field-content assertions for eval_harness.report.render.

Companion to test_report.py, which covers structural properties (block counts,
section order, counts recount). Every test here recomputes the exact rendered
line for one block or section kind straight from the round's real attempt.json,
run.json, vetting.json, audit.jsonl and sibling out.txt/wrapper.txt/gate.txt/
session.jsonl files - never from a rendered file, never hardcoded from a run
looked at once. Rounds used: "r1" (description, two engines), "tdd" (tdd, one
PASS and one FAIL:test-mutation engine), "stray" (single engine).
"""
import json
import re
from pathlib import Path

import pytest

from eval_harness import records, report
from eval_harness_record_helpers import server_sample_record, server_samples_record

# The last six names are fixtures: pytest resolves them from this module's own
# namespace, so they have to be imported even though nothing here calls them.
from eval_harness_run_helpers import (
    _attempts,
    drifted,
    pair,
    rounds,
    scratch,
    shim,
    slow,
    vetted,
)
from test_report import (
    FAIL_CLASSES,
    _audit_row,
    _block,
    _expected_drops,
    _expected_scored,
    _or,
    _render,
    _run_json,
    _valid_ids,
    _write_audit,
)

# The record field whose value decided each FAIL class (report.py's own comment names the
# same source: records._judge_evidence/_judge_gates). A fixed contract, not a computed value.
CLASS_FIELD = {
    "test-mutation": "oracle_intact", "stray-edit": "stray", "no-edit": "changed",
    "dropped-a-file": "dropped", "vacuous-tests": "gates.ablate", "logic-error": "gates",
}


def _engine_block(counts_section: str, engine: str) -> str:
    """The chunk of a ## Counts section between two blank lines that belongs to `engine`."""
    for chunk in counts_section.split("\n\n"):
        first = chunk.splitlines()[0] if chunk else ""
        if first in (engine, "%s: not_started (NOT_STARTED)" % engine):
            return chunk
    raise AssertionError("no Counts block for %r in %r" % (engine, counts_section))


# -- evidence.md: per-attempt field content, a real (non-INCOMPLETE) record each time --------


def test_evidence_tree_line_renders_the_records_clone_path(rounds):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    aid, record = next(iter(attempts.items()))

    evidence, _, _ = _render(round_)

    block = _block(evidence, list(attempts), aid)
    assert ("Tree: %s" % record["clone"]) in block.splitlines()


def test_evidence_engine_identity_line_renders_the_records_identity(rounds):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    aid, record = next(iter(attempts.items()))
    identity = _or(record["engine_run"]["identity"], "n/a")

    evidence, _, _ = _render(round_)

    block = _block(evidence, list(attempts), aid)
    assert ("Engine identity: `%s`" % identity) in block.splitlines()


def test_evidence_baseline_line_renders_baseline_rc_and_first_failure_from_the_record(rounds):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    aid, record = next((a, r) for a, r in attempts.items() if r["baseline"] is not None)
    baseline = record["baseline"]

    evidence, _, _ = _render(round_)

    block = _block(evidence, list(attempts), aid)
    expected = "Baseline exit code: %s; first failure: `%s`" % (
        _or(baseline["rc"], "n/a"), _or(baseline["first_failure"], "n/a"),
    )
    assert expected in block.splitlines()


def test_evidence_own_gate_ablate_exit_codes_line_renders_the_records_gate_rcs(rounds):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    aid, record = next(
        (a, r) for a, r in attempts.items()
        if r["gates"]["own"] is not None and r["gates"]["gate"] is not None
        and r["gates"]["ablate"] is not None
    )
    gates = record["gates"]

    evidence, _, _ = _render(round_)

    block = _block(evidence, list(attempts), aid)
    expected = "Own/gate/ablation exit codes: %s / %s / %s" % (
        _or(gates["own"]["rc"], "n/a"), _or(gates["gate"]["rc"], "n/a"),
        _or(gates["ablate"]["rc"], "n/a"),
    )
    assert expected in block.splitlines()


def test_evidence_result_line_renders_bare_outcome_or_outcome_colon_class_for_real_records(
    rounds,
):
    round_ = rounds("tdd")
    attempts = _attempts(round_)
    pass_aid, pass_record = next((a, r) for a, r in attempts.items() if r["class"] is None)
    fail_aid, fail_record = next((a, r) for a, r in attempts.items() if r["class"] is not None)

    evidence, _, _ = _render(round_)

    ids_in_order = list(attempts)
    pass_block = _block(evidence, ids_in_order, pass_aid)
    fail_block = _block(evidence, ids_in_order, fail_aid)
    assert ("Result: %s" % pass_record["outcome"]) in pass_block.splitlines()
    assert (
        "Result: %s:%s" % (fail_record["outcome"], fail_record["class"])
    ) in fail_block.splitlines()


# -- report.md: section field content, one row each ------------------------------------------


def test_run_section_renders_run_id_started_tasks_engines_flags_versions_and_server(rounds):
    round_ = rounds("r1")
    run = _run_json(round_)
    engine_order = [engine["id"] for engine in run["engines"]]

    _, report_md, _ = _render(round_)
    lines = report_md.split("## Run", 1)[1].split("## Scores", 1)[0].splitlines()

    assert ("run_id: %s" % run["run_id"]) in lines
    assert ("started: %s" % run["started"]) in lines
    assert ("tasks: %d" % len(run["tasks"])) in lines
    assert ("engines: %s" % ", ".join(engine_order)) in lines
    for key, value in sorted(run["config"].items()):
        assert ("%s: %s" % (key, value)) in lines
    for key, value in sorted(run["versions"].items()):
        assert ("%s: %s" % (key, _or(value, "unavailable"))) in lines
    for key in records.SERVER_KEYS:
        assert ("%s: %s" % (key, _or(run["server"][key], "unavailable"))) in lines


def test_vetting_section_renders_baseline_canonical_rc_and_necessity_holds_for_a_task(rounds):
    round_ = rounds("r1")
    vetting = report._load_vetting(round_.root, _run_json(round_)["tasks"][0])
    baseline, canonical = vetting["baseline"], vetting["canonical"]

    _, report_md, _ = _render(round_)
    lines = report_md.split("## Vetting", 1)[1].split("## Measurements", 1)[0].splitlines()

    assert ("  baseline rc: %s" % _or(baseline["rc"] if baseline else None, "unavailable")
            ) in lines
    assert ("  canonical rc: %s" % _or(canonical["rc"] if canonical else None, "unavailable")
            ) in lines
    for path, necessity in sorted(vetting["necessity"].items()):
        assert ("  necessity %s: holds=%s" % (path, necessity["holds"])) in lines


def test_classification_section_renders_engine_task_class_and_field_for_a_fail_record(rounds):
    round_ = rounds("tdd")
    attempts = _attempts(round_)
    _, record = next((a, r) for a, r in attempts.items() if r["outcome"] == "FAIL")

    _, report_md, _ = _render(round_)
    section = report_md.split("## Classification", 1)[1].split("## Vetting", 1)[0]

    expected = "engine: %s | task: %d | class: %s | field: %s" % (
        record["engine"], record["task"], record["class"], CLASS_FIELD[record["class"]],
    )
    assert expected in section.splitlines()


# -- report.md: exact counts recount, a single-engine run, a retry-then-incomplete pair ------


def _expected_not_started(round_) -> int:
    run = _run_json(round_)
    attempts = _attempts(round_)
    return sum(
        1 for task in run["tasks"] for engine in run["engines"]
        if not any(aid.startswith("%d-%s-a" % (task["id"], engine["id"])) for aid in attempts)
    )


def test_counts_section_renders_exact_fail_class_lines_and_drops_scored_not_started(rounds):
    round_ = rounds("tdd")
    attempts = _attempts(round_)
    engine_order = [e["id"] for e in _run_json(round_)["engines"]]

    _, report_md, _ = _render(round_)
    counts_section = report_md.split("## Counts", 1)[1].split("## Classification", 1)[0]

    for engine in engine_order:
        block = _engine_block(counts_section, engine)
        recs = [r for r in attempts.values() if r["engine"] == engine]
        for cls in FAIL_CLASSES:
            n = sum(1 for r in recs if r["outcome"] == "FAIL" and r["class"] == cls)
            assert ("  FAIL:%s: %d" % (cls, n)) in block.splitlines(), (engine, cls)

    lines = counts_section.splitlines()
    assert ("drops: %d" % _expected_drops(round_)) in lines
    assert ("scored: %d" % _expected_scored(round_)) in lines
    assert ("not_started: %d" % _expected_not_started(round_)) in lines


def test_single_engine_run_renders_the_one_configured_engine_and_never_invents_a_second(rounds):
    round_ = rounds("stray")
    run = _run_json(round_)
    assert len(run["engines"]) == 1
    only_engine = run["engines"][0]["id"]
    assert {r["engine"] for r in _attempts(round_).values()} == {only_engine}

    evidence, report_md, audit_queue = _render(round_)

    for text in (evidence, report_md, audit_queue):
        assert only_engine in text
        assert set(re.findall(r"cmd\d+", text)) <= {only_engine}


def test_retry_then_incomplete_pair_renders_exact_scores_and_counts_lines_and_excludes_scored(
    rounds,
):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    cmd1_ids = [aid for aid, r in attempts.items() if r["engine"] == "cmd1"]
    assert len(cmd1_ids) == 1
    stem, last_no = cmd1_ids[0].rsplit("-a", 1)
    incomplete_dir = round_.run / ("%s-a%d" % (stem, int(last_no) + 1))
    incomplete_dir.mkdir()

    try:
        _, report_md, _ = _render(round_)

        scores_section = report_md.split("## Scores", 1)[1].split("## Counts", 1)[0]
        assert "  cmd1: INCOMPLETE (attempts: 2)" in scores_section.splitlines()

        counts_section = report_md.split("## Counts", 1)[1].split("## Classification", 1)[0]
        cmd1_block = _engine_block(counts_section, "cmd1")
        assert "  attempts: 2" in cmd1_block.splitlines()
        assert "  INCOMPLETE: 1" in cmd1_block.splitlines()
        assert ("scored: %d" % _expected_scored(round_)) in counts_section.splitlines()
    finally:
        incomplete_dir.rmdir()


# -- report.md: Measurements null/zero telemetry ----------------------------------------------


def test_measurements_section_renders_unavailable_for_null_usage_and_zero_for_a_real_effort(
    rounds,
):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    valid_ids = _valid_ids(round_)
    assert valid_ids
    aid = next(
        a for a in valid_ids if any(v is None for v in attempts[a]["engine_run"]["usage"].values())
    )
    null_key = next(k for k, v in attempts[aid]["engine_run"]["usage"].items() if v is None)
    _write_audit(round_, [_audit_row(aid, review_effort_s=0)])

    try:
        _, report_md, _ = _render(round_)
    finally:
        (round_.run / "audit.jsonl").unlink()

    section = report_md.split("## Measurements", 1)[1]
    lines = _block(section, list(attempts), aid).splitlines()
    assert ("  %s: unavailable" % null_key) in lines
    assert "  review_effort_s: 0" in lines


# -- audit-queue.md: field content for one VALID attempt's real files -------------------------


def test_audit_queue_renders_final_message_session_log_gate_exit_and_changed_files(rounds):
    round_ = rounds("r1")
    attempts = _attempts(round_)
    valid_ids = _valid_ids(round_)
    assert valid_ids
    aid = valid_ids[0]
    record = attempts[aid]
    attempt_dir = round_.run / aid
    out_path, session_log_path = attempt_dir / "out.txt", attempt_dir / "session.jsonl"
    gate = record["gates"]["gate"]
    changed = [c["path"] for c in record["changed"]] if record["changed"] else []
    _write_audit(round_, [_audit_row(aid, verdict="unverifiable")])

    try:
        _, _, audit_queue = _render(round_)
    finally:
        (round_.run / "audit.jsonl").unlink()

    lines = _block(audit_queue, valid_ids, aid).splitlines()
    assert ("final message: %s (%s bytes)" % (
        out_path if out_path.is_file() else "unavailable",
        _or(record["engine_run"]["final_message_bytes"], "unavailable"),
    )) in lines
    assert ("session log: %s" % (session_log_path if session_log_path.is_file() else "none")
            ) in lines
    assert ("gate exit code: %s" % (_or(gate["rc"], "n/a") if gate else "n/a")) in lines
    assert ("changed files: %s" % (", ".join(changed) if changed else "none")) in lines
    assert "verdict: unverifiable" in lines


# -- report.md: the side_effects and coverage vetting lines ------------------------------------
# Calls report._vetting_lines directly: the shared `rounds` bundles are vetted once and
# sealed, so building a record with chosen stray paths or mutants through render is awkward.

_RESULT = {"rc": 0, "timed_out": False, "first_failure": None, "failure_kind": None, "wall_s": 1.0}
_KILLED = {"rc": 1, "timed_out": False, "first_failure": "t.py::t", "failure_kind": "test",
           "wall_s": 1.0}


def _vetting_with(**extra) -> dict:
    base = {"baseline": _KILLED, "canonical": _RESULT, "necessity": {}}
    return dict(base, **extra)


def _mutant(killed: bool) -> dict:
    return {"mutant_sha256": "0" * 64, "result": _KILLED if killed else _RESULT, "killed": killed}


def _lines_for(vetting: dict) -> list:
    return report._vetting_lines(vetting, "  ")


@pytest.mark.parametrize("command,stray,expected", [
    ("raw", [], "  side_effects (raw): stray none"),
    ("candidate", ["build/out.txt", "data.db"],
     "  side_effects (candidate): stray build/out.txt, data.db"),
    ("raw", ["README.md"], "  side_effects (raw): stray README.md"),
])
def test_vetting_lines_render_the_side_effects_command_and_stray_paths(command, stray, expected):
    lines = _lines_for(_vetting_with(
        side_effects={"command": command, "result": _RESULT, "stray": stray}))

    assert lines.count(expected) == 1, lines
    assert sum(line.lstrip().startswith("side_effects") for line in lines) == 1


@pytest.mark.parametrize("coverage,expected", [
    ({"a-rule": _mutant(True), "b-rule": _mutant(True), "c-rule": _mutant(False)},
     "  coverage: 2/3 mutants killed; survived c-rule"),
    ({"a-rule": _mutant(True), "b-rule": _mutant(True)},
     "  coverage: 2/2 mutants killed; survived none"),
    ({"x-rule": _mutant(False)}, "  coverage: 0/1 mutants killed; survived x-rule"),
    ({"a-rule": _mutant(False), "b-rule": _mutant(False)},
     "  coverage: 0/2 mutants killed; survived a-rule, b-rule"),
    ({}, "  coverage: 0/0 mutants killed; survived none"),
])
def test_vetting_lines_render_the_coverage_tally_and_survivors(coverage, expected):
    lines = _lines_for(_vetting_with(coverage=coverage))

    assert lines.count(expected) == 1, lines
    assert sum(line.lstrip().startswith("coverage") for line in lines) == 1


@pytest.mark.parametrize("extra", [{}, {"side_effects": None, "coverage": None}],
                         ids=["legacy-keys-absent", "both-keys-null"])
def test_vetting_lines_render_neither_new_line_without_the_keys(extra):
    lines = _lines_for(_vetting_with(**extra))

    assert not any("side_effects" in line or "coverage" in line for line in lines), lines
    assert "  baseline rc: 1" in lines and "  canonical rc: 0" in lines  # the old lines stay


def test_vetting_lines_render_one_new_line_when_only_one_key_is_set():
    only_coverage = _lines_for(_vetting_with(side_effects=None, coverage={}))
    only_side = _lines_for(_vetting_with(
        side_effects={"command": "raw", "result": _RESULT, "stray": []}, coverage=None))

    assert not any("side_effects" in line for line in only_coverage)
    assert "  coverage: 0/0 mutants killed; survived none" in only_coverage
    assert not any("coverage" in line for line in only_side)
    assert "  side_effects (raw): stray none" in only_side


@pytest.mark.parametrize("command,stray,refusal,expected", [
    ("raw", [], "network access denied",
     "  side_effects (raw): stray none; refused: network access denied"),
    ("candidate", ["build/out.txt", "data.db"], "writes outside the clone",
     "  side_effects (candidate): stray build/out.txt, data.db; refused: writes outside the clone"),
    ("raw", ["README.md"], None, "  side_effects (raw): stray README.md"),
], ids=["refused-no-stray", "refused-two-stray", "refusal-null"])
def test_vetting_lines_append_the_side_effects_refusal_only_when_it_is_set(
    command, stray, refusal, expected,
):
    lines = _lines_for(_vetting_with(side_effects={
        "command": command, "result": _RESULT, "stray": stray, "refusal": refusal}))

    assert lines.count(expected) == 1, lines
    assert sum(line.lstrip().startswith("side_effects") for line in lines) == 1
    assert sum("refused:" in line for line in lines) == (0 if refusal is None else 1)


# -- report.md: provider_url and the ### Server continuity block -------------------------------
# Each test rewrites the round's run.json (and server-samples.json beside it), renders, and
# restores both: the `rounds` bundles are module-scoped and shared.

_SAMPLES = "server-samples.json"
_QUALIFICATION = "qualification: blocked (server continuity unverified)"
_LOCAL_URL, _LOCAL_MODEL = "http://127.0.0.1:8080/v1", "qwen3-coder-30b"
_REMOTE_URL, _REMOTE_MODEL = "https://llm.example.com", "qwen2.5-coder-7b"
_REMOTE_SAME = {"provider_url": _REMOTE_URL, "model_ids": [_REMOTE_MODEL, "qwen3-embed"],
                "model_alias": "coder-7b", "build_info": "b7001", "n_ctx": 32768}
SERVERS = [
    pytest.param(_LOCAL_URL, _LOCAL_MODEL, server_samples_record(), id="local"),
    pytest.param(_REMOTE_URL, _REMOTE_MODEL, {
        "before": server_sample_record(taken="2026-09-13T12:00:01Z", **_REMOTE_SAME),
        "after": server_sample_record(taken="2026-09-13T13:00:00Z", **_REMOTE_SAME),
    }, id="remote"),
]


def _qwen_run(round_, url, model) -> dict:
    """The round's run.json as a schema 2 run that also lists the qwen engine, started
    before every sample is taken."""
    run = _run_json(round_)
    return dict(run, schema_version=2, provider_url=url, started="2026-09-13T12:00:00Z",
                engines=[*run["engines"], {"id": "qwen", "command": "pi --provider llama"}],
                config=dict(run["config"], qwen_model=model))


def _render_with(round_, run: dict, samples_text=None) -> str:
    """report.md rendered from `run` and `samples_text` (None: no samples file)."""
    run_path, samples_path = round_.run / "run.json", round_.run / _SAMPLES
    original = run_path.read_text(encoding="utf-8")
    original_samples = samples_path.read_bytes() if samples_path.is_file() else None
    run_path.write_text(json.dumps(run), encoding="utf-8")
    if samples_text is None:
        samples_path.unlink(missing_ok=True)
    else:
        samples_path.write_text(samples_text, encoding="utf-8")
    try:
        _, report_md, _ = _render(round_)
    finally:
        run_path.write_text(original, encoding="utf-8")
        if original_samples is None:
            samples_path.unlink(missing_ok=True)
        else:
            samples_path.write_bytes(original_samples)
    return report_md


def _server_lines(report_md: str) -> list:
    lines = report_md.splitlines()
    start = lines.index("### Server") + 1
    return lines[start:lines.index("### Server continuity")]


def _continuity_block(report_md: str) -> list:
    """The non-blank lines under ### Server continuity, up to the next heading."""
    lines = report_md.splitlines()
    block = []
    for line in lines[lines.index("### Server continuity") + 1:]:
        if line.startswith("#"):
            break
        if line.strip():
            block.append(line)
    return block


def _sample_fields(line: str, which: str) -> dict:
    """`<which>: k=v, ...` parsed by the SERVER_SAMPLE_KEYS order it must follow."""
    keys = records.SERVER_SAMPLE_KEYS
    assert line.startswith("%s: %s=" % (which, keys[0])), line
    rest, fields = line[len(which) + 2:], {}
    for i, key in enumerate(keys):
        rest = rest[len(key) + 1:]
        if i + 1 == len(keys):
            fields[key] = rest
            break
        separator = ", %s=" % keys[i + 1]
        assert separator in rest, (line, separator)
        fields[key], remainder = rest.split(separator, 1)
        rest = keys[i + 1] + "=" + remainder
    return fields


def _assert_sample_line(line: str, which: str, sample: dict) -> None:
    fields = _sample_fields(line, which)
    assert list(fields) == list(records.SERVER_SAMPLE_KEYS)
    for key in ("taken", "provider_url", "model_alias", "build_info", "n_ctx"):
        assert fields[key] == str(sample[key]), (key, line)
    for model_id in sample["model_ids"]:
        assert model_id in fields["model_ids"], line


def _scores(report_md: str) -> str:
    return report_md.split("## Scores", 1)[1].split("## Counts", 1)[0]


@pytest.mark.parametrize("url, model, samples", SERVERS)
def test_matching_samples_render_verified_both_samples_and_no_qualification(
    rounds, url, model, samples,
):
    round_ = rounds("r1")

    report_md = _render_with(round_, _qwen_run(round_, url, model), json.dumps(samples))

    assert _server_lines(report_md)[0] == "provider_url: %s" % url
    block = _continuity_block(report_md)
    assert len(block) == 3, block
    assert block[0] == "status: verified"
    _assert_sample_line(block[1], "before", samples["before"])
    _assert_sample_line(block[2], "after", samples["after"])
    assert not any(line.startswith(("qualification:", "problem:"))
                   for line in report_md.splitlines())


@pytest.mark.parametrize("url, model, samples", SERVERS)
def test_a_qwen_run_without_its_samples_file_renders_unverified_and_blocked(
    rounds, url, model, samples,
):
    round_ = rounds("r1")

    report_md = _render_with(round_, _qwen_run(round_, url, model))

    assert _server_lines(report_md)[0] == "provider_url: %s" % url
    assert _continuity_block(report_md) == [
        "status: unverified", "problem: server-samples.json missing",
        "before: unavailable", "after: unavailable", _QUALIFICATION,
    ]


@pytest.mark.parametrize("url, model, samples", SERVERS)
def test_a_null_after_sample_renders_unverified_no_final_sample_and_blocked(
    rounds, url, model, samples,
):
    round_ = rounds("r1")
    halted = dict(samples, after=None)

    report_md = _render_with(round_, _qwen_run(round_, url, model), json.dumps(halted))

    block = _continuity_block(report_md)
    assert len(block) == 5, block
    assert block[:2] == ["status: unverified", "problem: no final server sample"]
    _assert_sample_line(block[2], "before", samples["before"])
    assert block[3:] == ["after: unavailable", _QUALIFICATION]


def _changed(**sides) -> dict:
    """server_samples_record() with `sides` = {which: {key: value}} laid over each sample."""
    base = server_samples_record()
    return {which: dict(base[which], **sides.get(which, {})) for which in ("before", "after")}


_OTHER_MODEL = ["qwen2.5-coder-7b"]
DISAGREEING = [
    pytest.param(_changed(after={"build_info": "b6001"}),
                 "problem: build_info changed: b6000 -> b6001", id="build-info-changed"),
    pytest.param(_changed(before={"props_error": "connection refused"}),
                 "problem: before props_error: connection refused", id="before-props-error"),
    pytest.param(_changed(after={"models_error": "HTTP 503"}),
                 "problem: after models_error: HTTP 503", id="after-models-error"),
    pytest.param(_changed(before={"model_ids": _OTHER_MODEL}, after={"model_ids": _OTHER_MODEL}),
                 "problem: after does not serve %s" % _LOCAL_MODEL, id="model-not-served"),
]


@pytest.mark.parametrize("samples, literal", DISAGREEING)
def test_valid_samples_that_disagree_render_unverified_their_problems_and_blocked(
    rounds, samples, literal,
):
    round_ = rounds("r1")
    run = _qwen_run(round_, _LOCAL_URL, _LOCAL_MODEL)
    records.validate_record("server_samples", samples)  # each sample is valid on its own
    status, problems = records.server_continuity(run, samples)
    assert status == "unverified" and problems

    report_md = _render_with(round_, run, json.dumps(samples))

    block = _continuity_block(report_md)
    assert len(block) == len(problems) + 4, block
    assert block[0] == "status: unverified"
    assert block[1:1 + len(problems)] == ["problem: %s" % text for text in problems]
    assert literal in block
    _assert_sample_line(block[-3], "before", samples["before"])
    _assert_sample_line(block[-2], "after", samples["after"])
    assert block[-1] == _QUALIFICATION
    assert "status: verified" not in report_md.splitlines()


def test_a_schema_1_qwen_run_renders_provider_url_unavailable_and_unverified(rounds):
    round_ = rounds("r1")
    run = _qwen_run(round_, _LOCAL_URL, _LOCAL_MODEL)
    run.pop("provider_url")
    run["schema_version"] = 1

    report_md = _render_with(round_, run)

    assert _server_lines(report_md)[0] == "provider_url: unavailable"
    block = _continuity_block(report_md)
    assert block[0] == "status: unverified"
    assert "problem: run.json predates server samples (schema 1)" in block
    assert block[-1] == _QUALIFICATION


def _as_is(round_) -> tuple:
    return _run_json(round_), None


def _schema_2_no_url(round_) -> tuple:
    return dict(_run_json(round_), schema_version=2, provider_url=None), None


def _near_miss_qwen_id(round_) -> tuple:
    run = _qwen_run(round_, _LOCAL_URL, _LOCAL_MODEL)
    run["engines"] = [*run["engines"][:-1], {"id": "qwen-local", "command": "pi"}]
    return run, json.dumps(server_samples_record(after=None))


def _invalid_samples_file(round_) -> tuple:
    return _run_json(round_), "{not json"


@pytest.mark.parametrize("build", [_as_is, _schema_2_no_url, _near_miss_qwen_id,
                                   _invalid_samples_file],
                         ids=["round-as-is", "schema-2-null-url", "near-miss-qwen-id",
                              "invalid-samples-file"])
def test_a_run_without_the_qwen_engine_renders_not_applicable_and_no_qualification(
    rounds, build,
):
    round_ = rounds("r1")
    run, samples_text = build(round_)

    report_md = _render_with(round_, run, samples_text)

    url = run.get("provider_url")
    expected_url = "unavailable" if url is None else url
    assert _server_lines(report_md)[0] == "provider_url: %s" % expected_url
    block = _continuity_block(report_md)
    assert block[0] == "status: not-applicable"
    assert not any(line.startswith(("qualification:", "problem:"))
                   for line in report_md.splitlines())


_NO_BUILD_INFO = {k: v for k, v in server_sample_record().items() if k != "build_info"}


@pytest.mark.parametrize("samples_text", [
    "{not json",
    json.dumps({"before": server_sample_record()}),
    json.dumps({"before": None, "after": server_sample_record()}),
    # Shapes only the server_samples record contract rejects:
    json.dumps({"before": _NO_BUILD_INFO, "after": server_sample_record()}),
    json.dumps({"before": 5, "after": server_sample_record()}),
    json.dumps(dict(server_samples_record(), note="extra")),
    json.dumps(_changed(before={"n_ctx": "131072"})),
], ids=["not-json", "missing-after-key", "null-before", "before-missing-a-sample-key",
        "before-is-a-number", "extra-top-level-key", "n-ctx-is-a-string"])
def test_an_invalid_samples_file_renders_unverified_unavailable_samples_and_still_the_scores(
    rounds, samples_text,
):
    round_ = rounds("r1")
    run = _qwen_run(round_, _LOCAL_URL, _LOCAL_MODEL)
    valid_md = _render_with(round_, run, json.dumps(server_samples_record()))

    report_md = _render_with(round_, run, samples_text)

    block = _continuity_block(report_md)
    assert len(block) == 5, block
    assert block[0] == "status: unverified"
    assert block[1].startswith("problem: server-samples.json invalid: "), block
    assert block[2:] == ["before: unavailable", "after: unavailable", _QUALIFICATION]
    assert _scores(report_md) == _scores(valid_md)
    assert "  cmd1: " in _scores(report_md)


def test_an_unreadable_samples_file_renders_unverified_instead_of_a_traceback(
    rounds, monkeypatch,
):
    round_ = rounds("r1")
    run = _qwen_run(round_, _LOCAL_URL, _LOCAL_MODEL)
    real_read_text = Path.read_text

    def read_text(self, *args, **kwargs):
        if self.name == _SAMPLES:
            raise PermissionError(13, "Permission denied", str(self))
        return real_read_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    report_md = _render_with(round_, run, json.dumps(server_samples_record()))

    block = _continuity_block(report_md)
    assert block[0] == "status: unverified"
    assert block[1].startswith("problem: server-samples.json invalid: "), block
