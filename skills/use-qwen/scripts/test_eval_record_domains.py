"""Tests for the run, pretask, sealed and server field domains, and native clone paths.

Every path here is a literal string: the contract judges a clone by shape, never
by the host it is read on, so these cases run unskipped on any platform.
"""
import pytest

from eval_harness import records

from eval_harness_record_helpers import (pretask_record, run_record, sealed_record,
                                         server_record, server_sample_record,
                                         server_samples_record)
from test_eval_records import attempt

SHA256 = "c" * 64
NATIVE_ABSOLUTE = [
    "/tmp/eval/clone",
    "C:\\a\\evidence\\runs\\r1\\1-cmd1-a1\\clone",
    "C:/a/evidence/clone",
    "d:\\x",
    "E:\\build\\clone",
    "z:/x",
    "\\\\srv\\share\\evidence\\clone",
    "\\\\nas01\\builds\\clone",
]
NOT_ABSOLUTE = ["clones/3", "relative\\path", "C:relative", "", "C:", None, 7, "\\clone",
                "1:\\x", "::/x", " :/x", "\\\\", "\\\\srv", "\\\\srv\\"]
# Not a digest: wrong alphabet, wrong length either way, a word, the wrong
# sentinel, and the shapes int(value, 16) would still parse.
NOT_A_DIGEST = ["z" * 64, "c" * 65, "c" * 63, "banana", "x", SHA256.upper(), "ABSENT",
                "0x" + "c" * 62, "-" + "c" * 63, " " + "c" * 63, "c" * 31 + "_" + "c" * 32]


def _field_path(exc) -> str:
    """The part of a RecordError message before the value: the field it names."""
    return str(exc.value).split(": ", 1)[0]
ALL_NULL_KEYS = {"run": records.RUN_KEYS, "pretask": records.PRETASK_KEYS,
                 "sealed": records.SEALED_KEYS}


def task(**over):
    base = run_record()["tasks"][0]
    base.update(over)
    return base


def engine(**over):
    base = run_record()["engines"][0]
    base.update(over)
    return base


def rejects(kind, record, field):
    """validate_record raises a RecordError whose field path names `field`.

    The path, not the whole message: the message ends with the value's repr,
    and a whole-record repr carries every key name of the record.
    """
    with pytest.raises(records.RecordError) as exc:
        records.validate_record(kind, record)
    assert field in _field_path(exc), str(exc.value)


# --- the builders and the restore fixture ---------------------------------


@pytest.mark.parametrize("kind, record", [
    ("run", run_record()),
    ("pretask", pretask_record()),
    ("sealed", sealed_record()),
    ("server", server_record()),
])
def test_each_builder_yields_a_valid_record_of_its_kind(kind, record):
    assert records.validate_record(kind, record) is None


def test_the_restore_fixture_run_record_is_contract_valid():
    # what eval_harness_evidence_helpers._build_run writes to runs/r1/run.json
    assert records.validate_record("run", run_record(run_id="r1")) is None


# --- native absolute paths --------------------------------------------------


@pytest.mark.parametrize("path", NATIVE_ABSOLUTE)
def test_accepts_a_native_absolute_clone_from_either_platform(path):
    assert records.validate_record("attempt", attempt(clone=path)) is None


@pytest.mark.parametrize("path", NATIVE_ABSOLUTE)
def test_accepts_a_native_absolute_task_repo_from_either_platform(path):
    assert records.validate_record("run", run_record(tasks=[task(repo=path)])) is None


@pytest.mark.parametrize("path", NOT_ABSOLUTE)
def test_rejects_a_clone_that_is_not_an_absolute_path(path):
    rejects("attempt", attempt(clone=path), "clone")


@pytest.mark.parametrize("path", NOT_ABSOLUTE)
def test_rejects_a_task_repo_that_is_not_an_absolute_path(path):
    rejects("run", run_record(tasks=[task(repo=path)]), "tasks")


# --- all-null records -------------------------------------------------------


@pytest.mark.parametrize("kind", sorted(ALL_NULL_KEYS))
def test_rejects_an_all_null_record_naming_a_field(kind):
    with pytest.raises(records.RecordError) as exc:
        records.validate_record(kind, dict.fromkeys(ALL_NULL_KEYS[kind]))
    assert any(key in _field_path(exc) for key in ALL_NULL_KEYS[kind]), str(exc.value)


