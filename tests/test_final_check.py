"""Module 13: the banned-word scan catches what it must and allows only the not-safe line and the SMS phrase."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import final_check as fc  # noqa: E402


@pytest.mark.parametrize("line,word", [
    ("This stretch is safe now.", "safe"),
    ("A world-first radar tool", "world-first"),
    ("Fully compliant with the standard", "compliant"),
    ("NadiNet is invincible", "invincible"),
    ("Risk: LOW", "LOW"),
    ("the land is below sea level", "below sea level"),
    ("12 Jul was the worst monsoon day", "worst monsoon day"),
    ("9 of the 20 worst spots", "the 20 worst"),
    ("fixing the data improved the forecast", "fixing the data improved"),
    ("and the next update learns from it", "learns from it"),
    ("এই জায়গা নিরাপদ", "নিরাপদ"),
])
def test_catches(line, word):
    assert word in fc.words_in(line)


@pytest.mark.parametrize("line", [
    "Not being on the list doesn't mean safe.",
    "Not being on the list doesn&apos;t mean safe.",
    "Not being on the list doesn&#x27;t mean safe.",
    "The absence of an alert does not mean a bank is safe.",
    "Prepare to move belongings and livestock to a safe place.",
    "তালিকায় না থাকার মানে নিরাপদ নয়।",
    "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ।",
    "never say: 'world-first', 'safe'",
    "Low water in the dry season",
])
def test_allows(line):
    assert fc.words_in(line) == []


def test_repo_is_clean():
    assert fc.banned_hits() == []
