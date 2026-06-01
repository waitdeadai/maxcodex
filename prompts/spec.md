---
description: Write a SPEC with blind-checkable acceptance conditions before coding.
---
# spec

Turn the request into a SPEC before writing code: numbered **acceptance conditions**, each with a
verifyHint a blind reviewer could check — a command that exits 0, a file path that must exist, a
named test that must pass. No implementation yet. If the goal is ambiguous or the action is
irreversible, ask first. Keep scope minimal: the smallest change that satisfies the conditions.