def test_accepts_an_all_null_server_block():
    null_server = dict.fromkeys(records.SERVER_KEYS)
    assert records.validate_record("server", null_server) is None
    assert records.validate_record("run", run_record(server=null_server)) is None


# --- pretask and sealed -----------------------------------------------------


@pytest.mark.parametrize("kind", ["pretask", "sealed"])
@pytest.mark.parametrize("override, field", [
    ({"head_sha": None}, "head_sha"),
    ({"head_sha": 7}, "head_sha"),
    ({"head_sha": ""}, "head_sha"),
    ({"writable": {"src\\calc.py": SHA256}}, "writable"),
    ({"writable": {"/calc.py": SHA256}}, "writable"),
    ({"writable": {"": SHA256}}, "writable"),
    ({"writable": {"calc.py": None}}, "writable"),
    ({"writable": {"calc.py": 7}}, "writable"),
    ({"writable": [SHA256]}, "writable"),
    ({"oracle": {"tests\\test_calc.py": "absent"}}, "oracle"),
    ({"oracle": {"/test_calc.py": "absent"}}, "oracle"),
    ({"oracle": {"test_calc.py": None}}, "oracle"),
    ({"oracle": {"test_calc.py": 7}}, "oracle"),
    ({"oracle": ["test_calc.py"]}, "oracle"),
] + [({"writable": {"calc.py": bad}}, "writable") for bad in NOT_A_DIGEST]
  + [({"oracle": {"test_calc.py": bad}}, "oracle") for bad in NOT_A_DIGEST])
def test_rejects_an_out_of_domain_template_field(kind, override, field):
    rejects(kind, pretask_record(**override), field)


@pytest.mark.parametrize("kind", ["pretask", "sealed"])
@pytest.mark.parametrize("override", [
    {"writable": {"calc.py": "absent"}},
    {"writable": {"calc.py": SHA256, "src/pkg/util.py": "absent"}},
    {"oracle": {"tests/test_calc.py": SHA256}},
])
def test_accepts_a_hashed_or_absent_slash_form_template_path(kind, override):
    assert records.validate_record(kind, pretask_record(**override)) is None


# --- run ----------------------------------------------------------------------


@pytest.mark.parametrize("override, field", [
    ({"schema_version": 2}, "schema_version"),
    ({"schema_version": "1"}, "schema_version"),
    ({"schema_version": None}, "schema_version"),
    ({"schema_version": True}, "schema_version"),
    ({"schema_version": 1.0}, "schema_version"),
    ({"run_id": ""}, "run_id"),
    ({"run_id": None}, "run_id"),
    ({"run_id": 1}, "run_id"),
    ({"started": "2026-09-13 12:00:00"}, "started"),
    ({"started": "2026-09-13T12:00:00"}, "started"),
    ({"started": "2026-09-13T12:00:00+00:00"}, "started"),
    ({"started": "2026-09-13T12:00:00.500Z"}, "started"),
    ({"started": "Tuesday"}, "started"),
    ({"started": "YYYY-MM-DDThh:mm:ssZ"}, "started"),
    ({"started": None}, "started"),
    ({"config": []}, "config"),
    ({"config": None}, "config"),
    ({"engines": [engine(id="cmd3")]}, "engines"),
    ({"engines": [dict(engine(), extra=None)]}, "engines"),
    ({"engines": [{"id": "cmd1"}]}, "engines"),
    ({"engines": [engine(command=None)]}, "engines"),
    ({"engines": [engine(command="")]}, "engines"),
    ({"engines": engine()}, "engines"),
    ({"tasks": [task(id="1")]}, "tasks"),
    ({"tasks": [task(id=True)]}, "tasks"),
    ({"tasks": [task(slug="")]}, "tasks"),
    ({"tasks": [task(slug=None)]}, "tasks"),
    ({"tasks": [task(kind="one-file")]}, "tasks"),
    ({"tasks": [task(repo="relative/repo")]}, "tasks"),
    ({"tasks": [task(writable=["b.py", "a.py"])]}, "tasks"),
    ({"tasks": [task(writable=["src\\a.py"])]}, "tasks"),
    ({"tasks": [task(oracle=["/test_calc.py"])]}, "tasks"),
    ({"tasks": [task(oracle=["tests/b.py", "tests/a.py"])]}, "tasks"),
    ({"tasks": [task(prompt_sha256="A" * 64)]}, "tasks"),
    ({"tasks": [task(prompt_sha256="a" * 63)]}, "tasks"),
    ({"tasks": [task(prompt_sha256="z" * 64)]}, "tasks"),
    ({"tasks": [task(prompt_sha256="a" * 65)]}, "tasks"),
    ({"tasks": [task(prompt_sha256="banana")]}, "tasks"),
    # the template map's "absent" sentinel is not a prompt digest
    ({"tasks": [task(prompt_sha256="absent")]}, "tasks"),
    ({"tasks": [dict(task(), extra=None)]}, "tasks"),
    ({"tasks": [{k: v for k, v in task().items() if k != "slug"}]}, "tasks"),
    ({"tasks": task()}, "tasks"),
    ({"versions": []}, "versions"),
    ({"versions": {"pi": 7}}, "versions"),
    ({"server": None}, "server"),
    ({"server": {k: v for k, v in server_record().items() if k != "n_ctx"}}, "server"),
    ({"server": server_record(n_ctx="131072")}, "server"),
    ({"server": server_record(n_ctx=131072.5)}, "server"),
    ({"server": server_record(supports_reasoning_effort="yes")}, "server"),
    ({"server": server_record(supports_reasoning_effort=1)}, "server"),
])
def test_rejects_an_out_of_domain_run_field(override, field):
    rejects("run", run_record(**override), field)


