"""The two skill prompts must preserve choices missing from the last report."""

from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def test_follow_up_recovers_picker_questions_before_screening_and_reports_them():
    skill = (SKILLS / "follow-up/SKILL.md").read_text(encoding="utf-8")
    collect = skill.split("### 1. Collect", 1)[1].split("### 2.", 1)[0]
    assert "full session" in collect and "picker calls" in collect
    assert "no report" in collect and "Required: none" in collect
    assert "pending question" in collect and "before screening" in collect
    ask = skill.split("### 7. Ask", 1)[1].split("### 8.", 1)[0]
    assert '--ask "Decide: <question>"' in ask
    assert "Re-ask" in ask and "original options" in ask
    report = skill.split("### 9. Close", 1)[1]
    assert "pending questions" in report and "without a plan step" in report


def test_both_close_modes_keep_recorded_questions_open():
    follow = (SKILLS / "follow-up/SKILL.md").read_text(encoding="utf-8")
    modes = follow.split("## From close", 1)[1].split("## The plan", 1)[0]
    assert "pending question as a blocker in both modes" in modes
    close = (SKILLS / "close/SKILL.md").read_text(encoding="utf-8")
    assert "--decision" in close and "picker calls" in close
    assert "re-ask" in close and "`Required`" in close
    assert "HERDR-CLOSE: no, <pending question>" in close
