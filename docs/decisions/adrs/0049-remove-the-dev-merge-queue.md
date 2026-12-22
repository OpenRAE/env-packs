# ADR 0049 — Remove the dev merge queue

- Status: Accepted
- Date: 2026-12-22
- Supersedes: [ADR 0047](0047-merge-dev-pull-requests-through-a-merge-queue.md)
- Restores: the human-merge rule of [ADR 0020](0020-no-auto-merge.md) for `dev`

## Context

ADR 0047 made each pull request into `dev` merge through a GitHub merge queue.
The maintainer does not want merge queues in this repository.

The queue also squash-merges every pull request.
The main to dev back-merge needs a merge commit, so it needed a bypass of the queue.

## Decision

- This repository has no merge queue. The `merge-queue-dev` ruleset no longer exists.
- A person merges each pull request into `dev`.
- `dev` uses strict status checks, as `main` does.
  A pull request merges only when its branch contains the latest `dev`.
- No workflow runs on the `merge_group` event.
- The ggshield job in `gitguardian.yml` stays and runs on pull requests into `dev` and `main`.

## Consequences

- The maintainer can merge the main to dev back-merge with a merge commit, without a bypass of a queue.
- Each merge into `dev` makes the other open pull requests out of date.
  Each of them needs an update and a new CI run before it merges.
- The strict setting and the rulesets are repository configuration. No test in this repository reads them.