@pytest.mark.parametrize("override", [
    {"engines": [{"id": name, "command": "x"} for name in ("qwen", "sonnet", "cmd1", "cmd2")]},
    {"tasks": [task(kind="multi-file", writable=["a.py", "b.py"], oracle=[])]},
    {"tasks": [task(), task(id=2, slug="other", writable=["src/pkg/b.py"])]},
    {"config": {"nested": [1, {"x": None}], "flag": True}},
    {"versions": {"pi": "0.9.1", "claude": None}},
    {"server": server_record(n_ctx=131072, model_alias="qwen3-coder-30b", build_info="b6000",
                             sampling={"temperature": 0.7}, supports_reasoning_effort=True,
                             declared_effort="high", metadata_error="404")},
])
def test_accepts_every_value_the_run_domains_permit(override):
    assert records.validate_record("run", run_record(**override)) is None


# --- server -------------------------------------------------------------------


@pytest.mark.parametrize("override, field", [
    ({"n_ctx": "131072"}, "n_ctx"),
    ({"n_ctx": True}, "n_ctx"),
    ({"n_ctx": 131072.5}, "n_ctx"),
    ({"model_alias": 7}, "model_alias"),
    ({"build_info": 7}, "build_info"),
    ({"sampling": [0.7]}, "sampling"),
    ({"supports_reasoning_effort": "yes"}, "supports_reasoning_effort"),
    ({"supports_reasoning_effort": 1}, "supports_reasoning_effort"),
    ({"supports_reasoning_effort": 0}, "supports_reasoning_effort"),
    ({"declared_effort": 7}, "declared_effort"),
    ({"metadata_error": 404}, "metadata_error"),
])
def test_rejects_an_out_of_domain_server_field(override, field):
    rejects("server", server_record(**override), field)


@pytest.mark.parametrize("record", [
    server_record(n_ctx=131072, model_alias="qwen3-coder-30b", build_info="b6000",
                  sampling={"temperature": 0.7}, supports_reasoning_effort=False,
                  declared_effort="high", metadata_error="404"),
    # the shape eval_harness_run_helpers._spy_engine_probes builds: two fields set, rest null
    dict(dict.fromkeys(records.SERVER_KEYS), model_alias="spy r1", declared_effort="high"),
])
def test_accepts_a_server_block_with_any_field_null(record):
    assert records.validate_record("server", record) is None


# --- run schema 2 and its key sets --------------------------------------------

URL = "http://127.0.0.1:8080/v1"
OTHER_URL = "https://llm.example.com"
LEGACY_RUN_KEYS = ("schema_version", "run_id", "started", "config", "engines", "tasks",
                   "versions", "server")
