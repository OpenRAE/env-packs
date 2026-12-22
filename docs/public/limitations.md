# What this is and is not

Read this before you build on the format, so its edges are clear up front.

## What this project does

- Defines the environment-pack layout, schemas, and template.
- Ships tools to scaffold a pack, validate one, and prepare a release.
- Validates a pack's start state through the installed RAES release.
- Publishes first-party infrastructure kits and major example packs.

## What it does not do

- **It is not the only catalog.** The first-party kits and major examples live
  here, while community and private catalogs can consume the same format and
  tooling from their own repositories.
- **It does not run a scenario.** Building and running a live environment belongs
  to RAES and the runtime. Pack validity establishes content checks, not a running range.
- **It does not define scenario meaning.** The SDL and its semantics are
  [RAES](https://github.com/OpenRAE/rae)'s. This project consumes them and adds
  nothing. If a scenario needs something the language lacks, the change belongs in RAES.

## Maturity

- **One maintainer.** This is a single-maintainer project. There is no support
  SLA and no separate review or enforcement team. See
  [SUPPORT](https://github.com/OpenRAE/env-packs/blob/main/SUPPORT.md).
- **RAES has a minimum version.** The project depends on `raes` at or above
  one minimum version. CI tests one locked RAES version. CI tests a newer RAES release only after that lock moves.
- **The contract still evolves.** The pack format has versions. Breaking changes are possible; see the
  [decision records](https://github.com/OpenRAE/env-packs/blob/main/docs/decisions/adrs/README.md).

## Component license limits

A component declaration describes the named product and the release examined for its license.
It does not describe every file in a container or virtual machine image.
If you redistribute an image, obtain the SBOM of that image.

The pack SBOM includes selected kit components and pack additions, including unknown and external components.
It does not resolve every external component's dependencies.
`NOASSERTION` and `LicenseRef-` need your own review before redistribution.
The tool calculates the permissive category from the pinned Blue Oak list; authors do not supply it.
A valid declaration or calculated category is not legal advice.
See [how to read component licenses](distribution.md#read-component-licenses).

## Next

- [What an environment pack is](concepts.md)
- [The pack reference](environment-packs.md)
