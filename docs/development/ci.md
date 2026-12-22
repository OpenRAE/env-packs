# Continuous integration

How this repository verifies a pull request, what blocks a merge, and how to
reproduce each check locally. The workflow files under `.github/workflows/` are
authoritative; this page explains their shape. The design rationale is
[ADR 0029](../decisions/adrs/0029-parallel-pr-feedback-with-a-complete-merge-gate.md).

## The check surface on a pull request

A PR into `dev` (or `main`) runs several **independent** GitHub Actions
workflows concurrently:

| Workflow | Checks | Blocks merge? |
| --- | --- | --- |
| `ci.yml` | `compile`, `tests`, `audit`, `content`, `licenses`, `docs`, **`verify`**, `sonar` | only **`verify`** |
| `codeql.yml` | `Analyze (python)` — SAST | branch-protection dependent |
| `fuzz.yml` | `Fuzz validate_pack` — bounded fuzzing of the untrusted-pack boundary | branch-protection dependent |
| `pr-title.yml` | `PR title guard` — Conventional Commit shape | branch-protection dependent |
| `gitguardian.yml` | `GitGuardian secret scan` — ggshield scan of each commit in the range | yes, on `dev` |

`scorecard.yml` publishes supply-chain posture from `main` and on a schedule; it
does not run on pull requests.

## Fast-feedback lanes (inside `ci.yml`)

`ci.yml` runs its mandatory work as **independent** jobs. A failure in one job
does not wait behind an unrelated stage, and the fastest actionable signal
arrives first:

- **`compile`** — `python -m compileall src tests`. No dependency install at all,
  so a syntax error fails in seconds. This is the earliest lane.
- **`tests`** — installs the hash-locked runtime + coverage + build closure, then
  runs the whole unit suite under coverage (`coverage run -m unittest discover -s
  tests`) and uploads `coverage.xml`. This job is the single **coverage
  authority**.
- **`audit`** — `pip-audit` over the installed runtime + build + audit-tool
  closure, with a bounded retry for the network-backed advisory service.
- **`content`** — the legacy external-catalog checks
  (`raes-pack-validate --repo .`, `raes-pack-release check --all`) plus explicit
  `raes-pack-validate --packs-root packs` and
  `raes-pack-release check --packs-root packs` for first-party packs hosted here.

- **`licenses`** — checks current kit and pack declarations, builds the wheel and sdist, and checks their runtime dependency licenses.
  It also tests the actual hash-locked runtime wheel set.
  This job has `contents: read` and no signing identity.
- **`docs`** — builds only `docs/public/` with warnings as errors and checks the publication boundary.
  It also gates changed Markdown with Vale and STE.

Because they no longer share a job, a broken test surfaces on the `tests` check
without waiting for the `pip-audit` network lookup, and vice versa.

## The full merge gate: `verify`

Branch protection requires exactly one status context: **`verify`**. It is not a
worker — it is a **fail-closed aggregate**. It `needs` every mandatory job,
runs even when one of them fails (`if: always()`), and is green **only when every
mandatory result is `success`**. A failed, cancelled, or unexpectedly skipped
mandatory job blocks the merge. So the complete pre-merge verification stays
mandatory even though the work now runs in parallel.

Adding a new mandatory check means adding its job to `verify`'s `needs` and to the
result check inside it. `tests/test_ci_topology.py` fails if the aggregate does
not include a mandatory job.

## The `dev` merge queue

A PR into `dev` merges through a GitHub merge queue
([ADR 0047](../decisions/adrs/0047-merge-dev-pull-requests-through-a-merge-queue.md)).
`main` has no merge queue.

- The `/implement` and `/quickfix` readiness step adds the PR to the queue. The
  maintainer adds each other PR.
- The queue makes a merge group from `dev`, the PRs in front of the PR, and the
  PR. A merge group can contain more than one PR.
- `ci.yml` and `gitguardian.yml` run on the `merge_group` event, so `verify`
  and `GitGuardian secret scan` report on each merge group. The queue
  squash-merges the group only when both pass.
- The GitGuardian App check does not report on a merge group, because a merge
  group commit has no pull request. The ggshield job produces the required
  context instead. It fails when `GITGUARDIAN_API_KEY` is not available.
- A failed check on a merge group removes the PR from the queue. The PR does not
  merge.
- The prose check diffs a merge group against the merge group base. That diff
  also contains the PRs in front of the PR.