NOT_PUBLIC_URL = [
    "", "127.0.0.1:8080", "localhost:8080", "ftp://llm.example.com", "httpx://llm.example.com",
    "file:///tmp/llama.sock", "http://", "http:/llm.example.com", "//llm.example.com",
    "http://user:secret@llm.example.com", "https://token@llm.example.com/v1",
    # urlsplit puts this '@' in the path, so the netloc alone looks clean
    "http://user:p/ss@llm.example.com",
    "http://llm.example.com/v1?api_key=secret", "http://llm.example.com/v1#models",
    "http://llm.example.com:notaport", "http://llm.example.com:99999",
    7, True, ["http://llm.example.com"], {"url": URL},
]


def run_v2(**over):
    """A nine-key schema 2 run of the cmd engine, sampled at URL."""
    return run_record(**{"schema_version": 2, "provider_url": URL, **over})


def test_run_and_sample_key_sets_are_the_contract():
    assert records.RUN_KEYS == LEGACY_RUN_KEYS + ("provider_url",)
    assert records._LEGACY_RUN_KEYS == LEGACY_RUN_KEYS
    assert records.SERVER_SAMPLE_KEYS == ("taken", "provider_url", "props_error",
                                          "models_error", "model_ids", "model_alias",
                                          "build_info", "n_ctx")
    assert records.SERVER_SAMPLES_KEYS == ("before", "after")
    assert records.RECORD_KINDS[-2:] == ("server_sample", "server_samples")
    assert {"attempt", "run", "vetting", "server"} <= set(records.RECORD_KINDS)


@pytest.mark.parametrize("record", [
    run_record(),
    # the shape of the archived 00183 run.json: eight keys, schema 1, a qwen engine
    run_record(engines=[{"id": "qwen", "command": "pi --provider llama"},
                        {"id": "cmd1", "command": "cmd:fake pass"}],
               config=dict(run_record()["config"], qwen_model="qwen3-coder-30b"),
               server=server_record(n_ctx=131072, model_alias="qwen3-coder-30b",
                                    build_info="b6000")),
], ids=["cmd-only", "archived-00183-shape"])
def test_accepts_an_eight_key_schema_1_run_unchanged(record):
    assert set(record) == set(LEGACY_RUN_KEYS)
    assert records.validate_record("run", record) is None


@pytest.mark.parametrize("url", [None, URL, OTHER_URL, "http://localhost:8080",
                                 "https://llm.example.com:8443/v1/",
                                 # varied hosts, ports and paths: no fixed allowlist
                                 "http://10.0.0.5:8080", "http://[::1]:8080/v1",
                                 "https://api.example.net/v1", "http://example.org",
                                 "https://h:443/a/b/v1/"])
def test_accepts_a_schema_2_run_with_a_null_or_public_provider_url(url):
    assert records.validate_record("run", run_v2(provider_url=url)) is None


@pytest.mark.parametrize("url", NOT_PUBLIC_URL, ids=repr)
def test_rejects_a_provider_url_that_is_not_a_public_http_url(url):
    rejects("run", run_v2(provider_url=url), "provider_url")


@pytest.mark.parametrize("record", [
    run_record(schema_version=2),  # eight keys cannot claim schema 2
    run_record(schema_version=3),
    run_v2(schema_version=1),  # nine keys cannot claim schema 1
    run_v2(schema_version=1, provider_url=None),
    run_v2(schema_version=3),
    run_v2(schema_version=0),
    run_v2(schema_version="2"),
    run_v2(schema_version=2.0),
    run_v2(schema_version=None),
], ids=repr)
def test_rejects_a_schema_version_that_does_not_match_the_key_form(record):
    rejects("run", record, "schema_version")


@pytest.mark.parametrize("record", [None, [], ["schema_version"], "run.json", 2])
def test_rejects_a_run_record_that_is_not_an_object(record):
    with pytest.raises(records.RecordError):
        records.validate_record("run", record)


# --- server_sample and server_samples -------------------------------------------

UNREACHABLE = dict(dict.fromkeys(records.SERVER_SAMPLE_KEYS), taken="2026-09-13T12:00:05Z",
                   props_error="connection refused", models_error="timed out after 5s")


