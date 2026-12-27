"""Keep decision cards readable in the question picker.

Claude Code prints a newline in an option description as a broken character, so
a Good/Bad/Ugly card there collapses into one line. The question text keeps its
line breaks (both measured in 2.1.358, 2026-12-27), so the card goes there.
"""

from __future__ import annotations

from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def test_multi_line_cards_go_in_the_question_text_not_the_option_description() -> None:
    offenders = [
        str(path.relative_to(SKILLS))
        for path in sorted(SKILLS.rglob("*.md"))
        if "lines in the option description" in path.read_text(encoding="utf-8")
    ]
    assert not offenders, f"move the card to the question text of the picker: {offenders}"
