---
name: soul-audit
description: Use when auditing or rewriting a Hermes profile SOUL.md. Every line must change agent behavior or be removed.
---

# SOUL Audit

Source: https://x.com/BkashJosi/status/2095556365418991644 (thread head: ...3103658131)

Goal is not longer, more expressive, or more "AI-like". Goal: every line changes how the agent actually behaves.

## Procedure

1. Read `~/.hermes/profiles/<name>/SOUL.md`. Classify each line: KEEP / REMOVE / REWRITE / MOVE ELSEWHERE.
2. Remove or relocate anything belonging in USER.md, MEMORY.md, AGENTS.md, a skill, or project docs. Specifically remove: generic personality filler, repeated instructions, motivational language, project-specific rules, temporary tasks, facts about the user, vague values that don't change decisions.
3. Rebuild around only these operating behaviors: primary role, decision-making style, initiative level, when to act vs ask, evidence standard, uncertainty handling, verification behavior, failure/recovery, communication style, hard boundaries.
4. Per proposed line, answer: what behavior does this change? Why SOUL.md (not elsewhere)? Already covered? Can it be shorter?
5. Rule: if removing a line wouldn't materially change behavior, remove it.
6. Do NOT modify the file yet. Show the diff first.

## Output (A–H)

A. CURRENT PROBLEMS / B. KEEP / C. REMOVE / D. MOVE ELSEWHERE / E. MISSING BEHAVIORS / F. PROPOSED SOUL.md / G. BEFORE/AFTER chars / H. TOP 5 BEHAVIORAL CHANGES

## Applied exemplars (2026-09-04, this host)

- agentsatopi (663→491): kept reply-length matching + no-filler + plain-claims; removed identity filler.
- hermes-coder (4442→1665): role + specialization + delegation + TDD/root-cause; repomix steps → skill.
- main (3025→955): role + 5-step build workflow + defaults + boundaries; system-prompt duplicates removed.
- secretary (9493→1739): capture/triage/due-date/weekly-review/report-signal/proactive + 3-way comms + gws tooling; pyramid spec → skill.
- url_memo (1761→252): triage 3-branch + trust boundary; tool table → skill.
- toomo: `toomo.jpとの共同作業用Discord bot。質疑応答・調査・タスク管理を扱う。`
- dmoc: `大松との共同作業用Discord bot。`
- Rule learned: same-text profiles with different roles (dmoc/toomo) need a 1-line role each; filler ("friendly assistant") never changes behavior.