@pytest.mark.parametrize("record", [
    server_sample_record(),
    server_sample_record(taken="2027-01-02T03:04:05Z", provider_url=OTHER_URL,
                         model_ids=["qwen2.5-coder-7b", "qwen3-coder-30b"], model_alias="coder",
                         build_info="b7001 (abc123)", n_ctx=32768),
    UNREACHABLE,
    dict(dict.fromkeys(records.SERVER_SAMPLE_KEYS), taken="2026-09-13T12:00:05Z"),
    server_sample_record(model_ids=[], model_alias="", build_info="", n_ctx=0),
], ids=["complete", "remote", "unreachable", "all-null", "empty-values"])
def test_accepts_a_server_sample_in_domain(record):
    assert records.validate_record("server_sample", record) is None


@pytest.mark.parametrize("override, field", [
    ({"taken": None}, "taken"),
    ({"taken": "2026-09-13 12:00:05"}, "taken"),
    ({"taken": "2026-09-13T12:00:05.5Z"}, "taken"),
    ({"taken": "now"}, "taken"),
    ({"provider_url": "http://user:secret@127.0.0.1:8080"}, "provider_url"),
    ({"provider_url": "http://127.0.0.1:8080/v1?key=secret"}, "provider_url"),
    ({"provider_url": "127.0.0.1:8080"}, "provider_url"),
    ({"props_error": ""}, "props_error"),
    ({"props_error": 404}, "props_error"),
    ({"models_error": ""}, "models_error"),
    ({"models_error": False}, "models_error"),
    ({"model_ids": "qwen3-coder-30b"}, "model_ids"),
    ({"model_ids": ["qwen3-coder-30b", "a-model"]}, "model_ids"),
    ({"model_ids": ["", "qwen3-coder-30b"]}, "model_ids"),
    ({"model_ids": ["a-model", 7]}, "model_ids"),
    ({"model_ids": [None]}, "model_ids"),
    ({"model_alias": 7}, "model_alias"),
    ({"model_alias": ["coder"]}, "model_alias"),
    ({"build_info": 6000}, "build_info"),
    ({"n_ctx": "131072"}, "n_ctx"),
    ({"n_ctx": True}, "n_ctx"),
    ({"n_ctx": 131072.0}, "n_ctx"),
])
def test_rejects_an_out_of_domain_server_sample_field(override, field):
    rejects("server_sample", server_sample_record(**override), field)


@pytest.mark.parametrize("record", [
    server_samples_record(),
    server_samples_record(after=None),  # the run halted before its final sample
    server_samples_record(before=UNREACHABLE, after=UNREACHABLE),
], ids=["complete", "halted", "unreachable"])
def test_accepts_a_server_samples_record_in_domain(record):
    assert records.validate_record("server_samples", record) is None


@pytest.mark.parametrize("record, field", [
    (server_samples_record(before=None), "before"),
    (server_samples_record(before=server_sample_record(taken="soon")), "before"),
    (server_samples_record(before=[server_sample_record()]), "before"),
    (server_samples_record(after=server_sample_record(n_ctx="4096")), "after"),
    (server_samples_record(after={k: v for k, v in server_sample_record().items()
                                  if k != "n_ctx"}), "after"),
    (server_samples_record(after=dict(server_sample_record(), api_key=None)), "after"),
    (server_samples_record(after=[]), "after"),
])
def test_rejects_a_malformed_sample_naming_which_one(record, field):
    rejects("server_samples", record, field)


# --- server_continuity ------------------------------------------------------------

QWEN = "qwen3-coder-30b"


def qwen_run(**over):
    """A schema 2 run with qwen listed after a cmd engine, sampled at URL."""
    base = run_v2(engines=[{"id": "cmd1", "command": "cmd:fake pass"},
                           {"id": "qwen", "command": "pi --provider llama"}],
                  config=dict(run_record()["config"], qwen_model=QWEN))
    base.update(over)
    return base


def legacy_qwen_run():
    run = {k: v for k, v in qwen_run().items() if k != "provider_url"}
    return dict(run, schema_version=1)


def remote_pair():
    """A second consistent run and samples: other URL, model, alias, build and stamps."""
    model = "qwen2.5-coder-7b"
    run = qwen_run(provider_url=OTHER_URL, started="2027-01-02T03:00:00Z",
                   config=dict(run_record()["config"], qwen_model=model))
    same = {"provider_url": OTHER_URL, "model_ids": [model, "qwen3-embed"],
            "model_alias": "coder-7b", "build_info": "b7001", "n_ctx": 32768}
    return run, {"before": server_sample_record(taken="2027-01-02T03:00:01Z", **same),
                 "after": server_sample_record(taken="2027-01-02T04:00:00Z", **same)}


