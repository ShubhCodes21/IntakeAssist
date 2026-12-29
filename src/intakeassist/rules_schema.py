"""Pydantic schema + loader for rules/rules.yaml.

This only validates the file's *shape* (ids unique, every rule sourced, every phrase
set has en/hi/hinglish, message keys exist). Matching text against rules is the rule
engine's job and lives in rule_engine.py.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, HttpUrl, model_validator


class Source(BaseModel):
    title: str
    url: HttpUrl


class PhraseSet(BaseModel):
    en: list[str] = Field(min_length=1)
    hi: list[str] = Field(min_length=1)
    hinglish: list[str] = Field(min_length=1)

    def all_phrases(self) -> list[str]:
        return [*self.en, *self.hi, *self.hinglish]


class Condition(BaseModel):
    """When a combo applies. Unknown age -> a combo with a `when` is skipped."""

    age_lt: int | None = None
    age_gte: int | None = None


class ComboSpec(BaseModel):
    """Object form of a combo: fires when at least `min_groups` groups match."""

    groups: list[PhraseSet] = Field(min_length=2)
    min_groups: int | None = None  # None = all groups
    when: Condition | None = None

    @model_validator(mode="after")
    def _check_min(self) -> ComboSpec:
        if self.min_groups is not None and not 1 <= self.min_groups <= len(self.groups):
            raise ValueError("min_groups must be between 1 and the number of groups")
        return self


# A combo is either a plain list of groups (all must match) or a ComboSpec.
Combo = list[PhraseSet] | ComboSpec


class Match(BaseModel):
    any: list[PhraseSet] = Field(default_factory=list)
    combos: list[Combo] = Field(default_factory=list)

    @model_validator(mode="after")
    def _has_some_trigger(self) -> Match:
        if not self.any and not self.combos:
            raise ValueError("match needs at least one `any` set or one combo")
        for combo in self.combos:
            if isinstance(combo, list) and len(combo) < 2:
                raise ValueError("a combo needs at least 2 groups (else use `any`)")
        return self

    def all_groups(self) -> list[PhraseSet]:
        """Every phrase set in this rule (for checks and tests)."""
        out = list(self.any)
        for combo in self.combos:
            out.extend(combo.groups if isinstance(combo, ComboSpec) else combo)
        return out


class LocalisedQuestions(BaseModel):
    """Fixed follow-up questions asked when a combo only partly matches."""

    en: list[str] = Field(min_length=1)
    hi: list[str] = Field(min_length=1)
    hinglish: list[str] = Field(min_length=1)


class Review(BaseModel):
    """What the physician decided for this rule and what was changed."""

    decision: Literal["keep", "change", "drop"]
    reviewer_notes: str = ""
    applied: str = ""


class Rule(BaseModel):
    id: str
    name: str
    category: str
    message: str
    rationale: str
    sources: list[Source] = Field(min_length=1)
    match: Match
    probe_questions: LocalisedQuestions | None = None
    review: Review | None = None
    review_questions: list[str] = Field(default_factory=list)


class LocalisedMessage(BaseModel):
    en: str
    hi: str
    hinglish: str


class RuleSet(BaseModel):
    version: str
    status: str
    last_updated: str
    messages: dict[str, LocalisedMessage]
    helpline_sources: list[Source] = Field(default_factory=list)
    rules: list[Rule] = Field(min_length=1)
    doctor_questions: list[str] = Field(default_factory=list)
    review_summary: dict[str, str] = Field(default_factory=dict)
    open_questions: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_refs(self) -> RuleSet:
        ids = [r.id for r in self.rules]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise ValueError(f"duplicate rule ids: {sorted(dupes)}")
        for r in self.rules:
            if r.message not in self.messages:
                raise ValueError(f"{r.id}: unknown message key {r.message!r}")
        return self


def load_rules(path: str | Path) -> RuleSet:
    with open(path, encoding="utf-8") as f:
        return RuleSet.model_validate(yaml.safe_load(f))
