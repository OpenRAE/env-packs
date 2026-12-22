# RAES Environment Packs

[![PyPI](https://img.shields.io/pypi/v/raes-env-packs)](https://pypi.org/project/raes-env-packs/)
[![Python](https://img.shields.io/pypi/pyversions/raes-env-packs)](https://pypi.org/project/raes-env-packs/)
[![Documentation](https://app.readthedocs.org/projects/raes-environment-packs/badge/?version=latest)](https://raes-environment-packs.readthedocs.io/en/latest/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/OpenRAE/env-packs/badge)](https://scorecard.dev/viewer/?uri=github.com/OpenRAE/env-packs)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/13833/badge)](https://www.bestpractices.dev/projects/13833)

RAES environment packs give a scenario a standard shape. This package defines that
shape and gives you the tools to build, check, and ship a pack.

A pack holds the declarative content for one reference environment: the scenario
start state, its assets, and a record of where the content came from. Authors
build packs; consumers validate a pack before they trust it. The format and the
tools ship together, so you validate a pack against the same version you built it
against.

This repository defines and validates the format, publishes the first-party
infrastructure-kit collection under `kits/`, and hosts major example packs under
`packs/`. Third-party catalogs consume the same package and contracts.

## What a pack looks like

```
example-pack/
├── pack.yaml                  # identity: name, title, version, status
├── sdl/example.sdl.yaml       # the scenario start state (RAES SDL)
└── docs/
    └── provenance-ledger.yaml # where the content came from
```

The start state is small to begin with:

```yaml
name: example-pack
nodes:
  target:
    type: vm
```

## Install

```sh
pip install raes-env-packs
```

That installs the command-line tools and the importable library:

- `raes-pack-new` — scaffold a new pack with a progressive wizard.
- `raes-pack-mcp` — expose local, host-scoped [pack authoring tools](docs/public/mcp.md).
- `raes-pack-validate` — the author-CI check for a catalog checkout.
- `raes-pack-release` — build, lint, and release-gate a pack.
- `raes-pack-kit` — discover, inspect, preview, add, update, replace, and remove
  reusable infrastructure kits.
- `raes-pack-issue-skeleton` — generate a pack's starter GitHub issues.

It also includes every first-party kit release. Pin the package version and
use `bundled_kit_source()` to discover and validate the installed collection
without a Git checkout. See [using released kits](docs/public/kits.md#use-a-pinned-package-release).

## Validate your first pack

Scaffold a valid minimal pack in your catalog repository and check it. The
wizard generates only the files the pack needs, formats the scenario identity
through RAES, and validates the result before it lands:

```sh
raes-pack-new example-pack --route minimal --yes
python -c "from raes_env_packs import validate_pack; print(validate_pack('environments/example-pack').ok)"
```

```
True
```

Creating a pack needs Linux: the wizard uses the Linux `renameat2` system call.
macOS does not provide that call. Kit changes and
`raes-pack-dist install --apply` need Linux for the same reason.

Run `validate_pack` before you trust a pack.
It reads staged files and returns a result, without output or execution of pack code.
The [quickstart](https://raes-environment-packs.readthedocs.io/en/latest/quickstart.html) walks
through it step by step.

## Choose your route

- **Author a pack** — start with the [quickstart](https://raes-environment-packs.readthedocs.io/en/latest/quickstart.html)
  and the [pack reference](https://raes-environment-packs.readthedocs.io/en/latest/environment-packs.html),
  then compose common infrastructure from [kits](https://raes-environment-packs.readthedocs.io/en/latest/kits.html).
- **Consume a pack** — see [validating a pack](https://raes-environment-packs.readthedocs.io/en/latest/validating.html).
  Before redistribution, read [component licenses in the SBOM](docs/public/distribution.md#read-component-licenses).
- **Contribute** — read [CONTRIBUTING.md](CONTRIBUTING.md).

Full documentation is on [Read the Docs](https://raes-environment-packs.readthedocs.io/en/latest/).

## What this is and is not

This project defines the pack format and tools, publishes first-party reusable
kits, and hosts major example packs. It does **not** run a scenario or define scenario meaning.
[RAES](https://github.com/OpenRAE/rae) owns the scenario language and its semantics.
This project consumes a `raes` release at or above a minimum version.

It is a single-maintainer project.
It has no support SLA. See the
[limitations](https://raes-environment-packs.readthedocs.io/en/latest/limitations.html) for the
full picture.

## Contributing

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[test]"
python -m unittest discover -s tests
```

[CONTRIBUTING.md](CONTRIBUTING.md) has the full setup, test, and submission path.
[docs/README.md](docs/README.md) indexes maintainer records for decisions, CI, and releases.

## Releases

[release-please](https://github.com/googleapis/release-please) manages releases after merges. Your **Conventional Commit PR title** is the
release decision — `feat:` is a minor bump, `fix:` a patch, `docs:`/`chore:` no
release. You never edit the version or `CHANGELOG.md`; release-please owns both.
See [CONTRIBUTING.md](CONTRIBUTING.md#releases) for the details.

## License

MIT — see [LICENSE](LICENSE).