def samples_with(before=None, after=None):
    base = server_samples_record()
    return {"before": dict(base["before"], **(before or {})),
            "after": dict(base["after"], **(after or {}))}


def continuity(run, samples):
    """server_continuity, plus its shape rule: problems are empty iff the status is not
    `unverified` (`verified` and `not-applicable` always carry [])."""
    status, problems = records.server_continuity(run, samples)
    assert type(status) is str, (status, problems)
    assert status in {"verified", "unverified", "not-applicable"}, (status, problems)
    assert isinstance(problems, list), (status, problems)
    assert status != "unverified" or problems != [], (status, problems)
    assert status == "unverified" or problems == [], (status, problems)
    return status, problems


PAIRS = [(qwen_run(), server_samples_record()), remote_pair()]


@pytest.mark.parametrize("run, samples", PAIRS, ids=["local", "remote"])
def test_matching_complete_samples_are_verified(run, samples):
    assert records.validate_record("run", run) is None
    assert records.validate_record("server_samples", samples) is None
    assert records.server_continuity(run, samples) == ("verified", [])


QWEN_ENGINE = {"id": "qwen", "command": "pi --provider llama"}
CMD1 = {"id": "cmd1", "command": "cmd:fake pass"}
SONNET = {"id": "sonnet", "command": "claude"}


@pytest.mark.parametrize("engines", [
    [QWEN_ENGINE, CMD1],
    [CMD1, QWEN_ENGINE, SONNET],
    [QWEN_ENGINE],
], ids=["qwen-first", "qwen-middle", "qwen-alone"])
@pytest.mark.parametrize("samples, expected", [
    (server_samples_record(), ("verified", [])),
    (samples_with(after={"n_ctx": 65536}), ("unverified", ["n_ctx changed: 131072 -> 65536"])),
], ids=["verified-pair", "changed-field"])
def test_the_qwen_engine_counts_wherever_it_is_listed(engines, samples, expected):
    assert continuity(qwen_run(), samples) == expected  # qwen listed last
    assert continuity(qwen_run(engines=engines), samples) == expected


@pytest.mark.parametrize("engines", [
    [{"id": "cmd1", "command": "cmd:fake pass"}],
    [{"id": "sonnet", "command": "claude"}, {"id": "cmd2", "command": "x"}],
    [],
    [{"id": "qwen3", "command": "pi"}, {"id": "Qwen", "command": "pi"},
     {"id": "qwen-local", "command": "pi"}],
], ids=["cmd", "sonnet-and-cmd", "none", "near-miss-ids"])
@pytest.mark.parametrize("samples", [None, server_samples_record(after=None),
                                     samples_with(after={"n_ctx": 1})])
def test_a_run_without_the_qwen_engine_is_not_applicable(engines, samples):
    assert continuity(qwen_run(engines=engines), samples) == ("not-applicable", [])
    legacy = dict(legacy_qwen_run(), engines=engines)
    assert continuity(legacy, samples) == ("not-applicable", [])


@pytest.mark.parametrize("samples", [server_samples_record(), None,
                                     server_samples_record(after=None)])
def test_a_schema_1_qwen_run_is_unverified_never_verified(samples):
    assert records.validate_record("run", legacy_qwen_run()) is None
    assert continuity(legacy_qwen_run(), samples) == (
        "unverified", ["run.json predates server samples (schema 1)"])


@pytest.mark.parametrize("run, samples", PAIRS, ids=["local", "remote"])
def test_missing_samples_or_a_missing_final_sample_is_unverified(run, samples):
    assert continuity(run, None) == ("unverified", ["server-samples.json missing"])
    assert continuity(run, dict(samples, after=None)) == ("unverified", ["no final server sample"])
    # a missing final sample is the whole verdict, even beside a failed first probe
    broken_before = {"before": dict(samples["before"], props_error="refused"), "after": None}
    assert continuity(run, broken_before) == ("unverified", ["no final server sample"])


