"""Checks on the shape of rules.yaml (not on matching; the rule engine has its own tests)."""

from pathlib import Path

import pytest

from intakeassist.rules_schema import load_rules

RULES = Path(__file__).resolve().parents[1] / "rules" / "rules.yaml"


@pytest.fixture(scope="module")
def ruleset():
    return load_rules(RULES)


def test_loads_and_has_12_rules(ruleset):
    assert len(ruleset.rules) == 12


def test_every_rule_has_https_source(ruleset):
    for r in ruleset.rules:
        assert r.sources, r.id
        assert all(s.url.scheme == "https" for s in r.sources), r.id


def test_messages_in_all_three_languages(ruleset):
    for key, msg in ruleset.messages.items():
        assert msg.en.strip() and msg.hi.strip() and msg.hinglish.strip(), key
        assert "112" in msg.en, key


def test_hindi_lists_are_devanagari(ruleset):
    for r in ruleset.rules:
        for s in r.match.all_groups():
            for phrase in s.hi:
                assert any("ऀ" <= ch <= "ॿ" for ch in phrase), (r.id, phrase)


def test_no_phrase_is_blank(ruleset):
    for r in ruleset.rules:
        for s in r.match.all_groups():
            assert all(p.strip() for p in s.all_phrases()), r.id


def test_emergency_message_names_108(ruleset):
    for lang in ("en", "hi", "hinglish"):
        assert "108" in getattr(ruleset.messages["emergency"], lang)


def test_every_rule_has_a_review(ruleset):
    assert all(r.review is not None for r in ruleset.rules)


def test_reviewer_exclusions(ruleset):
    rules = {r.id: r for r in ruleset.rules}

    def phrases(rule):
        return {p.lower() for s in rule.match.all_groups() for p in s.all_phrases()}

    assert "choking" not in phrases(rules["RF03_SEVERE_BREATHLESSNESS"])
    assert not any("phat" in p for p in phrases(rules["RF07_SUBARACHNOID_HAEMORRHAGE"]))
    assert not rules["RF01_CARDIAC_CHEST_PAIN"].match.any  # chest pain never fires alone
    assert rules["RF01_CARDIAC_CHEST_PAIN"].probe_questions is not None


def test_meningitis_children_two_of_three(ruleset):
    from intakeassist.rules_schema import ComboSpec

    rf06 = next(r for r in ruleset.rules if r.id == "RF06_MENINGITIS")
    plain = [c for c in rf06.match.combos if isinstance(c, list)]
    child = [c for c in rf06.match.combos if isinstance(c, ComboSpec)]
    assert len(plain) == 1 and len(plain[0]) == 3  # adults: all three
    assert len(child) == 1 and child[0].min_groups == 2 and child[0].when.age_lt == 12
    # doctor's-exam question is a follow-up, not a trigger
    assert not any("doctor" in p.lower() for g in rf06.match.all_groups() for p in g.en)
    assert "doctor" in rf06.probe_questions.en[0].lower()


def test_open_questions_resolved(ruleset):
    assert ruleset.open_questions == []