- `sonar` runs on a merge group. It analyzes the queued pull request against
  `dev`. It fails when the merge group ref does not name a pull request that
  targets `dev`.
- `dev` does not use strict status checks, because the queue tests each PR
  against the latest `dev`. `main` keeps strict status checks.

A new required context on `dev` needs a producer with a `merge_group` trigger.
Without it, the context never reports on a merge group, and the queue stops.
`tests/test_ci_topology.py` and `tests/test_gitguardian_workflow.py` fail if
`ci.yml` or `gitguardian.yml` loses its `merge_group` trigger.

## Optional analysis: `sonar`

`sonar` is a secret-backed quality gate. It depends **only** on the `tests`
coverage producer, downloads that same-run `coverage.xml`, and runs the
SonarCloud scan — it does **not** re-run the suite. It runs on a push, on a
pull request from this repository, and on a merge group. On a merge group it
analyzes the queued pull request against `dev`. It does not run for fork and
Dependabot pull requests, which cannot see `SONAR_TOKEN`.

So it is **not**
part of the universally-required `verify` aggregate. The post-merge push to
`dev`/`main` scans the integrated code with full token access. The assigned
SonarCloud quality gate stays strict (`sonar.qualitygate.wait=true`).

## Shard ownership

The repository does **not shard** the unit suite. It is a single job (`tests`) that runs one
`unittest discover -s tests`, so every test executes exactly once per run. The
suite has 474 tests and takes about 14 seconds locally. Shards would add more
per-shard install and coverage fan-in overhead than they remove
([ADR 0029](../decisions/adrs/0029-parallel-pr-feedback-with-a-complete-merge-gate.md)).

If GitHub-hosted p95 evidence later justifies sharding, the scaling seam is a
single canonical test inventory. It assigns every test to exactly one
`(shard_index, shard_count)` pair. Before the coverage merge, a check must prove
that the shard manifests are disjoint and that their union is complete. Never
hand-maintain per-shard file lists.

## Reproduce a failing check locally

Each check maps to a command you can run from the repository root. These mirror
`.github/workflows/ci.yml` (and, for the local loop, `AGENTS.md`), which remain
the source of truth.