@pytest.mark.parametrize("which, key, value, expected", [
    ("after", "model_ids", [QWEN, "qwen3-embed"],
     "model_ids changed: ['qwen3-coder-30b'] -> ['qwen3-coder-30b', 'qwen3-embed']"),
    ("after", "model_alias", "qwen3-coder-30b-q8",
     "model_alias changed: qwen3-coder-30b -> qwen3-coder-30b-q8"),
    ("after", "build_info", "b6001", "build_info changed: b6000 -> b6001"),
    ("after", "build_info", "b600", "build_info changed: b6000 -> b600"),
    ("after", "n_ctx", 65536, "n_ctx changed: 131072 -> 65536"),
    ("before", "n_ctx", 131073, "n_ctx changed: 131073 -> 131072"),
    ("before", "model_alias", "coder", "model_alias changed: coder -> qwen3-coder-30b"),
])
def test_a_field_that_changed_between_samples_is_named(which, key, value, expected):
    samples = samples_with(**{which: {key: value}})
    assert continuity(qwen_run(), samples) == ("unverified", [expected])


@pytest.mark.parametrize("run_url, before_url, after_url", [
    (OTHER_URL, URL, URL),
    (URL, OTHER_URL, URL),
    (URL, URL, OTHER_URL),
    (URL, URL, URL + "/"),
    (URL, "http://127.0.0.1:8081/v1", URL),
])
def test_a_provider_url_that_differs_anywhere_is_named(run_url, before_url, after_url):
    samples = samples_with(before={"provider_url": before_url}, after={"provider_url": after_url})
    assert continuity(qwen_run(provider_url=run_url), samples) == (
        "unverified", [f"provider_url changed: {run_url} / {before_url} / {after_url}"])


@pytest.mark.parametrize("which, key, text", [
    ("before", "props_error", "connection refused"),
    ("before", "models_error", "HTTP 503"),
    ("after", "props_error", "timed out after 5s"),
    ("after", "models_error", "HTTP 404"),
])
def test_a_failed_probe_is_named_with_its_error(which, key, text):
    samples = samples_with(**{which: {key: text}})
    assert continuity(qwen_run(), samples) == ("unverified", [f"{which} {key}: {text}"])


MISSING = ([(key, None) for key in ("provider_url", "model_ids", "model_alias", "build_info",
                                    "n_ctx")]
           + [("model_ids", []), ("model_alias", ""), ("build_info", "")])


@pytest.mark.parametrize("which", ["before", "after"])
@pytest.mark.parametrize("key, empty", MISSING, ids=repr)
def test_a_missing_sample_field_is_named(which, key, empty):
    status, problems = continuity(qwen_run(), samples_with(**{which: {key: empty}}))
    other = "after" if which == "before" else "before"
    assert status == "unverified"
    assert f"{which} {key} missing" in problems
    assert f"{other} {key} missing" not in problems


@pytest.mark.parametrize("key, empty", MISSING, ids=repr)
def test_two_missing_values_are_not_continuity(key, empty):
    samples = samples_with(before={key: empty}, after={key: empty})
    status, problems = continuity(qwen_run(), samples)
    assert status == "unverified"
    assert {f"before {key} missing", f"after {key} missing"} <= set(problems)
    if key != "provider_url":  # the run's own URL still differs from two missing ones
        assert not any(problem.startswith(f"{key} changed") for problem in problems)


def test_a_run_without_a_provider_url_is_unverified():
    status, problems = continuity(qwen_run(provider_url=None), server_samples_record())
    assert status == "unverified"
    assert "run.json provider_url missing" in problems


def test_three_missing_provider_urls_are_missing_not_matching():
    samples = samples_with(before={"provider_url": None}, after={"provider_url": None})
    status, problems = continuity(qwen_run(provider_url=None), samples)
    assert status == "unverified"
    assert sorted(problems) == sorted(["run.json provider_url missing",
                                       "before provider_url missing",
                                       "after provider_url missing"])


@pytest.mark.parametrize("ids", [["qwen2.5-coder-7b"], ["qwen3-coder-30b-q8"], ["qwen3-coder"],
                                 ["a-model", "qwen3-coder-30b-q8", "z-model"]])
def test_a_sample_that_does_not_list_the_configured_model_is_named(ids):
    samples = samples_with(before={"model_ids": ids}, after={"model_ids": ids})
    status, problems = continuity(qwen_run(), samples)
    assert status == "unverified"
    assert sorted(problems) == [f"after does not serve {QWEN}", f"before does not serve {QWEN}"]


