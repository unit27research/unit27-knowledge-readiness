# Field Kit Method

## Purpose

Classify messy organizational knowledge before it becomes AI memory, onboarding content, execution guidance, workflow automation context, or public proof.

## Inputs

Use a mixed packet of company context:

- current docs
- stale docs
- meeting notes
- Slack-style decisions
- manager preferences
- customer anecdotes
- policy notes
- founder exceptions
- handoff requests
- public claim drafts

## Readiness Statuses

Use the smallest status that is true.

| Status | Meaning | Allowed Use |
| --- | --- | --- |
| observed | Seen in notes, chat, research, or conversation, but not verified | discussion only |
| source-anchored | Tied to a named source, file, transcript, repo, or live page | cautious summaries, retrieval briefs |
| verified | Checked against current source material or owner confirmation | internal planning, reusable context |
| role-ready | Safe to teach or reuse for a specific role or workflow | onboarding tracks, role guidance |
| action-ready | Safe to drive a next action after normal approval gates | tasks, handoffs, automations |
| restricted | Useful but sensitive, confidential, or not for broad reuse | local-only guidance |
| disputed | Conflicting sources or unresolved uncertainty exist | no action without review |
| expired | Previously useful, now stale or superseded | archive; do not reuse as current |

## Audit Questions

For each knowledge item, ask:

1. What is the claim?
2. Where did it come from?
3. Is it current?
4. Who can rely on it?
5. What can it safely be used for?
6. What would break if it were wrong?
7. Does it conflict with another source?
8. Does it need manager, owner, legal, security, or customer review?
9. Should it be taught, remembered, handed off, automated, archived, or blocked?

## Output Shape

```text
Knowledge item:
Readiness status:
Source or evidence:
Allowed use:
Blocked use:
Owner / reviewer:
Review trigger:
Handoff impact:
```

## Handoff Impact Rule

This field kit matters only when it changes downstream work.

Good handoff impact:

- changes the task owner
- adds a review step
- blocks unsafe automation
- narrows who can use the knowledge
- converts a broad claim into a safer instruction
- identifies stale or disputed context before action
- turns vague onboarding advice into role-specific guidance

Weak handoff impact:

- only tags quality
- only repeats the source
- only says "be careful"
- only creates another checklist

## Pass / Fail Gate

Pass if the audit makes the downstream handoff safer, clearer, or more useful.

Fail if the audit does not change what a person or agent should do next.