| Check | Reproduce locally |
| --- | --- |
| `compile` | `python -m compileall src tests` |
| `tests` | `python -m unittest discover -s tests` (add coverage: `coverage run -m unittest discover -s tests && coverage xml`) |
| `audit` | `python -m pip install -r requirements/pip-audit.txt && pip-audit` |
| `content` | `raes-pack-validate --repo .`, `raes-pack-release check --all`, then the equivalent explicit `--packs-root packs` gates |
| `licenses` | See [license checks](#license-checks). |
| `docs` | See the [documentation style guide](documentation-style-guide.md). |
| `sonar` | runs in CI only (needs `SONAR_TOKEN`); the coverage input is the `coverage.xml` from `tests` |
| `PR title guard` | `python tools/check_pr_title.py` (reads the PR title from the event) |
| `GitGuardian secret scan` | `ggshield secret scan commit-range "<base>..<head>"` with `GITGUARDIAN_API_KEY` set, after `pip install --require-hashes --no-deps -r requirements/ggshield.txt` |

## License checks

[ADR 0048](../decisions/adrs/0048-declare-component-licenses-and-check-them-before-release.md) separates the first-party content policy from the Python dependency policy.
Both checks are mandatory in `verify`, including on merge groups.
The `audit` job remains a separate vulnerability check.

Run the content policy from the repository root:

```sh
python tools/check_licenses.py content
```

The check examines the newest release of each first-party kit and each current pack.
It rejects missing, invalid, or `NOASSERTION` licenses and requires license evidence.
Correct copyleft and proprietary declarations pass.
The check compares pack rows with SDL `packages`, `software_components`, and spawn-template images.
Products in other SDL fields still need review.

For the distribution policy, use CPython 3.14 on Linux x86-64.
Install the hash-locked runtime and build tools as `ci.yml` specifies.
Set `license_dist` to an empty temporary output directory and `license_wheels` to an empty temporary wheel directory.

```sh
python -m build --no-isolation --outdir "$license_dist"
python -m pip download --require-hashes --no-deps --only-binary :all: \
  -r requirements/runtime.txt --dest "$license_wheels"
python tools/check_licenses.py distribution \
  --wheel "$license_dist"/*.whl --sdist "$license_dist"/*.tar.gz \
  --wheels "$license_wheels"
```

The check requires permissive licenses for the repository code and every locked runtime wheel.
It reads valid `License-Expression` metadata, then valid SPDX `License` metadata, then matching reviewed evidence.
`requirements/license-evidence.yaml` binds each record to a name, version, and wheel SHA-256.
A different wheel needs its own evidence; an unmatched record fails.

Review includes native code, `.libs` directories, nested archives, and embedded SBOMs.
For CycloneDX, the reader checks `metadata.component`, nested components, and top-level components.
The evidence records supply missing licenses and document native components.
They do not grant an exception to the permissive policy.
The checked platform does not establish evidence for other platforms.

`tools/distribution_sbom.py` creates the distribution SBOM from a clean environment without `pip`.
It installs only the locked runtime wheels and built package, with no index.
Separate tools run `pip check` and `cyclonedx-py environment` against that environment.
The generator requires the exact runtime component set and excludes build and SBOM tools.

The release workflow runs both license checks before tag creation.
Its read-only `build` job builds or recovers the files and passes a SHA-256 list through a job output.
The privileged `publish` job rejects missing, added, or changed files before tag mutation.
It publishes the checked files without a rebuild.
See the [release sequence and recovery design](component-license-design.md#release-sequence) for the complete sequence.

## Timing evidence

End-to-end GitHub Actions time, including queueing, measured from event creation
to job completion for a fixed cohort of non-cancelled pull-request `ci.yml` runs.
Median and nearest-rank p95. The cohort excludes push, schedule, and rerun populations.

**Before** — serial `verify`, then `sonar` re-installing and re-running the whole
suite for coverage.

- Workflow revision: `9af729dc05b07d9aa39577231deb906db3b2e07c` (the pre-change
  `ci.yml`, `sonar` gated by `needs: [verify]`)
- Sample window: 2026-07-28T02:26:20Z – 2026-07-28T17:09:32Z
- Sample count: 15 runs
- p95 method: nearest-rank

| Metric | Median | p95 |
| --- | --- | --- |
| event → `verify` complete (required check) | 42s | 47s |
| event → last check complete (`verify` + `sonar`) | 139s | 149s |

**After** — parallel mandatory jobs behind the `verify` aggregate, with coverage
produced once by `tests` and handed to `sonar`. Measured from this change's own
pull-request `ci.yml` runs.

- Workflow revision: `cf8d81fd300a6c1f6618b1e9d07e289a5bfbf78b` (the doc-only
  follow-up commits do not change `ci.yml`, so every run below exercises the
  same workflow)
- Sample window: 2026-07-28T18:54:22Z – 2026-07-28T19:01:39Z
- Sample count: 2 pull-request runs — the first with a **cold** pip cache, the
  second **warm**
- p95 method: nearest-rank

| Metric | Median | p95 |
| --- | --- | --- |
| event → `verify` complete (required check) | 55s | 55s |
| event → last check complete (`verify` + `sonar`) | 105s | 107s |

Per-run detail (event → job complete): cold run — `compile` 10s, `content` 33s,
`audit` 35s, `tests` 50s, `verify` 54s, `sonar` 107s; warm run — `compile` 12s,
`content` 26s, `audit` 26s, `tests` 51s, `verify` 55s, `sonar` 103s.

What the numbers show, honestly:

- **Total wall-clock** dropped from a 139s median to ~105s (~25%): `sonar`
  overlaps the mandatory jobs and no longer re-runs the suite.
- **First actionable feedback** is materially earlier — `compile` at ~10s and the
  independent `audit`/`content` checks by ~26–35s. Before, one serial job gave
  its first signal at the unit-test step, ~30s in.
- The required **`verify`** gate is modestly *slower* — ~54–55s across both the
  cold and warm runs, versus a 42s before median. The cause is structural, not
  the cache. `tests` now runs under coverage and uploads the artifact that feeds
  `sonar`, which makes it the aggregate's ~50s critical path. Pip caching mainly
  speeds `audit`/`content`, which are not on that path. This is the
  deliberate trade for producing coverage once (ADR 0029): a ~12s-slower required
  gate buys the total-wall-clock and first-feedback wins above. Moving coverage
  off `verify`'s critical path (a separate coverage producer for `sonar`) would
  recover it at the cost of running the suite twice, which ADR 0029 weighed and
  declined.