def test_the_configured_model_is_found_anywhere_in_the_list():
    ids = ["a-model", QWEN, "z-model"]
    samples = samples_with(before={"model_ids": ids}, after={"model_ids": ids})
    assert continuity(qwen_run(), samples) == ("verified", [])


def test_the_model_checked_is_the_one_the_run_config_names():
    run = qwen_run(config=dict(run_record()["config"], qwen_model="qwen2.5-coder-7b"))
    _status, problems = continuity(run, server_samples_record())
    assert sorted(problems) == ["after does not serve qwen2.5-coder-7b",
                                "before does not serve qwen2.5-coder-7b"]


def test_a_model_dropped_only_by_the_final_sample_is_named_twice_over():
    samples = samples_with(after={"model_ids": ["qwen2.5-coder-7b"]})
    _status, problems = continuity(qwen_run(), samples)
    assert sorted(problems) == sorted([
        "model_ids changed: ['qwen3-coder-30b'] -> ['qwen2.5-coder-7b']",
        f"after does not serve {QWEN}"])


@pytest.mark.parametrize("before_taken, after_taken, expected", [
    ("2026-09-13T11:59:59Z", "2026-09-13T12:30:00Z", ["before sample taken before run started"]),
    ("2026-09-12T23:00:00Z", "2026-09-13T12:30:00Z", ["before sample taken before run started"]),
    ("2026-09-13T12:00:05Z", "2026-09-13T12:00:04Z", ["after sample taken before before sample"]),
    ("2026-09-13T12:00:00Z", "2026-09-13T12:00:00Z", []),  # the same second is not before
    ("2026-09-13T11:00:00Z", "2026-09-13T10:00:00Z", ["before sample taken before run started",
                                                      "after sample taken before before sample"]),
])
def test_sample_order_is_judged_from_the_stamps(before_taken, after_taken, expected):
    samples = samples_with(before={"taken": before_taken}, after={"taken": after_taken})
    status, problems = continuity(qwen_run(), samples)
    assert sorted(problems) == sorted(expected)
    assert status == ("unverified" if expected else "verified")


@pytest.mark.parametrize("started", [5, ["2026-09-13T12:00:00Z"]], ids=["int", "list"])
def test_a_non_string_started_is_a_problem_not_a_type_error(started):
    status, problems = continuity(qwen_run(started=started), server_samples_record())
    assert status == "unverified"
    assert problems == ["run.json started is not a string"]


def test_every_problem_is_collected_without_stopping_at_the_first():
    samples = samples_with(before={"props_error": "connection refused", "build_info": None},
                           after={"n_ctx": 65536, "taken": "2026-09-13T12:00:01Z"})
    status, problems = continuity(qwen_run(), samples)
    assert status == "unverified"
    assert sorted(problems) == sorted([
        "before props_error: connection refused",
        "before build_info missing",
        "build_info changed: None -> b6000",
        "n_ctx changed: 131072 -> 65536",
        "after sample taken before before sample",
    ])


@pytest.mark.parametrize("run, expected", [
    ({"engines": [{"id": "qwen", "command": "pi"}], "schema_version": 2, "config": {},
      "provider_url": URL}, "unverified"),
    ({"engines": [{"id": "qwen", "command": "pi"}], "schema_version": 1, "config": {}},
     "unverified"),
    ({"engines": [{"id": "cmd1", "command": "x"}], "schema_version": 2, "config": {},
      "provider_url": URL}, "not-applicable"),
], ids=["qwen-schema-2", "qwen-schema-1", "cmd"])
def test_judges_a_minimal_run_without_raising(run, expected):
    status, _problems = continuity(run, server_samples_record())
    assert status == expected


@pytest.mark.parametrize("kind", ["run", "server_samples"])
def test_rejected_provider_url_is_absent_from_validation_errors(kind):
    url = "https://%s@localhost/v1" % "private-value"
    record = qwen_run(provider_url=url) if kind == "run" else samples_with(before={"provider_url": url})
    with pytest.raises(records.RecordError, match="provider_url") as error:
        records.validate_record(kind, record)
    assert "private-value" not in str(error.value)


def test_unknown_sample_key_does_not_dump_the_record():
    record = samples_with(before={"provider_url": "https://localhost/v1?key=private-value", "extra": 1})
    with pytest.raises(records.RecordError, match="keys") as error:
        records.validate_record("server_samples", record)
    assert "private-value" not in str(error.value)
