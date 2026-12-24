# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

PRs do **not** edit this file directly. Add a fragment under
[`changelog.d/`](changelog.d/) instead; `towncrier build` collates fragments into
this file at release-prep. See [`changelog.d/README.md`](changelog.d/README.md).

<!-- towncrier release notes start -->

## [8.0.1](https://github.com/OpenRAE/env-packs/compare/v8.0.0...v8.0.1) (2026-12-24)


### Documentation

* correct the changes that an update plan shows ([f2effc6](https://github.com/OpenRAE/env-packs/commit/f2effc6895b1cd25c7a076c81d406042e40ef1a0))
* correct the changes that an update plan shows ([a9bbed8](https://github.com/OpenRAE/env-packs/commit/a9bbed8614502e8f9d15bc85d65614f69263457d))
* explain signature verification before the install example ([acb64a2](https://github.com/OpenRAE/env-packs/commit/acb64a2b9ff31e9a0faf44935af43846f810181f))
* explain signature verification before the install example ([776d60a](https://github.com/OpenRAE/env-packs/commit/776d60a7d5d84cb45dac83cbb85ff89384b94775))

## [8.0.0](https://github.com/OpenRAE/env-packs/compare/v7.3.0...v8.0.0) (2026-12-22)


### ⚠ BREAKING CHANGES

* declare component licenses and remove the application-api-service kit

### Features

* declare component licenses and remove the application-api-service kit ([721e304](https://github.com/OpenRAE/env-packs/commit/721e304895f741f7f3ba6423f6937407385980d0))


### Bug Fixes

* apply the same SBOM size limits at publication and verification ([d5d60df](https://github.com/OpenRAE/env-packs/commit/d5d60df521ae25367318592d3fc84d60cdb2e564))
* **deps:** accept raes 0.15.0 and later after the version reset ([#712](https://github.com/OpenRAE/env-packs/issues/712)) ([c26f559](https://github.com/OpenRAE/env-packs/commit/c26f5591286704cd934639625e738693d36056e8))
* **deps:** bump anyio from 4.15.1 to 4.16.0 ([#671](https://github.com/OpenRAE/env-packs/issues/671)) ([1a94a0d](https://github.com/OpenRAE/env-packs/commit/1a94a0d21ca78f48b1eaa7e8d60ddab6caf8a37a))
* **deps:** upgrade semver and filelock, and configure model routing ([#711](https://github.com/OpenRAE/env-packs/issues/711)) ([f3a99b2](https://github.com/OpenRAE/env-packs/commit/f3a99b273efc5ad83b173380951b559a007a1f67))
* **deps:** upgrade soupsieve and opentelemetry-api ([#689](https://github.com/OpenRAE/env-packs/issues/689)) ([46c925d](https://github.com/OpenRAE/env-packs/commit/46c925d7e209582676a9215eecb5b3fb66c21278))
* sync pack versions to 7.3.1 ([751181e](https://github.com/OpenRAE/env-packs/commit/751181e8d377528d5b5fc3280ab36aaf09569162))
* sync pack versions to 7.3.1 ([141a810](https://github.com/OpenRAE/env-packs/commit/141a810ba95db75b884418eea3b50fd836182e85))
* write pack versions at package build ([#720](https://github.com/OpenRAE/env-packs/issues/720)) ([32a0cbc](https://github.com/OpenRAE/env-packs/commit/32a0cbccec716a7571253c78f60df05fb4b22f71))

## [7.3.0](https://github.com/OpenRAE/env-packs/compare/v7.2.4...v7.3.0) (2026-11-07)


### Features

* declare TechVault MCP application connections ([#667](https://github.com/OpenRAE/env-packs/issues/667)) ([c1cfcd6](https://github.com/OpenRAE/env-packs/commit/c1cfcd65efa71f78c46ab2b3b19e40f38bbe1918))


### Documentation

* adopt Diataxis and local STE checks ([7bc2ec6](https://github.com/OpenRAE/env-packs/commit/7bc2ec6b78c684e4fae2d1ab4e63124632122370))
* apply Diataxis to kit and pack documentation ([#666](https://github.com/OpenRAE/env-packs/issues/666)) ([08ddb97](https://github.com/OpenRAE/env-packs/commit/08ddb9708cb7935e999f4bdbea64455e6062c8b0))
* clarify kit and pack documentation ([08ddb97](https://github.com/OpenRAE/env-packs/commit/08ddb9708cb7935e999f4bdbea64455e6062c8b0))

## [7.2.4](https://github.com/OpenRAE/env-packs/compare/v7.2.3...v7.2.4) (2026-11-06)


### Bug Fixes

* remove chain_of_custody integrity from TechVault packs ([#652](https://github.com/OpenRAE/env-packs/issues/652)) ([e3e338d](https://github.com/OpenRAE/env-packs/commit/e3e338d4a57991b75da0e6879ac7a165d3a39d6c))

## [7.2.3](https://github.com/OpenRAE/env-packs/compare/v7.2.2...v7.2.3) (2026-11-06)


### Bug Fixes

* **deps:** require RAES 10.8.0 ([#642](https://github.com/OpenRAE/env-packs/issues/642)) ([040d3d0](https://github.com/OpenRAE/env-packs/commit/040d3d0cb87518b64f73388800a06616a40d041b))
* **deps:** require RAES 11.0.0 ([#647](https://github.com/OpenRAE/env-packs/issues/647)) ([1c90547](https://github.com/OpenRAE/env-packs/commit/1c90547e3ee98d1ad73aee0105623379db584561))

## [7.2.2](https://github.com/OpenRAE/env-packs/compare/v7.2.1...v7.2.2) (2026-11-02)


### Bug Fixes

* correct portal route authentication declarations ([#629](https://github.com/OpenRAE/env-packs/issues/629)) ([394cbd0](https://github.com/OpenRAE/env-packs/commit/394cbd00d0df16febfb0a7a088f182c3e89e6b7b))
* **deps:** restore RAES 10.6 floor and reconcile promotion history ([#633](https://github.com/OpenRAE/env-packs/issues/633)) ([19bc250](https://github.com/OpenRAE/env-packs/commit/19bc25007df0d873e2dcac440e427b433c3c353d))
* **deps:** restore the RAES minimum version at 10.6.0 ([19f57f5](https://github.com/OpenRAE/env-packs/commit/19f57f5d4a16c96d38ab3c16300822237ab0908e))

## [7.2.1](https://github.com/OpenRAE/env-packs/compare/v7.2.0...v7.2.1) (2026-11-02)


### Bug Fixes

* adopt RAES 10.4 and declare provable TechVault setting provenance ([#607](https://github.com/OpenRAE/env-packs/issues/607)) ([b7f2f31](https://github.com/OpenRAE/env-packs/commit/b7f2f319c984de256cf2822ac278f6c31b445121))
* pin RAES 10.5.0 exactly ([#624](https://github.com/OpenRAE/env-packs/issues/624)) ([df0e8c4](https://github.com/OpenRAE/env-packs/commit/df0e8c483044a7e5a10b0e241f8938b9ecd61c07)), closes [#623](https://github.com/OpenRAE/env-packs/issues/623)
* require RAES 10.5 and declare the TechVault syslog source as a socket ([#622](https://github.com/OpenRAE/env-packs/issues/622)) ([1e5b842](https://github.com/OpenRAE/env-packs/commit/1e5b842c41a1993cefa02fa9d187abbef7f3f9cd)), closes [#604](https://github.com/OpenRAE/env-packs/issues/604)


### Documentation

* remove the false pre-1.0 breaking-change rule from the release docs ([#613](https://github.com/OpenRAE/env-packs/issues/613)) ([079de83](https://github.com/OpenRAE/env-packs/commit/079de83b26657c12bd03d636b8cf10a05521dcde))

## [7.2.0](https://github.com/OpenRAE/env-packs/compare/v7.1.0...v7.2.0) (2026-11-01)


### Features

* **packs:** declare red and blue tool action contracts in the participant study ([#598](https://github.com/OpenRAE/env-packs/issues/598)) ([bcd0745](https://github.com/OpenRAE/env-packs/commit/bcd0745cf5031cc32ec9aee0c7b80d2dabba65af)), closes [#597](https://github.com/OpenRAE/env-packs/issues/597)


### Bug Fixes

* admit pinned local imports in the public consumer check ([#550](https://github.com/OpenRAE/env-packs/issues/550)) ([4529679](https://github.com/OpenRAE/env-packs/commit/45296794fc2dff9a79229db32e5e644f80cc6745))

## [7.1.0](https://github.com/OpenRAE/env-packs/compare/v7.0.0...v7.1.0) (2026-10-31)


### Features

* **kits:** add reusable Owlbear protected-target kit ([#546](https://github.com/OpenRAE/env-packs/issues/546)) ([a5a423b](https://github.com/OpenRAE/env-packs/commit/a5a423bed99215b639ae10a0465ce238f3d35226))


### Bug Fixes

* install the package before the pack version sync and gate publication on pack versions ([#545](https://github.com/OpenRAE/env-packs/issues/545)) ([4589b28](https://github.com/OpenRAE/env-packs/commit/4589b28a697a3cf9d60539499a172c9803bf88f9))


### Documentation

* **kits:** document Owlbear composition and adapter boundary ([975bd78](https://github.com/OpenRAE/env-packs/commit/975bd78b32f78b4e7aac4892adafb13fe24da50a))
* **kits:** document Owlbear composition and runtime boundary ([#547](https://github.com/OpenRAE/env-packs/issues/547)) ([975bd78](https://github.com/OpenRAE/env-packs/commit/975bd78b32f78b4e7aac4892adafb13fe24da50a))

## [7.0.0](https://github.com/OpenRAE/env-packs/compare/v6.5.1...v7.0.0) (2026-10-31)


### ⚠ BREAKING CHANGES

* remove TheHive and Cortex from the packs and kits ([#538](https://github.com/OpenRAE/env-packs/issues/538))

### Bug Fixes

* remove TheHive and Cortex from the packs and kits ([#538](https://github.com/OpenRAE/env-packs/issues/538)) ([f9a2a8b](https://github.com/OpenRAE/env-packs/commit/f9a2a8bfd6752a28029e05cec29dca55e2902d61))

## [6.5.1](https://github.com/OpenRAE/env-packs/compare/v6.5.0...v6.5.1) (2026-10-30)


### Bug Fixes

* **deps:** support RAES 10 and dependent-declaration variation targets ([#532](https://github.com/OpenRAE/env-packs/issues/532)) ([429ea09](https://github.com/OpenRAE/env-packs/commit/429ea092bb3c125aaa132c1802234f027899de47))

## [6.5.0](https://github.com/OpenRAE/env-packs/compare/v6.4.2...v6.5.0) (2026-10-29)


### Features

* validate and release pack experiment artifact sets ([#527](https://github.com/OpenRAE/env-packs/issues/527)) ([4688118](https://github.com/OpenRAE/env-packs/commit/4688118f816e25fbfaf5c3016924d31a2f4dd62c))

## [6.4.2](https://github.com/OpenRAE/env-packs/compare/v6.4.1...v6.4.2) (2026-10-28)


### Bug Fixes

* **deps:** update RAES to 9.1.0 ([#520](https://github.com/OpenRAE/env-packs/issues/520)) ([b4da008](https://github.com/OpenRAE/env-packs/commit/b4da008fb9994b26dd682c8b45d080f793c789f8))

## [6.4.1](https://github.com/OpenRAE/env-packs/compare/v6.4.0...v6.4.1) (2026-10-27)


### Bug Fixes

* **deps:** support released RAES 8.1.0 ([#515](https://github.com/OpenRAE/env-packs/issues/515)) ([f481554](https://github.com/OpenRAE/env-packs/commit/f4815541326ad8cca3789741712279d70f3bd90c))

## [6.4.0](https://github.com/OpenRAE/env-packs/compare/v6.3.4...v6.4.0) (2026-10-27)


### Features

* add actionable kit seed data and topology ([#507](https://github.com/OpenRAE/env-packs/issues/507)) ([4a4d5ae](https://github.com/OpenRAE/env-packs/commit/4a4d5ae6b7dd47f688c7d0dd5cd2460a52bd7785))
* ship first-party kits in package distributions ([#508](https://github.com/OpenRAE/env-packs/issues/508)) ([ce69008](https://github.com/OpenRAE/env-packs/commit/ce690082510d379972dfde994546e162bb980d9d))


### Bug Fixes

* bump RAES dependency to 8.0.0 ([#510](https://github.com/OpenRAE/env-packs/issues/510)) ([5c2a261](https://github.com/OpenRAE/env-packs/commit/5c2a2619e49e3b3c41db77a2fb0aea96f66ec91f))
* correct AI Escape MongoDB secret hint ([#506](https://github.com/OpenRAE/env-packs/issues/506)) ([92b422e](https://github.com/OpenRAE/env-packs/commit/92b422eada92be01f96dcead705ac596ea26e6b9))
* point README documentation links at the live Read the Docs project ([#503](https://github.com/OpenRAE/env-packs/issues/503)) ([b78c786](https://github.com/OpenRAE/env-packs/commit/b78c7861d9b555570ca5602c3143019388f83584))
* streamline sandbox participant entry ([#505](https://github.com/OpenRAE/env-packs/issues/505)) ([865bc65](https://github.com/OpenRAE/env-packs/commit/865bc6549b7bdb74e4c740207be956bde5403554))

## [6.3.4](https://github.com/OpenRAE/env-packs/compare/v6.3.3...v6.3.4) (2026-10-24)


### Bug Fixes

* **deps:** bump pycparser from 3.0 to 3.11 ([#485](https://github.com/OpenRAE/env-packs/issues/485)) ([64e0b04](https://github.com/OpenRAE/env-packs/commit/64e0b048439293340c228c4281ba9daae26e7600))
* **deps:** bump starlette from 1.7.0 to 1.8.0 ([#483](https://github.com/OpenRAE/env-packs/issues/483)) ([901e626](https://github.com/OpenRAE/env-packs/commit/901e626bb83336c4b867e056d80bccb90e9ae6d2))
* **deps:** bump truststore from 0.10.4 to 0.10.5 ([#486](https://github.com/OpenRAE/env-packs/issues/486)) ([1940048](https://github.com/OpenRAE/env-packs/commit/1940048cf56644a7f5a4e92d693b18a95216e0c1))
* **techvault:** declare MISP 2.5.50 for the php2shell PHP fix and release both packs as 0.1.3 ([#492](https://github.com/OpenRAE/env-packs/issues/492)) ([8925b09](https://github.com/OpenRAE/env-packs/commit/8925b09dbd2c3f1ead8dad00b38ce6198d45cd69))

## [6.3.3](https://github.com/OpenRAE/env-packs/compare/v6.3.2...v6.3.3) (2026-10-17)


### Bug Fixes

* pin RAES 7.0.0 and require clean kit planning ([#479](https://github.com/OpenRAE/env-packs/issues/479)) ([10e77a1](https://github.com/OpenRAE/env-packs/commit/10e77a1256fe37e1dd9bdf4e5d2b069a42da35d7))

## [6.3.2](https://github.com/OpenRAE/env-packs/compare/v6.3.1...v6.3.2) (2026-10-16)


### Bug Fixes

* **ci:** rehearse the pack directory named by the pack distribution workflow's pack input ([#467](https://github.com/OpenRAE/env-packs/issues/467)) ([5c585f7](https://github.com/OpenRAE/env-packs/commit/5c585f7768e2e47c19c8acf1406d228ce7ff9dee)), closes [#451](https://github.com/OpenRAE/env-packs/issues/451)
* **kits:** derive SMTP/IMAP mailbox addresses from mail_domain in a 1.2.0 release ([#474](https://github.com/OpenRAE/env-packs/issues/474)) ([7344730](https://github.com/OpenRAE/env-packs/commit/734473097dac17ed8c426aba4a4159ba67b47957))
* **packs:** rebind the AI Escape Lab artifact manifest and byte-bind every hosted pack in CI ([#473](https://github.com/OpenRAE/env-packs/issues/473)) ([11bc9fe](https://github.com/OpenRAE/env-packs/commit/11bc9fe497ab2a39b0671e1852b336a67d19b4c7))
* re-bind the AI Escape Lab associated-artifact manifest and byte-bind every hosted pack in CI ([#471](https://github.com/OpenRAE/env-packs/issues/471)) ([62a8aac](https://github.com/OpenRAE/env-packs/commit/62a8aacc3bf4e8bfe8d95aa211879d17bf11076f))
* **release:** report a compatibility or bundles manifest that is not a mapping instead of crashing raes-pack-release ([#469](https://github.com/OpenRAE/env-packs/issues/469)) ([c6eeb7b](https://github.com/OpenRAE/env-packs/commit/c6eeb7b1c01498fe2b4cd09a5f9631d1d40822bd))
* **release:** report a delivery_bundles, runtime_profiles or bundles value that is not a list instead of crashing raes-pack-release ([#472](https://github.com/OpenRAE/env-packs/issues/472)) ([8af70dd](https://github.com/OpenRAE/env-packs/commit/8af70dd086ec73b873bb260ac9a93b71cb9e21cd))
* **release:** report a pack.yaml that is not a mapping instead of crashing raes-pack-release ([#450](https://github.com/OpenRAE/env-packs/issues/450)) ([5b1b859](https://github.com/OpenRAE/env-packs/commit/5b1b859342c752c21fba28d0edb7db7738ea0434))

## [6.3.1](https://github.com/OpenRAE/env-packs/compare/v6.3.0...v6.3.1) (2026-10-14)


### Bug Fixes

* **ci:** derive the distribution rehearsal's release paths from the pack version ([#453](https://github.com/OpenRAE/env-packs/issues/453)) ([812b8ef](https://github.com/OpenRAE/env-packs/commit/812b8ef37520b2fb3cce02bac0d1f5a26f7ae4b4)), closes [#452](https://github.com/OpenRAE/env-packs/issues/452)
* correct techvault MISP sync API key fixtures ([#461](https://github.com/OpenRAE/env-packs/issues/461)) ([eb64eef](https://github.com/OpenRAE/env-packs/commit/eb64eefca4f984e2dba8df4102167893d0e98178))
* **release:** report a pack.yaml contents or profile_bundles value that is not a mapping instead of crashing lint ([#456](https://github.com/OpenRAE/env-packs/issues/456)) ([9a5c065](https://github.com/OpenRAE/env-packs/commit/9a5c06558c168e4cc062b8db69175a78651cc629))

## [6.3.0](https://github.com/OpenRAE/env-packs/compare/v6.2.1...v6.3.0) (2026-10-13)


### Features

* add AI Escape Lab environment pack ([#423](https://github.com/OpenRAE/env-packs/issues/423)) ([56da2a3](https://github.com/OpenRAE/env-packs/commit/56da2a3083950674a0d6bcda6ead6cc585de6b5a))


### Bug Fixes

* **catalog:** report a malformed sources manifest or a non-string pack name instead of a traceback ([#449](https://github.com/OpenRAE/env-packs/issues/449)) ([1d8adfb](https://github.com/OpenRAE/env-packs/commit/1d8adfb948388a3f92e06e22696b9cfbd92c96d3))
* declare techvault SOC credential fixtures ([#454](https://github.com/OpenRAE/env-packs/issues/454)) ([57f62f1](https://github.com/OpenRAE/env-packs/commit/57f62f16ee1d3fa8b4486329115b75b051f43bc3))
* improve AI Escape participant guidance ([#431](https://github.com/OpenRAE/env-packs/issues/431)) ([e2ac9cd](https://github.com/OpenRAE/env-packs/commit/e2ac9cd95c92d7c06e87c6cd3fdf1901b6d8b6d2))
* **kits:** release four kits with an open compute substrate ([#433](https://github.com/OpenRAE/env-packs/issues/433)) ([dca0f3f](https://github.com/OpenRAE/env-packs/commit/dca0f3f7a9b697fa932e5f686eaf186ba35852bd))
* **kits:** release the Linux kits with an open compute substrate ([#434](https://github.com/OpenRAE/env-packs/issues/434)) ([6b9ffb3](https://github.com/OpenRAE/env-packs/commit/6b9ffb3be399b5b224305702624e5734f7ad5173)), closes [#413](https://github.com/OpenRAE/env-packs/issues/413)
* qualify AI Escape Lab golden image ([#427](https://github.com/OpenRAE/env-packs/issues/427)) ([f9d268c](https://github.com/OpenRAE/env-packs/commit/f9d268c34a18b8e01710eb631ebbb26624c5ca98))
* **techvault:** align integration endpoint TLS contracts ([#425](https://github.com/OpenRAE/env-packs/issues/425)) ([9ce449d](https://github.com/OpenRAE/env-packs/commit/9ce449d9e4d01d65f5ac0eac502e8b218bca5470))
* **techvault:** repair packaged rule MCP sources ([#432](https://github.com/OpenRAE/env-packs/issues/432)) ([107281d](https://github.com/OpenRAE/env-packs/commit/107281d4a383b7539f89e24bf03dbfe0e81c3d94))
* **wizard:** say that publishing a pack needs linux renameat2 instead of could not publish pack ([#445](https://github.com/OpenRAE/env-packs/issues/445)) ([fad8717](https://github.com/OpenRAE/env-packs/commit/fad8717eeed03ea282bce5ffbb27084f4164fcd2))


### Documentation

* remove downstream catalog references ([#441](https://github.com/OpenRAE/env-packs/issues/441)) ([132318f](https://github.com/OpenRAE/env-packs/commit/132318f9e17a6b869e649a73862ccaaa2af9e5bf))

## [6.2.1](https://github.com/OpenRAE/env-packs/compare/v6.2.0...v6.2.1) (2026-10-06)


### Bug Fixes

* chain TechVault Suricata Wazuh rules off built-in parents ([#418](https://github.com/OpenRAE/env-packs/issues/418)) ([e40555d](https://github.com/OpenRAE/env-packs/commit/e40555d805908d93423bd9d02b4eb3e02a971ae8))

## [6.2.0](https://github.com/OpenRAE/env-packs/compare/v6.1.0...v6.2.0) (2026-10-03)


### Features

* add missing infrastructure kits ([#383](https://github.com/OpenRAE/env-packs/issues/383)) ([fc07c71](https://github.com/OpenRAE/env-packs/commit/fc07c71a0ac8c94b45611a9d54da34067536b9cf))
* add TechVault participant study pack ([#394](https://github.com/OpenRAE/env-packs/issues/394)) ([acf2d47](https://github.com/OpenRAE/env-packs/commit/acf2d47ff3d60a26d7f5dd934c5afeb068a2d1ac))


### Bug Fixes

* **deps:** bump coverage from 7.16.0 to 7.16.1 ([#385](https://github.com/OpenRAE/env-packs/issues/385)) ([5a1a50c](https://github.com/OpenRAE/env-packs/commit/5a1a50c310e4f042864bf1bf713a0d849112d50a))
* **deps:** bump uvicorn from 0.52.4 to 0.53.0 ([#387](https://github.com/OpenRAE/env-packs/issues/387)) ([0198fca](https://github.com/OpenRAE/env-packs/commit/0198fca735917f35fa7485062ad8aab81d58c9e5))
* update TechVault study for RAES 6.0.1 ([#402](https://github.com/OpenRAE/env-packs/issues/402)) ([e047447](https://github.com/OpenRAE/env-packs/commit/e0474479d4885f75c50a70d444afa1c123446d93))


### Documentation

* demonstrate two-audience delivery bundles ([#382](https://github.com/OpenRAE/env-packs/issues/382)) ([443248d](https://github.com/OpenRAE/env-packs/commit/443248d9e236c6b10cc62b01a4f8a87d663ff9eb))
* evaluate advanced reusable kit families ([#380](https://github.com/OpenRAE/env-packs/issues/380)) ([7fde5a5](https://github.com/OpenRAE/env-packs/commit/7fde5a5769ff63d5fa6b3220e29bfe9a38405b26))
* **kits:** demonstrate defensive-tooling composition ([#381](https://github.com/OpenRAE/env-packs/issues/381)) ([abfd531](https://github.com/OpenRAE/env-packs/commit/abfd531bb620906a0880f863ebe04c324ced9c55))

## [6.1.0](https://github.com/OpenRAE/env-packs/compare/v6.0.1...v6.1.0) (2026-09-16)


### Features

* **techvault:** declare Wazuh endpoint readiness ([#370](https://github.com/OpenRAE/env-packs/issues/370)) ([dab1fa8](https://github.com/OpenRAE/env-packs/commit/dab1fa8cd4a209e8c001efda0f72b81cda4ebfbf))


### Bug Fixes

* **techvault:** complete MISP runtime contract ([#372](https://github.com/OpenRAE/env-packs/issues/372)) ([f68c80e](https://github.com/OpenRAE/env-packs/commit/f68c80e9a7923309f54189bc67d561d2a766acd5))
* **techvault:** lock internal service ports ([#374](https://github.com/OpenRAE/env-packs/issues/374)) ([39245e7](https://github.com/OpenRAE/env-packs/commit/39245e7c37befbe01cc1077a77a41f067b5afbb2))
* **techvault:** restore Orborus runtime control contract ([#371](https://github.com/OpenRAE/env-packs/issues/371)) ([585a427](https://github.com/OpenRAE/env-packs/commit/585a427029c86ca59f4aeea5ffbc382d6eea7ca8))

## [6.0.1](https://github.com/OpenRAE/env-packs/compare/v6.0.0...v6.0.1) (2026-09-15)


### Bug Fixes

* declare TechVault flags as backend-provided values ([#362](https://github.com/OpenRAE/env-packs/issues/362)) ([15260b6](https://github.com/OpenRAE/env-packs/commit/15260b6e5461ca09d187c23dd7503030aa11f5b1))
* **deps:** bump build from 1.6.0 to 1.6.1 ([#359](https://github.com/OpenRAE/env-packs/issues/359)) ([cb4ab38](https://github.com/OpenRAE/env-packs/commit/cb4ab382d05e4f667f8d95703c72806691e85a23))
* keep TechVault realization backend-neutral ([#364](https://github.com/OpenRAE/env-packs/issues/364)) ([dec4306](https://github.com/OpenRAE/env-packs/commit/dec4306acbebaa0a430d9f17c931368352d25c2b))
* leave TechVault evidence method unconstrained ([#366](https://github.com/OpenRAE/env-packs/issues/366)) ([524ab6f](https://github.com/OpenRAE/env-packs/commit/524ab6f65006a027b5cbb6ab28d5d6d7fef8d87e))

## [6.0.0](https://github.com/OpenRAE/env-packs/compare/v5.2.0...v6.0.0) (2026-09-14)


### ⚠ BREAKING CHANGES

* adopt RAES 4.1.0 and declare TechVault in-world facts ([#356](https://github.com/OpenRAE/env-packs/issues/356))

### Features

* adopt RAES 4.1.0 and declare TechVault in-world facts ([#356](https://github.com/OpenRAE/env-packs/issues/356)) ([c3e5407](https://github.com/OpenRAE/env-packs/commit/c3e5407aa6543c54593bad7be95fe31faff368a6))


### Bug Fixes

* **deps:** bump uvicorn from 0.52.1 to 0.52.4 ([#301](https://github.com/OpenRAE/env-packs/issues/301)) ([954d1a6](https://github.com/OpenRAE/env-packs/commit/954d1a65f62fcad80b0572b70b03ea888b7a7723))
* **techvault:** bind the dns host publication to loopback ([#351](https://github.com/OpenRAE/env-packs/issues/351)) ([80119d6](https://github.com/OpenRAE/env-packs/commit/80119d67a76aef6342f21ef425b14bf9af1de5a6))
* **techvault:** count wazuh corpus files, not definitions ([#350](https://github.com/OpenRAE/env-packs/issues/350)) ([77f120e](https://github.com/OpenRAE/env-packs/commit/77f120edfc14cd0878461ce1f034ebc4a013a239))
* **techvault:** keep native identity out of the pack ([#345](https://github.com/OpenRAE/env-packs/issues/345)) ([c725c67](https://github.com/OpenRAE/env-packs/commit/c725c678050fdcc756607c1add3b7e0fe7d5a23e))


### Documentation

* **techvault:** remove obsolete capture mechanism contract ([#346](https://github.com/OpenRAE/env-packs/issues/346)) ([d4a9906](https://github.com/OpenRAE/env-packs/commit/d4a99061734ef0c8ec72c879939f91b71977f873))

## [5.2.0](https://github.com/OpenRAE/env-packs/compare/v5.1.0...v5.2.0) (2026-09-12)


### Features

* **techvault:** complete runtime desired-state declarations ([113e847](https://github.com/OpenRAE/env-packs/commit/113e847d0087683a312b1549ad05de1c87ed46c9))
* **techvault:** complete runtime desired-state for the 16 under-declared nodes ([#329](https://github.com/OpenRAE/env-packs/issues/329)) ([113e847](https://github.com/OpenRAE/env-packs/commit/113e847d0087683a312b1549ad05de1c87ed46c9))
* **techvault:** own the scenario, not the backend's apparatus ([#338](https://github.com/OpenRAE/env-packs/issues/338)) ([7c01acd](https://github.com/OpenRAE/env-packs/commit/7c01acd0ec3b889ca015178c886af3bede95d796))


### Bug Fixes

* **release:** sequence release-PR maintenance behind release detection ([#330](https://github.com/OpenRAE/env-packs/issues/330)) ([c78660d](https://github.com/OpenRAE/env-packs/commit/c78660da7abea8ee247b54b8eb4776474fa4b0c3))

## [5.1.0](https://github.com/OpenRAE/env-packs/compare/v5.0.0...v5.1.0) (2026-09-06)


### Features

* **mcp:** add host-scoped pack authoring tools ([#320](https://github.com/OpenRAE/env-packs/issues/320)) ([2ace868](https://github.com/OpenRAE/env-packs/commit/2ace868cf5ff191dabb3dc35af83b7cbbd2ef84d))


### Bug Fixes

* migrate TechVault nodes to containers ([#323](https://github.com/OpenRAE/env-packs/issues/323)) ([455584c](https://github.com/OpenRAE/env-packs/commit/455584c45fae4900b7103f665c926ccb30dd785f))

## [5.0.0](https://github.com/OpenRAE/env-packs/compare/v4.0.3...v5.0.0) (2026-09-06)


### ⚠ BREAKING CHANGES

* adopt RAES environment-pack identity
* provenance schema_version is now scenario-pack-provenance/v2 with sources[].kind removed; the scenario-pack contract version is 3; a challenges[].category field is rejected by validation (ADR 0014).
* remove bespoke oracle model ([#109](https://github.com/OpenRAE/env-packs/issues/109))
* validate pack sdl/ through ACES and cross-check flag placement ([#92](https://github.com/OpenRAE/env-packs/issues/92))

### Features

* add reusable infrastructure kit authoring ([#226](https://github.com/OpenRAE/env-packs/issues/226)) ([ff8149d](https://github.com/OpenRAE/env-packs/commit/ff8149da3743ed3b19616cabc0c71a5e5788da0d))
* add scenario-pack validation and release tooling ([16a5889](https://github.com/OpenRAE/env-packs/commit/16a588908728faa2f70db892975603c4fa725e38))
* add single-pack consumer validation API ([#104](https://github.com/OpenRAE/env-packs/issues/104)) ([5d73177](https://github.com/OpenRAE/env-packs/commit/5d73177640052c9f4c5f0afdc89c252c49a37937))
* add single-pack consumer validation API ([#104](https://github.com/OpenRAE/env-packs/issues/104)) ([fa1383d](https://github.com/OpenRAE/env-packs/commit/fa1383d0161b0e38e288a04a2a2ff3c0f35f0f62))
* add TechVault example scenario pack ([#228](https://github.com/OpenRAE/env-packs/issues/228)) ([49a3d56](https://github.com/OpenRAE/env-packs/commit/49a3d56acc974c932518583e8fc0b0002917c431))
* add the TechVault environment pack ([#238](https://github.com/OpenRAE/env-packs/issues/238)) ([462dc23](https://github.com/OpenRAE/env-packs/commit/462dc233f5fee801219b28296104c7eff8d7cfaa))
* adopt RAES environment-pack identity ([1fe4e57](https://github.com/OpenRAE/env-packs/commit/1fe4e5749806a9e698d7b8cbb811a5d1f36f8488))
* adopt RAES environment-pack identity ([#164](https://github.com/OpenRAE/env-packs/issues/164)) ([1fe4e57](https://github.com/OpenRAE/env-packs/commit/1fe4e5749806a9e698d7b8cbb811a5d1f36f8488))
* align pack vocabularies to ACES concept-authority ([#111](https://github.com/OpenRAE/env-packs/issues/111)) ([e8a20e6](https://github.com/OpenRAE/env-packs/commit/e8a20e6008406d274a3157291d715f48e296c891))
* **catalog:** render pack cards and a machine-readable catalog index ([#206](https://github.com/OpenRAE/env-packs/issues/206)) ([58013af](https://github.com/OpenRAE/env-packs/commit/58013af7b8c34400e95e9515bc6ba161f38cbd7b))
* **cli:** add beginner-safe static pack check with actionable diagnostics ([#193](https://github.com/OpenRAE/env-packs/issues/193)) ([2d8b29f](https://github.com/OpenRAE/env-packs/commit/2d8b29ff2af6f3d20f3dbe0378856cf60cce7f9d))
* consume ACES associated-artifact manifests ([#98](https://github.com/OpenRAE/env-packs/issues/98)) ([2b3f730](https://github.com/OpenRAE/env-packs/commit/2b3f730d491c8a0e67828ede39912e31ec1010f7))
* **consumer-api:** public single-open pack artifact resolver ([#209](https://github.com/OpenRAE/env-packs/issues/209)) ([f05338e](https://github.com/OpenRAE/env-packs/commit/f05338e392eba071e579df29f28933c4f31482d5))
* define the environment-pack publication profile for artifact satisfaction ([#184](https://github.com/OpenRAE/env-packs/issues/184)) ([9af729d](https://github.com/OpenRAE/env-packs/commit/9af729dc05b07d9aa39577231deb906db3b2e07c))
* discover all supported pack checks ([#117](https://github.com/OpenRAE/env-packs/issues/117)) ([a8ddd35](https://github.com/OpenRAE/env-packs/commit/a8ddd35f8bb610facb9c5d3dd19957ac54d6b752))
* **distribution:** add verified pack supply-chain workflows ([#257](https://github.com/OpenRAE/env-packs/issues/257)) ([759ec95](https://github.com/OpenRAE/env-packs/commit/759ec95ccc8d505fd67259701f4a35bedf6674bd))
* remove bespoke oracle model ([#109](https://github.com/OpenRAE/env-packs/issues/109)) ([6cadaf3](https://github.com/OpenRAE/env-packs/commit/6cadaf3032515cf82c0419ac420fa7825e2f3fca))
* require the compatibility-tested RAES 3.x runtime contract ([b7fafc4](https://github.com/OpenRAE/env-packs/commit/b7fafc444638bb71922ee9bedbad43a9b8fcecc4))
* require the compatibility-tested RAES 3.x runtime contract ([5ad5d9c](https://github.com/OpenRAE/env-packs/commit/5ad5d9c8c6cb2c78bb3357638ec4e91e7f7fab29)), closes [#217](https://github.com/OpenRAE/env-packs/issues/217)
* **scaffold:** replace the monolithic scaffold with a progressive wizard ([#211](https://github.com/OpenRAE/env-packs/issues/211)) ([2acc73a](https://github.com/OpenRAE/env-packs/commit/2acc73a378dd266209e3bd7128149043449e0130))
* strip ACES semantic extensions and add an anti-extension guard ([#91](https://github.com/OpenRAE/env-packs/issues/91)) ([7892dcf](https://github.com/OpenRAE/env-packs/commit/7892dcf8bbb46e3d3a704ce34c551deedff33f8d)), closes [#83](https://github.com/OpenRAE/env-packs/issues/83)
* **techvault:** author operator-access proxies + capture sidecar as component builds ([7cf97fb](https://github.com/OpenRAE/env-packs/commit/7cf97fbb5cf2a9c0d28d2c98a33cedd53d7dbabb))
* **techvault:** author the indexer internal_users.yml ([58e79a9](https://github.com/OpenRAE/env-packs/commit/58e79a977997bdae76518e503675010ffe7e1417))
* **techvault:** declare aptl-tempo config and startup command ([18d2f10](https://github.com/OpenRAE/env-packs/commit/18d2f101f9102d05e94f78e1600461287c8a2a47))
* **techvault:** declare Cortex job index as ADR-088 initial service state ([#269](https://github.com/OpenRAE/env-packs/issues/269)) ([d5385f8](https://github.com/OpenRAE/env-packs/commit/d5385f810157a0b64f23e9718529fd54c5066ba0))
* **techvault:** declare misp-db and shuffle-opensearch runtime environment ([a1a1211](https://github.com/OpenRAE/env-packs/commit/a1a12111a5ee86bfba9ed32ce2ec2cb2dc8adcdd))
* **techvault:** declare SOC app configs (otel, grafana, cortex, thehive) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([d448316](https://github.com/OpenRAE/env-packs/commit/d4483165d59d2df0d9979460b19f3c582dc2887d))
* **techvault:** declare suricata run config + cortex-index-init placement ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([02314a8](https://github.com/OpenRAE/env-packs/commit/02314a868096cd47fdd3922495972e4b69517c14))
* **techvault:** declare wazuh cluster env desired-state ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([4ef0569](https://github.com/OpenRAE/env-packs/commit/4ef0569ac35945a6e12452c05a7c51171fdb7988))
* **techvault:** declare wazuh loopback published ports ([c318349](https://github.com/OpenRAE/env-packs/commit/c31834971c30a7659e099422debe1b1cac8f6179))
* **techvault:** declare wazuh sidecar agent environment ([6abf245](https://github.com/OpenRAE/env-packs/commit/6abf245473bb4d9c1fe2697acfefecdc3df34956))
* **techvault:** declare wazuh-dashboard config content ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([a2a2ddc](https://github.com/OpenRAE/env-packs/commit/a2a2ddc6a11e94b84960233bbf789065e60cc38a))
* **techvault:** declare wazuh-indexer opensearch.yml security config ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([499bd04](https://github.com/OpenRAE/env-packs/commit/499bd04b72252c67b9891c81a03825bfbae7c62e))
* **techvault:** fully declare cortex-index-init (image, entrypoint, script) ([99973e7](https://github.com/OpenRAE/env-packs/commit/99973e75d311bd5e0131e428326b8d49bfa23cd5))
* **techvault:** replace subset SDL with the full canonical TechVault scenario ([0122582](https://github.com/OpenRAE/env-packs/commit/012258263f93f11093b71e0be10c2f1dca020e03))
* **techvault:** replace subset SDL with the full canonical TechVault scenario ([7fb9bc5](https://github.com/OpenRAE/env-packs/commit/7fb9bc5dae95e98b7b8597ffa6288c5c668cbe5c))
* validate pack sdl/ through ACES and cross-check flag placement ([#92](https://github.com/OpenRAE/env-packs/issues/92)) ([f7129ea](https://github.com/OpenRAE/env-packs/commit/f7129eac264793c1fa80f89db59d9f9a88cfb6f6))


### Bug Fixes

* accept explicit pack validation roots ([#116](https://github.com/OpenRAE/env-packs/issues/116)) ([74dbac8](https://github.com/OpenRAE/env-packs/commit/74dbac8da4da3bf95cf523f3a918eaa31a83ab68))
* adopt ACES schema $id namespace and schema_version string form ([#110](https://github.com/OpenRAE/env-packs/issues/110)) ([7c2f305](https://github.com/OpenRAE/env-packs/commit/7c2f3054d487b29b4cba38ac331bbdd0c715e873))
* adopt RAES 2 and recover interrupted releases ([#171](https://github.com/OpenRAE/env-packs/issues/171)) ([687418e](https://github.com/OpenRAE/env-packs/commit/687418e03e2fdf17293cc14176f461030c96006d))
* close TechVault Shuffle runtime image inventory ([#315](https://github.com/OpenRAE/env-packs/issues/315)) ([b51f9e7](https://github.com/OpenRAE/env-packs/commit/b51f9e793f72c7ae90588566529f97b5f56e77ca))
* complete TechVault Shuffle runtime contract ([#306](https://github.com/OpenRAE/env-packs/issues/306)) ([1f3643a](https://github.com/OpenRAE/env-packs/commit/1f3643afdb18577f6748c1585305b74ccebdef27))
* correct APTL and LilRAE boundary ([#297](https://github.com/OpenRAE/env-packs/issues/297)) ([7661bd8](https://github.com/OpenRAE/env-packs/commit/7661bd8dcd895aa1f8e2146868060fb333e2a0f3))
* **deps:** bump aces-sdl from 0.21.0 to 0.23.0 ([#123](https://github.com/OpenRAE/env-packs/issues/123)) ([db7035d](https://github.com/OpenRAE/env-packs/commit/db7035d190cabe4b847c0e888ebcaddde8da262d))
* **deps:** bump aces-sdl from 0.23.0 to 0.23.1 ([#131](https://github.com/OpenRAE/env-packs/issues/131)) ([6e65fd7](https://github.com/OpenRAE/env-packs/commit/6e65fd73a4c879dfd7a4d54a5210ed6052c2a42e))
* **deps:** bump annotated-doc from 0.0.4 to 0.0.5 ([#201](https://github.com/OpenRAE/env-packs/issues/201)) ([c2811a9](https://github.com/OpenRAE/env-packs/commit/c2811a98556fc6abe757734a3c6677caec30fd78))
* **deps:** bump cffi from 2.1.0 to 2.1.1 ([#291](https://github.com/OpenRAE/env-packs/issues/291)) ([44a6ece](https://github.com/OpenRAE/env-packs/commit/44a6ecec853eb58a7428263f13bcfce352c3810f))
* **deps:** bump coverage from 7.13.1 to 7.15.2 ([#145](https://github.com/OpenRAE/env-packs/issues/145)) ([81df034](https://github.com/OpenRAE/env-packs/commit/81df0342c8c9a55386f195cddca6f8ed2fbc2892))
* **deps:** bump cyclonedx-bom from 7.3.0 to 7.3.1 ([#150](https://github.com/OpenRAE/env-packs/issues/150)) ([412f11a](https://github.com/OpenRAE/env-packs/commit/412f11acf1aed467d9ea6fdaef15c6dbae0dca97))
* **deps:** bump fastapi from 0.140.0 to 0.140.7 ([#167](https://github.com/OpenRAE/env-packs/issues/167)) ([bf743a4](https://github.com/OpenRAE/env-packs/commit/bf743a47deb75b44ac154bd6b251f173e2f4b92e))
* **deps:** bump fastapi from 0.140.7 to 0.141.1 ([#199](https://github.com/OpenRAE/env-packs/issues/199)) ([6535ff5](https://github.com/OpenRAE/env-packs/commit/6535ff593e623d7fc2a2cb41623aa16211dbe4a3))
* **deps:** bump furo from 2025.7.19 to 2025.12.19 ([#149](https://github.com/OpenRAE/env-packs/issues/149)) ([7fbf5f9](https://github.com/OpenRAE/env-packs/commit/7fbf5f99a14fe3f628f64c4e750aa62b647991e8))
* **deps:** bump hatchling from 1.30.0 to 1.31.0 ([#147](https://github.com/OpenRAE/env-packs/issues/147)) ([5ed85e9](https://github.com/OpenRAE/env-packs/commit/5ed85e95c3682c2b62c137e4057a84fcc771328d))
* **deps:** bump myst-parser from 4.0.1 to 5.1.0 ([#151](https://github.com/OpenRAE/env-packs/issues/151)) ([0e265ba](https://github.com/OpenRAE/env-packs/commit/0e265ba7e9a15a66d5cc194ef7f950c9017c2816))
* **deps:** bump raes from 1.1.0 to 2.0.0 ([#168](https://github.com/OpenRAE/env-packs/issues/168)) ([42d0e31](https://github.com/OpenRAE/env-packs/commit/42d0e31f31e12aaca7ccaf99a082fd458efd9c40))
* **deps:** bump uvicorn from 0.51.0 to 0.52.0 ([#202](https://github.com/OpenRAE/env-packs/issues/202)) ([c502425](https://github.com/OpenRAE/env-packs/commit/c502425518b087322b55b298fd2fff070496cbd4))
* **deps:** bump uvicorn from 0.52.0 to 0.52.1 ([#290](https://github.com/OpenRAE/env-packs/issues/290)) ([778d2cd](https://github.com/OpenRAE/env-packs/commit/778d2cd1537285709f2e0d18d740d83001ea7176))
* **deps:** bump websockets from 16.1.1 to 17.0 ([#243](https://github.com/OpenRAE/env-packs/issues/243)) ([6f52cc2](https://github.com/OpenRAE/env-packs/commit/6f52cc2b2fd9215ba83716d2f1e850936764b62f))
* enable TechVault Cortex enrichment ([#313](https://github.com/OpenRAE/env-packs/issues/313)) ([05d2d60](https://github.com/OpenRAE/env-packs/commit/05d2d60540030ed1e5ea9661626fffabba34b451))
* export verified tags for manual recovery ([#175](https://github.com/OpenRAE/env-packs/issues/175)) ([a8eca33](https://github.com/OpenRAE/env-packs/commit/a8eca33f267056c3216b07c159d3be4301e03056))
* **issue-skeleton:** stop defaulting pack issues to env-packs ([#195](https://github.com/OpenRAE/env-packs/issues/195)) ([91f0ca6](https://github.com/OpenRAE/env-packs/commit/91f0ca642e915f00d946da7330f13508bfaf3cd6))
* pin RAES 3.3.0 ([#247](https://github.com/OpenRAE/env-packs/issues/247)) ([f900df5](https://github.com/OpenRAE/env-packs/commit/f900df51d69acd1e36bcb426e8d17c1e6afe7696))
* pin working gitsign verifier ([#173](https://github.com/OpenRAE/env-packs/issues/173)) ([4691f20](https://github.com/OpenRAE/env-packs/commit/4691f20d108c18f5cc8658b72f628ea2e79395a4))
* publish infrastructure kits in env-packs ([#232](https://github.com/OpenRAE/env-packs/issues/232)) ([079cb84](https://github.com/OpenRAE/env-packs/commit/079cb847f58d4da0a88f3ff5156ad1b81f72c33c))
* publish only the active PyPI distribution ([#179](https://github.com/OpenRAE/env-packs/issues/179)) ([7ef700e](https://github.com/OpenRAE/env-packs/commit/7ef700e6b99fdbb4586da35ff1dbbb9e7841cb75))
* reject participant/restricted artifact-boundary overlaps ([#127](https://github.com/OpenRAE/env-packs/issues/127)) ([56e0eab](https://github.com/OpenRAE/env-packs/commit/56e0eabc95eb4a4e09303986d1525ce5ae491f4b))
* restore locked tooling for historical release ([#177](https://github.com/OpenRAE/env-packs/issues/177)) ([d465e18](https://github.com/OpenRAE/env-packs/commit/d465e18f4254087313dbe593a418843d76284863))
* restore TechVault Suricata detection content ([#311](https://github.com/OpenRAE/env-packs/issues/311)) ([effec1b](https://github.com/OpenRAE/env-packs/commit/effec1b2b3c50c911d2ea7061ca363e60bc5a783))
* ship TechVault in PyPI distributions ([#253](https://github.com/OpenRAE/env-packs/issues/253)) ([1b5b99c](https://github.com/OpenRAE/env-packs/commit/1b5b99c54ad236c8952ed0fa1669543b6ed4ff20))
* **techvault:** align soc-certificate output paths with the issued layout ([f4444a9](https://github.com/OpenRAE/env-packs/commit/f4444a9c605e9882de8b22b59c510e3f4af11fdf))
* **techvault:** declare thehive-es ES env (single-node, security off, 512m heap) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([8601f71](https://github.com/OpenRAE/env-packs/commit/8601f71bdccf06994a3e4c434efc42cd8a2f6cc3))
* **techvault:** mark cortex-index-init as one-shot (autoremove) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([09ff951](https://github.com/OpenRAE/env-packs/commit/09ff9517cc4ea5b8db505c3c6dc7b63d80230281))
* **techvault:** materialize detection content and SOC ports ([#275](https://github.com/OpenRAE/env-packs/issues/275)) ([9e9509e](https://github.com/OpenRAE/env-packs/commit/9e9509e2bb0eb06e73f9f6054d8dd039241b75d0))
* **techvault:** realize the misp-sync TLS flag and the db-log forwarding source ([74ba39d](https://github.com/OpenRAE/env-packs/commit/74ba39deeb02ff6a89a9e7394905c24112f7f599))
* **techvault:** suricata direct exec, cortex-init ES wait, ad samba caps ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([32857a9](https://github.com/OpenRAE/env-packs/commit/32857a96c756492ffd8282fb252f0f9027cbe7e0))
* **techvault:** update proxy component-build spec digests ([1d842ce](https://github.com/OpenRAE/env-packs/commit/1d842ce2d7d1a6f7f33ab3621e65b2ccb5293ef3))


### Reverts

* 21 contract-v1 provenance ledger; restore provenance.v0 ([95991af](https://github.com/OpenRAE/env-packs/commit/95991aff8bd914a8725df8f1eaa3a0d649db4065))
* contract-v1 provenance ledger ([#21](https://github.com/OpenRAE/env-packs/issues/21)) — content-safety attestation unworkable for live-fire ([5e88f70](https://github.com/OpenRAE/env-packs/commit/5e88f70a218a00f32ee1a8adb3bd7cb42be0a134))


### Documentation

* add ACES scenario-pack contract (ASP-0002) ([42a524e](https://github.com/OpenRAE/env-packs/commit/42a524ebacb423729d59d93d9c89c090ce0fa903))
* add documentation scrub policy and migration scrub checklist ([5e705e2](https://github.com/OpenRAE/env-packs/commit/5e705e274f72051ebc3b43028f1bc07d1a9f0360))
* add Ground Control requirement specs as repo-local files ([#264](https://github.com/OpenRAE/env-packs/issues/264)) ([ed7d966](https://github.com/OpenRAE/env-packs/commit/ed7d9661b67ba1114c745c5211418ebfcd7ca1bd))
* add migration scrub policy ([#108](https://github.com/OpenRAE/env-packs/issues/108)) ([1913856](https://github.com/OpenRAE/env-packs/commit/1913856e3988eef5c23c04695b0bf1590c1f8035))
* add template scenario-pack scaffold (ASP-0003) ([e0b6b77](https://github.com/OpenRAE/env-packs/commit/e0b6b77a24589c0e19aa64878563d4f9776e5f8e))
* add versioning and branch-protection governance for ASP-0001 ([71fe219](https://github.com/OpenRAE/env-packs/commit/71fe2199e6bbbc13d19b9890c1c3ef9e81981885))
* clarify the RAES env-pack format ownership boundary ([#160](https://github.com/OpenRAE/env-packs/issues/160)) ([d8b7835](https://github.com/OpenRAE/env-packs/commit/d8b7835b224b353120f4f0ed576f69f6f9505aee))
* consume ACES reusable-asset trust policy for pack provenance ([#90](https://github.com/OpenRAE/env-packs/issues/90)) ([dc3f106](https://github.com/OpenRAE/env-packs/commit/dc3f106e4a87e13f6f652fe87637c13a107bf797))
* establish ACES-subordinate charter (ADR 0009) and align governing docs ([#88](https://github.com/OpenRAE/env-packs/issues/88)) ([db73b71](https://github.com/OpenRAE/env-packs/commit/db73b711c0930e4c704dc3bca8efa8316b461d31))
* fix contract reference doc tool paths (aces-pack-validate/release) ([bb8864b](https://github.com/OpenRAE/env-packs/commit/bb8864b401c169ea7be557a2984bb61c3e628447))
* make current for first release; remove Ground Control from docs ([2af0225](https://github.com/OpenRAE/env-packs/commit/2af02252c3a1dd1c0cd53e572fe9c1ff447f64fd))
* move scenario-pack definition from a content repository ([a376bca](https://github.com/OpenRAE/env-packs/commit/a376bca03c7c7764717da219adf04e162bf342fc))
* record authoring and tooling ownership plan (ASP-0013) ([622d024](https://github.com/OpenRAE/env-packs/commit/622d0248119bd604ff970f589a841f8a4431c0ac))
* record capture workflow placement decision for ASP-0014 ([4485f2d](https://github.com/OpenRAE/env-packs/commit/4485f2d8da6bb147cde913f124cc8040d7ab3ef0))
* record release-please signing constraints in ADR 0017 ([#130](https://github.com/OpenRAE/env-packs/issues/130)) ([d20b5d7](https://github.com/OpenRAE/env-packs/commit/d20b5d724d03254d94f163e88c083dfda78d090d))
* record TechVault Wazuh cert ownership boundary ([#310](https://github.com/OpenRAE/env-packs/issues/310)) ([c3b5743](https://github.com/OpenRAE/env-packs/commit/c3b5743023079c4801d9a9400d84761cfd5f944c))
* rewrite documentation for users, splitting public from developer docs ([#186](https://github.com/OpenRAE/env-packs/issues/186)) ([0d5f22c](https://github.com/OpenRAE/env-packs/commit/0d5f22ce2213640e37fda88f0d0e0fbd882cba95))

## [4.0.3](https://github.com/OpenRAE/env-packs/compare/v4.0.2...v4.0.3) (2026-09-06)


### Bug Fixes

* close TechVault Shuffle runtime image inventory ([#315](https://github.com/OpenRAE/env-packs/issues/315)) ([b51f9e7](https://github.com/OpenRAE/env-packs/commit/b51f9e793f72c7ae90588566529f97b5f56e77ca))
* enable TechVault Cortex enrichment ([#313](https://github.com/OpenRAE/env-packs/issues/313)) ([05d2d60](https://github.com/OpenRAE/env-packs/commit/05d2d60540030ed1e5ea9661626fffabba34b451))
* restore TechVault Suricata detection content ([#311](https://github.com/OpenRAE/env-packs/issues/311)) ([effec1b](https://github.com/OpenRAE/env-packs/commit/effec1b2b3c50c911d2ea7061ca363e60bc5a783))


### Documentation

* record TechVault Wazuh cert ownership boundary ([#310](https://github.com/OpenRAE/env-packs/issues/310)) ([c3b5743](https://github.com/OpenRAE/env-packs/commit/c3b5743023079c4801d9a9400d84761cfd5f944c))

## [4.0.2](https://github.com/OpenRAE/env-packs/compare/v4.0.1...v4.0.2) (2026-09-03)


### Bug Fixes

* complete TechVault Shuffle runtime contract ([#306](https://github.com/OpenRAE/env-packs/issues/306)) ([1f3643a](https://github.com/OpenRAE/env-packs/commit/1f3643afdb18577f6748c1585305b74ccebdef27))
* correct APTL and LilRAE boundary ([#297](https://github.com/OpenRAE/env-packs/issues/297)) ([7661bd8](https://github.com/OpenRAE/env-packs/commit/7661bd8dcd895aa1f8e2146868060fb333e2a0f3))
* **deps:** bump cffi from 2.1.0 to 2.1.1 ([#291](https://github.com/OpenRAE/env-packs/issues/291)) ([44a6ece](https://github.com/OpenRAE/env-packs/commit/44a6ecec853eb58a7428263f13bcfce352c3810f))
* **deps:** bump uvicorn from 0.52.0 to 0.52.1 ([#290](https://github.com/OpenRAE/env-packs/issues/290)) ([778d2cd](https://github.com/OpenRAE/env-packs/commit/778d2cd1537285709f2e0d18d740d83001ea7176))

## [4.0.1](https://github.com/OpenRAE/env-packs/compare/v4.0.0...v4.0.1) (2026-08-04)


### Bug Fixes

* **techvault:** materialize detection content and SOC ports ([#275](https://github.com/OpenRAE/env-packs/issues/275)) ([9e9509e](https://github.com/OpenRAE/env-packs/commit/9e9509e2bb0eb06e73f9f6054d8dd039241b75d0))

## [4.0.0](https://github.com/OpenRAE/env-packs/compare/v3.9.0...v4.0.0) (2026-08-04)


### ⚠ BREAKING CHANGES

* adopt RAES environment-pack identity
* provenance schema_version is now scenario-pack-provenance/v2 with sources[].kind removed; the scenario-pack contract version is 3; a challenges[].category field is rejected by validation (ADR 0014).
* remove bespoke oracle model ([#109](https://github.com/OpenRAE/env-packs/issues/109))
* validate pack sdl/ through ACES and cross-check flag placement ([#92](https://github.com/OpenRAE/env-packs/issues/92))

### Features

* add reusable infrastructure kit authoring ([#226](https://github.com/OpenRAE/env-packs/issues/226)) ([ff8149d](https://github.com/OpenRAE/env-packs/commit/ff8149da3743ed3b19616cabc0c71a5e5788da0d))
* add scenario-pack validation and release tooling ([16a5889](https://github.com/OpenRAE/env-packs/commit/16a588908728faa2f70db892975603c4fa725e38))
* add single-pack consumer validation API ([#104](https://github.com/OpenRAE/env-packs/issues/104)) ([5d73177](https://github.com/OpenRAE/env-packs/commit/5d73177640052c9f4c5f0afdc89c252c49a37937))
* add single-pack consumer validation API ([#104](https://github.com/OpenRAE/env-packs/issues/104)) ([fa1383d](https://github.com/OpenRAE/env-packs/commit/fa1383d0161b0e38e288a04a2a2ff3c0f35f0f62))
* add TechVault example scenario pack ([#228](https://github.com/OpenRAE/env-packs/issues/228)) ([49a3d56](https://github.com/OpenRAE/env-packs/commit/49a3d56acc974c932518583e8fc0b0002917c431))
* add the TechVault environment pack ([#238](https://github.com/OpenRAE/env-packs/issues/238)) ([462dc23](https://github.com/OpenRAE/env-packs/commit/462dc233f5fee801219b28296104c7eff8d7cfaa))
* adopt RAES environment-pack identity ([1fe4e57](https://github.com/OpenRAE/env-packs/commit/1fe4e5749806a9e698d7b8cbb811a5d1f36f8488))
* adopt RAES environment-pack identity ([#164](https://github.com/OpenRAE/env-packs/issues/164)) ([1fe4e57](https://github.com/OpenRAE/env-packs/commit/1fe4e5749806a9e698d7b8cbb811a5d1f36f8488))
* align pack vocabularies to ACES concept-authority ([#111](https://github.com/OpenRAE/env-packs/issues/111)) ([e8a20e6](https://github.com/OpenRAE/env-packs/commit/e8a20e6008406d274a3157291d715f48e296c891))
* **catalog:** render pack cards and a machine-readable catalog index ([#206](https://github.com/OpenRAE/env-packs/issues/206)) ([58013af](https://github.com/OpenRAE/env-packs/commit/58013af7b8c34400e95e9515bc6ba161f38cbd7b))
* **cli:** add beginner-safe static pack check with actionable diagnostics ([#193](https://github.com/OpenRAE/env-packs/issues/193)) ([2d8b29f](https://github.com/OpenRAE/env-packs/commit/2d8b29ff2af6f3d20f3dbe0378856cf60cce7f9d))
* consume ACES associated-artifact manifests ([#98](https://github.com/OpenRAE/env-packs/issues/98)) ([2b3f730](https://github.com/OpenRAE/env-packs/commit/2b3f730d491c8a0e67828ede39912e31ec1010f7))
* **consumer-api:** public single-open pack artifact resolver ([#209](https://github.com/OpenRAE/env-packs/issues/209)) ([f05338e](https://github.com/OpenRAE/env-packs/commit/f05338e392eba071e579df29f28933c4f31482d5))
* define the environment-pack publication profile for artifact satisfaction ([#184](https://github.com/OpenRAE/env-packs/issues/184)) ([9af729d](https://github.com/OpenRAE/env-packs/commit/9af729dc05b07d9aa39577231deb906db3b2e07c))
* discover all supported pack checks ([#117](https://github.com/OpenRAE/env-packs/issues/117)) ([a8ddd35](https://github.com/OpenRAE/env-packs/commit/a8ddd35f8bb610facb9c5d3dd19957ac54d6b752))
* **distribution:** add verified pack supply-chain workflows ([#257](https://github.com/OpenRAE/env-packs/issues/257)) ([759ec95](https://github.com/OpenRAE/env-packs/commit/759ec95ccc8d505fd67259701f4a35bedf6674bd))
* remove bespoke oracle model ([#109](https://github.com/OpenRAE/env-packs/issues/109)) ([6cadaf3](https://github.com/OpenRAE/env-packs/commit/6cadaf3032515cf82c0419ac420fa7825e2f3fca))
* require the compatibility-tested RAES 3.x runtime contract ([b7fafc4](https://github.com/OpenRAE/env-packs/commit/b7fafc444638bb71922ee9bedbad43a9b8fcecc4))
* require the compatibility-tested RAES 3.x runtime contract ([5ad5d9c](https://github.com/OpenRAE/env-packs/commit/5ad5d9c8c6cb2c78bb3357638ec4e91e7f7fab29)), closes [#217](https://github.com/OpenRAE/env-packs/issues/217)
* **scaffold:** replace the monolithic scaffold with a progressive wizard ([#211](https://github.com/OpenRAE/env-packs/issues/211)) ([2acc73a](https://github.com/OpenRAE/env-packs/commit/2acc73a378dd266209e3bd7128149043449e0130))
* strip ACES semantic extensions and add an anti-extension guard ([#91](https://github.com/OpenRAE/env-packs/issues/91)) ([7892dcf](https://github.com/OpenRAE/env-packs/commit/7892dcf8bbb46e3d3a704ce34c551deedff33f8d)), closes [#83](https://github.com/OpenRAE/env-packs/issues/83)
* **techvault:** author operator-access proxies + capture sidecar as component builds ([7cf97fb](https://github.com/OpenRAE/env-packs/commit/7cf97fbb5cf2a9c0d28d2c98a33cedd53d7dbabb))
* **techvault:** author the indexer internal_users.yml ([58e79a9](https://github.com/OpenRAE/env-packs/commit/58e79a977997bdae76518e503675010ffe7e1417))
* **techvault:** declare aptl-tempo config and startup command ([18d2f10](https://github.com/OpenRAE/env-packs/commit/18d2f101f9102d05e94f78e1600461287c8a2a47))
* **techvault:** declare Cortex job index as ADR-088 initial service state ([#269](https://github.com/OpenRAE/env-packs/issues/269)) ([d5385f8](https://github.com/OpenRAE/env-packs/commit/d5385f810157a0b64f23e9718529fd54c5066ba0))
* **techvault:** declare misp-db and shuffle-opensearch runtime environment ([a1a1211](https://github.com/OpenRAE/env-packs/commit/a1a12111a5ee86bfba9ed32ce2ec2cb2dc8adcdd))
* **techvault:** declare SOC app configs (otel, grafana, cortex, thehive) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([d448316](https://github.com/OpenRAE/env-packs/commit/d4483165d59d2df0d9979460b19f3c582dc2887d))
* **techvault:** declare suricata run config + cortex-index-init placement ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([02314a8](https://github.com/OpenRAE/env-packs/commit/02314a868096cd47fdd3922495972e4b69517c14))
* **techvault:** declare wazuh cluster env desired-state ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([4ef0569](https://github.com/OpenRAE/env-packs/commit/4ef0569ac35945a6e12452c05a7c51171fdb7988))
* **techvault:** declare wazuh loopback published ports ([c318349](https://github.com/OpenRAE/env-packs/commit/c31834971c30a7659e099422debe1b1cac8f6179))
* **techvault:** declare wazuh sidecar agent environment ([6abf245](https://github.com/OpenRAE/env-packs/commit/6abf245473bb4d9c1fe2697acfefecdc3df34956))
* **techvault:** declare wazuh-dashboard config content ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([a2a2ddc](https://github.com/OpenRAE/env-packs/commit/a2a2ddc6a11e94b84960233bbf789065e60cc38a))
* **techvault:** declare wazuh-indexer opensearch.yml security config ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([499bd04](https://github.com/OpenRAE/env-packs/commit/499bd04b72252c67b9891c81a03825bfbae7c62e))
* **techvault:** fully declare cortex-index-init (image, entrypoint, script) ([99973e7](https://github.com/OpenRAE/env-packs/commit/99973e75d311bd5e0131e428326b8d49bfa23cd5))
* **techvault:** replace subset SDL with the full canonical TechVault scenario ([0122582](https://github.com/OpenRAE/env-packs/commit/012258263f93f11093b71e0be10c2f1dca020e03))
* **techvault:** replace subset SDL with the full canonical TechVault scenario ([7fb9bc5](https://github.com/OpenRAE/env-packs/commit/7fb9bc5dae95e98b7b8597ffa6288c5c668cbe5c))
* validate pack sdl/ through ACES and cross-check flag placement ([#92](https://github.com/OpenRAE/env-packs/issues/92)) ([f7129ea](https://github.com/OpenRAE/env-packs/commit/f7129eac264793c1fa80f89db59d9f9a88cfb6f6))


### Bug Fixes

* accept explicit pack validation roots ([#116](https://github.com/OpenRAE/env-packs/issues/116)) ([74dbac8](https://github.com/OpenRAE/env-packs/commit/74dbac8da4da3bf95cf523f3a918eaa31a83ab68))
* adopt ACES schema $id namespace and schema_version string form ([#110](https://github.com/OpenRAE/env-packs/issues/110)) ([7c2f305](https://github.com/OpenRAE/env-packs/commit/7c2f3054d487b29b4cba38ac331bbdd0c715e873))
* adopt RAES 2 and recover interrupted releases ([#171](https://github.com/OpenRAE/env-packs/issues/171)) ([687418e](https://github.com/OpenRAE/env-packs/commit/687418e03e2fdf17293cc14176f461030c96006d))
* **deps:** bump aces-sdl from 0.21.0 to 0.23.0 ([#123](https://github.com/OpenRAE/env-packs/issues/123)) ([db7035d](https://github.com/OpenRAE/env-packs/commit/db7035d190cabe4b847c0e888ebcaddde8da262d))
* **deps:** bump aces-sdl from 0.23.0 to 0.23.1 ([#131](https://github.com/OpenRAE/env-packs/issues/131)) ([6e65fd7](https://github.com/OpenRAE/env-packs/commit/6e65fd73a4c879dfd7a4d54a5210ed6052c2a42e))
* **deps:** bump annotated-doc from 0.0.4 to 0.0.5 ([#201](https://github.com/OpenRAE/env-packs/issues/201)) ([c2811a9](https://github.com/OpenRAE/env-packs/commit/c2811a98556fc6abe757734a3c6677caec30fd78))
* **deps:** bump coverage from 7.13.1 to 7.15.2 ([#145](https://github.com/OpenRAE/env-packs/issues/145)) ([81df034](https://github.com/OpenRAE/env-packs/commit/81df0342c8c9a55386f195cddca6f8ed2fbc2892))
* **deps:** bump cyclonedx-bom from 7.3.0 to 7.3.1 ([#150](https://github.com/OpenRAE/env-packs/issues/150)) ([412f11a](https://github.com/OpenRAE/env-packs/commit/412f11acf1aed467d9ea6fdaef15c6dbae0dca97))
* **deps:** bump fastapi from 0.140.0 to 0.140.7 ([#167](https://github.com/OpenRAE/env-packs/issues/167)) ([bf743a4](https://github.com/OpenRAE/env-packs/commit/bf743a47deb75b44ac154bd6b251f173e2f4b92e))
* **deps:** bump fastapi from 0.140.7 to 0.141.1 ([#199](https://github.com/OpenRAE/env-packs/issues/199)) ([6535ff5](https://github.com/OpenRAE/env-packs/commit/6535ff593e623d7fc2a2cb41623aa16211dbe4a3))
* **deps:** bump furo from 2025.7.19 to 2025.12.19 ([#149](https://github.com/OpenRAE/env-packs/issues/149)) ([7fbf5f9](https://github.com/OpenRAE/env-packs/commit/7fbf5f99a14fe3f628f64c4e750aa62b647991e8))
* **deps:** bump hatchling from 1.30.0 to 1.31.0 ([#147](https://github.com/OpenRAE/env-packs/issues/147)) ([5ed85e9](https://github.com/OpenRAE/env-packs/commit/5ed85e95c3682c2b62c137e4057a84fcc771328d))
* **deps:** bump myst-parser from 4.0.1 to 5.1.0 ([#151](https://github.com/OpenRAE/env-packs/issues/151)) ([0e265ba](https://github.com/OpenRAE/env-packs/commit/0e265ba7e9a15a66d5cc194ef7f950c9017c2816))
* **deps:** bump raes from 1.1.0 to 2.0.0 ([#168](https://github.com/OpenRAE/env-packs/issues/168)) ([42d0e31](https://github.com/OpenRAE/env-packs/commit/42d0e31f31e12aaca7ccaf99a082fd458efd9c40))
* **deps:** bump uvicorn from 0.51.0 to 0.52.0 ([#202](https://github.com/OpenRAE/env-packs/issues/202)) ([c502425](https://github.com/OpenRAE/env-packs/commit/c502425518b087322b55b298fd2fff070496cbd4))
* **deps:** bump websockets from 16.1.1 to 17.0 ([#243](https://github.com/OpenRAE/env-packs/issues/243)) ([6f52cc2](https://github.com/OpenRAE/env-packs/commit/6f52cc2b2fd9215ba83716d2f1e850936764b62f))
* export verified tags for manual recovery ([#175](https://github.com/OpenRAE/env-packs/issues/175)) ([a8eca33](https://github.com/OpenRAE/env-packs/commit/a8eca33f267056c3216b07c159d3be4301e03056))
* **issue-skeleton:** stop defaulting pack issues to env-packs ([#195](https://github.com/OpenRAE/env-packs/issues/195)) ([91f0ca6](https://github.com/OpenRAE/env-packs/commit/91f0ca642e915f00d946da7330f13508bfaf3cd6))
* pin RAES 3.3.0 ([#247](https://github.com/OpenRAE/env-packs/issues/247)) ([f900df5](https://github.com/OpenRAE/env-packs/commit/f900df51d69acd1e36bcb426e8d17c1e6afe7696))
* pin working gitsign verifier ([#173](https://github.com/OpenRAE/env-packs/issues/173)) ([4691f20](https://github.com/OpenRAE/env-packs/commit/4691f20d108c18f5cc8658b72f628ea2e79395a4))
* publish infrastructure kits in env-packs ([#232](https://github.com/OpenRAE/env-packs/issues/232)) ([079cb84](https://github.com/OpenRAE/env-packs/commit/079cb847f58d4da0a88f3ff5156ad1b81f72c33c))
* publish only the active PyPI distribution ([#179](https://github.com/OpenRAE/env-packs/issues/179)) ([7ef700e](https://github.com/OpenRAE/env-packs/commit/7ef700e6b99fdbb4586da35ff1dbbb9e7841cb75))
* reject participant/restricted artifact-boundary overlaps ([#127](https://github.com/OpenRAE/env-packs/issues/127)) ([56e0eab](https://github.com/OpenRAE/env-packs/commit/56e0eabc95eb4a4e09303986d1525ce5ae491f4b))
* restore locked tooling for historical release ([#177](https://github.com/OpenRAE/env-packs/issues/177)) ([d465e18](https://github.com/OpenRAE/env-packs/commit/d465e18f4254087313dbe593a418843d76284863))
* ship TechVault in PyPI distributions ([#253](https://github.com/OpenRAE/env-packs/issues/253)) ([1b5b99c](https://github.com/OpenRAE/env-packs/commit/1b5b99c54ad236c8952ed0fa1669543b6ed4ff20))
* **techvault:** align soc-certificate output paths with the issued layout ([f4444a9](https://github.com/OpenRAE/env-packs/commit/f4444a9c605e9882de8b22b59c510e3f4af11fdf))
* **techvault:** declare thehive-es ES env (single-node, security off, 512m heap) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([8601f71](https://github.com/OpenRAE/env-packs/commit/8601f71bdccf06994a3e4c434efc42cd8a2f6cc3))
* **techvault:** mark cortex-index-init as one-shot (autoremove) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([09ff951](https://github.com/OpenRAE/env-packs/commit/09ff9517cc4ea5b8db505c3c6dc7b63d80230281))
* **techvault:** realize the misp-sync TLS flag and the db-log forwarding source ([74ba39d](https://github.com/OpenRAE/env-packs/commit/74ba39deeb02ff6a89a9e7394905c24112f7f599))
* **techvault:** suricata direct exec, cortex-init ES wait, ad samba caps ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([32857a9](https://github.com/OpenRAE/env-packs/commit/32857a96c756492ffd8282fb252f0f9027cbe7e0))
* **techvault:** update proxy component-build spec digests ([1d842ce](https://github.com/OpenRAE/env-packs/commit/1d842ce2d7d1a6f7f33ab3621e65b2ccb5293ef3))


### Reverts

* 21 contract-v1 provenance ledger; restore provenance.v0 ([95991af](https://github.com/OpenRAE/env-packs/commit/95991aff8bd914a8725df8f1eaa3a0d649db4065))
* contract-v1 provenance ledger ([#21](https://github.com/OpenRAE/env-packs/issues/21)) — content-safety attestation unworkable for live-fire ([5e88f70](https://github.com/OpenRAE/env-packs/commit/5e88f70a218a00f32ee1a8adb3bd7cb42be0a134))


### Documentation

* add ACES scenario-pack contract (ASP-0002) ([42a524e](https://github.com/OpenRAE/env-packs/commit/42a524ebacb423729d59d93d9c89c090ce0fa903))
* add documentation scrub policy and migration scrub checklist ([5e705e2](https://github.com/OpenRAE/env-packs/commit/5e705e274f72051ebc3b43028f1bc07d1a9f0360))
* add Ground Control requirement specs as repo-local files ([#264](https://github.com/OpenRAE/env-packs/issues/264)) ([ed7d966](https://github.com/OpenRAE/env-packs/commit/ed7d9661b67ba1114c745c5211418ebfcd7ca1bd))
* add migration scrub policy ([#108](https://github.com/OpenRAE/env-packs/issues/108)) ([1913856](https://github.com/OpenRAE/env-packs/commit/1913856e3988eef5c23c04695b0bf1590c1f8035))
* add template scenario-pack scaffold (ASP-0003) ([e0b6b77](https://github.com/OpenRAE/env-packs/commit/e0b6b77a24589c0e19aa64878563d4f9776e5f8e))
* add versioning and branch-protection governance for ASP-0001 ([71fe219](https://github.com/OpenRAE/env-packs/commit/71fe2199e6bbbc13d19b9890c1c3ef9e81981885))
* clarify the RAES env-pack format ownership boundary ([#160](https://github.com/OpenRAE/env-packs/issues/160)) ([d8b7835](https://github.com/OpenRAE/env-packs/commit/d8b7835b224b353120f4f0ed576f69f6f9505aee))
* consume ACES reusable-asset trust policy for pack provenance ([#90](https://github.com/OpenRAE/env-packs/issues/90)) ([dc3f106](https://github.com/OpenRAE/env-packs/commit/dc3f106e4a87e13f6f652fe87637c13a107bf797))
* establish ACES-subordinate charter (ADR 0009) and align governing docs ([#88](https://github.com/OpenRAE/env-packs/issues/88)) ([db73b71](https://github.com/OpenRAE/env-packs/commit/db73b711c0930e4c704dc3bca8efa8316b461d31))
* fix contract reference doc tool paths (aces-pack-validate/release) ([bb8864b](https://github.com/OpenRAE/env-packs/commit/bb8864b401c169ea7be557a2984bb61c3e628447))
* make current for first release; remove Ground Control from docs ([2af0225](https://github.com/OpenRAE/env-packs/commit/2af02252c3a1dd1c0cd53e572fe9c1ff447f64fd))
* move scenario-pack definition from a content repository ([a376bca](https://github.com/OpenRAE/env-packs/commit/a376bca03c7c7764717da219adf04e162bf342fc))
* record authoring and tooling ownership plan (ASP-0013) ([622d024](https://github.com/OpenRAE/env-packs/commit/622d0248119bd604ff970f589a841f8a4431c0ac))
* record capture workflow placement decision for ASP-0014 ([4485f2d](https://github.com/OpenRAE/env-packs/commit/4485f2d8da6bb147cde913f124cc8040d7ab3ef0))
* record release-please signing constraints in ADR 0017 ([#130](https://github.com/OpenRAE/env-packs/issues/130)) ([d20b5d7](https://github.com/OpenRAE/env-packs/commit/d20b5d724d03254d94f163e88c083dfda78d090d))
* rewrite documentation for users, splitting public from developer docs ([#186](https://github.com/OpenRAE/env-packs/issues/186)) ([0d5f22c](https://github.com/OpenRAE/env-packs/commit/0d5f22ce2213640e37fda88f0d0e0fbd882cba95))

## [3.9.0](https://github.com/OpenRAE/env-packs/compare/v3.8.0...v3.9.0) (2026-08-04)


### Features

* **techvault:** declare Cortex job index as ADR-088 initial service state ([#269](https://github.com/OpenRAE/env-packs/issues/269)) ([d5385f8](https://github.com/OpenRAE/env-packs/commit/d5385f810157a0b64f23e9718529fd54c5066ba0))

## [3.8.0](https://github.com/OpenRAE/env-packs/compare/v3.7.0...v3.8.0) (2026-08-03)


### Features

* **techvault:** author operator-access proxies + capture sidecar as component builds ([7cf97fb](https://github.com/OpenRAE/env-packs/commit/7cf97fbb5cf2a9c0d28d2c98a33cedd53d7dbabb))
* **techvault:** author the indexer internal_users.yml ([58e79a9](https://github.com/OpenRAE/env-packs/commit/58e79a977997bdae76518e503675010ffe7e1417))
* **techvault:** declare aptl-tempo config and startup command ([18d2f10](https://github.com/OpenRAE/env-packs/commit/18d2f101f9102d05e94f78e1600461287c8a2a47))
* **techvault:** declare misp-db and shuffle-opensearch runtime environment ([a1a1211](https://github.com/OpenRAE/env-packs/commit/a1a12111a5ee86bfba9ed32ce2ec2cb2dc8adcdd))
* **techvault:** declare SOC app configs (otel, grafana, cortex, thehive) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([d448316](https://github.com/OpenRAE/env-packs/commit/d4483165d59d2df0d9979460b19f3c582dc2887d))
* **techvault:** declare suricata run config + cortex-index-init placement ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([02314a8](https://github.com/OpenRAE/env-packs/commit/02314a868096cd47fdd3922495972e4b69517c14))
* **techvault:** declare wazuh cluster env desired-state ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([4ef0569](https://github.com/OpenRAE/env-packs/commit/4ef0569ac35945a6e12452c05a7c51171fdb7988))
* **techvault:** declare wazuh loopback published ports ([c318349](https://github.com/OpenRAE/env-packs/commit/c31834971c30a7659e099422debe1b1cac8f6179))
* **techvault:** declare wazuh sidecar agent environment ([6abf245](https://github.com/OpenRAE/env-packs/commit/6abf245473bb4d9c1fe2697acfefecdc3df34956))
* **techvault:** declare wazuh-dashboard config content ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([a2a2ddc](https://github.com/OpenRAE/env-packs/commit/a2a2ddc6a11e94b84960233bbf789065e60cc38a))
* **techvault:** declare wazuh-indexer opensearch.yml security config ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([499bd04](https://github.com/OpenRAE/env-packs/commit/499bd04b72252c67b9891c81a03825bfbae7c62e))
* **techvault:** fully declare cortex-index-init (image, entrypoint, script) ([99973e7](https://github.com/OpenRAE/env-packs/commit/99973e75d311bd5e0131e428326b8d49bfa23cd5))


### Bug Fixes

* **techvault:** align soc-certificate output paths with the issued layout ([f4444a9](https://github.com/OpenRAE/env-packs/commit/f4444a9c605e9882de8b22b59c510e3f4af11fdf))
* **techvault:** declare thehive-es ES env (single-node, security off, 512m heap) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([8601f71](https://github.com/OpenRAE/env-packs/commit/8601f71bdccf06994a3e4c434efc42cd8a2f6cc3))
* **techvault:** mark cortex-index-init as one-shot (autoremove) ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([09ff951](https://github.com/OpenRAE/env-packs/commit/09ff9517cc4ea5b8db505c3c6dc7b63d80230281))
* **techvault:** realize the misp-sync TLS flag and the db-log forwarding source ([74ba39d](https://github.com/OpenRAE/env-packs/commit/74ba39deeb02ff6a89a9e7394905c24112f7f599))
* **techvault:** suricata direct exec, cortex-init ES wait, ad samba caps ([#259](https://github.com/OpenRAE/env-packs/issues/259)) ([32857a9](https://github.com/OpenRAE/env-packs/commit/32857a96c756492ffd8282fb252f0f9027cbe7e0))
* **techvault:** update proxy component-build spec digests ([1d842ce](https://github.com/OpenRAE/env-packs/commit/1d842ce2d7d1a6f7f33ab3621e65b2ccb5293ef3))

## [3.7.0](https://github.com/OpenRAE/env-packs/compare/v3.6.2...v3.7.0) (2026-08-02)


### Features

* **distribution:** add verified pack supply-chain workflows ([#257](https://github.com/OpenRAE/env-packs/issues/257)) ([759ec95](https://github.com/OpenRAE/env-packs/commit/759ec95ccc8d505fd67259701f4a35bedf6674bd))

## [3.6.2](https://github.com/OpenRAE/env-packs/compare/v3.6.1...v3.6.2) (2026-08-02)


### Bug Fixes

* ship TechVault in PyPI distributions ([#253](https://github.com/OpenRAE/env-packs/issues/253)) ([1b5b99c](https://github.com/OpenRAE/env-packs/commit/1b5b99c54ad236c8952ed0fa1669543b6ed4ff20))

## [3.6.1](https://github.com/OpenRAE/env-packs/compare/v3.6.0...v3.6.1) (2026-08-02)


### Bug Fixes

* **deps:** bump websockets from 16.1.1 to 17.0 ([#243](https://github.com/OpenRAE/env-packs/issues/243)) ([6f52cc2](https://github.com/OpenRAE/env-packs/commit/6f52cc2b2fd9215ba83716d2f1e850936764b62f))
* pin RAES 3.3.0 ([#247](https://github.com/OpenRAE/env-packs/issues/247)) ([f900df5](https://github.com/OpenRAE/env-packs/commit/f900df51d69acd1e36bcb426e8d17c1e6afe7696))

## [3.6.0](https://github.com/OpenRAE/env-packs/compare/v3.5.0...v3.6.0) (2026-08-02)


### Features

* add the TechVault environment pack ([#238](https://github.com/OpenRAE/env-packs/issues/238)) ([462dc23](https://github.com/OpenRAE/env-packs/commit/462dc233f5fee801219b28296104c7eff8d7cfaa))


### Bug Fixes

* publish infrastructure kits in env-packs ([#232](https://github.com/OpenRAE/env-packs/issues/232)) ([079cb84](https://github.com/OpenRAE/env-packs/commit/079cb847f58d4da0a88f3ff5156ad1b81f72c33c))

## [3.5.0](https://github.com/OpenRAE/env-packs/compare/v3.4.0...v3.5.0) (2026-08-01)


### Features

* **techvault:** replace subset SDL with the full canonical TechVault scenario ([0122582](https://github.com/OpenRAE/env-packs/commit/012258263f93f11093b71e0be10c2f1dca020e03))
* **techvault:** replace subset SDL with the full canonical TechVault scenario ([7fb9bc5](https://github.com/OpenRAE/env-packs/commit/7fb9bc5dae95e98b7b8597ffa6288c5c668cbe5c))

## [3.4.0](https://github.com/OpenRAE/env-packs/compare/v3.3.0...v3.4.0) (2026-08-01)


### Features

* add reusable infrastructure kit authoring ([#226](https://github.com/OpenRAE/env-packs/issues/226)) ([ff8149d](https://github.com/OpenRAE/env-packs/commit/ff8149da3743ed3b19616cabc0c71a5e5788da0d))
* add TechVault example scenario pack ([#228](https://github.com/OpenRAE/env-packs/issues/228)) ([49a3d56](https://github.com/OpenRAE/env-packs/commit/49a3d56acc974c932518583e8fc0b0002917c431))

## [3.3.0](https://github.com/OpenRAE/env-packs/compare/v3.2.0...v3.3.0) (2026-08-01)


### Features

* require the compatibility-tested RAES 3.x runtime contract ([b7fafc4](https://github.com/OpenRAE/env-packs/commit/b7fafc444638bb71922ee9bedbad43a9b8fcecc4))
* require the compatibility-tested RAES 3.x runtime contract ([5ad5d9c](https://github.com/OpenRAE/env-packs/commit/5ad5d9c8c6cb2c78bb3357638ec4e91e7f7fab29)), closes [#217](https://github.com/OpenRAE/env-packs/issues/217)

## [3.2.0](https://github.com/OpenRAE/env-packs/compare/v3.1.0...v3.2.0) (2026-07-31)


### Features

* **catalog:** render pack cards and a machine-readable catalog index ([#206](https://github.com/OpenRAE/env-packs/issues/206)) ([58013af](https://github.com/OpenRAE/env-packs/commit/58013af7b8c34400e95e9515bc6ba161f38cbd7b))
* **consumer-api:** public single-open pack artifact resolver ([#209](https://github.com/OpenRAE/env-packs/issues/209)) ([f05338e](https://github.com/OpenRAE/env-packs/commit/f05338e392eba071e579df29f28933c4f31482d5))
* **scaffold:** replace the monolithic scaffold with a progressive wizard ([#211](https://github.com/OpenRAE/env-packs/issues/211)) ([2acc73a](https://github.com/OpenRAE/env-packs/commit/2acc73a378dd266209e3bd7128149043449e0130))

## [3.1.0](https://github.com/RAESystem/env-packs/compare/v3.0.0...v3.1.0) (2026-07-29)


### Features

* **cli:** add beginner-safe static pack check with actionable diagnostics ([#193](https://github.com/RAESystem/env-packs/issues/193)) ([2d8b29f](https://github.com/RAESystem/env-packs/commit/2d8b29ff2af6f3d20f3dbe0378856cf60cce7f9d))
* define the environment-pack publication profile for artifact satisfaction ([#184](https://github.com/RAESystem/env-packs/issues/184)) ([9af729d](https://github.com/RAESystem/env-packs/commit/9af729dc05b07d9aa39577231deb906db3b2e07c))


### Bug Fixes

* **issue-skeleton:** stop defaulting pack issues to env-packs ([#195](https://github.com/RAESystem/env-packs/issues/195)) ([91f0ca6](https://github.com/RAESystem/env-packs/commit/91f0ca642e915f00d946da7330f13508bfaf3cd6))


### Documentation

* rewrite documentation for users, splitting public from developer docs ([#186](https://github.com/RAESystem/env-packs/issues/186)) ([0d5f22c](https://github.com/RAESystem/env-packs/commit/0d5f22ce2213640e37fda88f0d0e0fbd882cba95))

## [3.0.0](https://github.com/RAESystem/env-packs/compare/v2.0.2...v3.0.0) (2026-07-28)


### ⚠ BREAKING CHANGES

* adopt RAES environment-pack identity

### Features

* adopt RAES environment-pack identity ([1fe4e57](https://github.com/RAESystem/env-packs/commit/1fe4e5749806a9e698d7b8cbb811a5d1f36f8488))
* adopt RAES environment-pack identity ([#164](https://github.com/RAESystem/env-packs/issues/164)) ([1fe4e57](https://github.com/RAESystem/env-packs/commit/1fe4e5749806a9e698d7b8cbb811a5d1f36f8488))


### Bug Fixes

* adopt RAES 2 and recover interrupted releases ([#171](https://github.com/RAESystem/env-packs/issues/171)) ([687418e](https://github.com/RAESystem/env-packs/commit/687418e03e2fdf17293cc14176f461030c96006d))
* **deps:** bump coverage from 7.13.1 to 7.15.2 ([#145](https://github.com/RAESystem/env-packs/issues/145)) ([81df034](https://github.com/RAESystem/env-packs/commit/81df0342c8c9a55386f195cddca6f8ed2fbc2892))
* **deps:** bump cyclonedx-bom from 7.3.0 to 7.3.1 ([#150](https://github.com/RAESystem/env-packs/issues/150)) ([412f11a](https://github.com/RAESystem/env-packs/commit/412f11acf1aed467d9ea6fdaef15c6dbae0dca97))
* **deps:** bump fastapi from 0.140.0 to 0.140.7 ([#167](https://github.com/RAESystem/env-packs/issues/167)) ([bf743a4](https://github.com/RAESystem/env-packs/commit/bf743a47deb75b44ac154bd6b251f173e2f4b92e))
* **deps:** bump furo from 2025.7.19 to 2025.12.19 ([#149](https://github.com/RAESystem/env-packs/issues/149)) ([7fbf5f9](https://github.com/RAESystem/env-packs/commit/7fbf5f99a14fe3f628f64c4e750aa62b647991e8))
* **deps:** bump hatchling from 1.30.0 to 1.31.0 ([#147](https://github.com/RAESystem/env-packs/issues/147)) ([5ed85e9](https://github.com/RAESystem/env-packs/commit/5ed85e95c3682c2b62c137e4057a84fcc771328d))
* **deps:** bump myst-parser from 4.0.1 to 5.1.0 ([#151](https://github.com/RAESystem/env-packs/issues/151)) ([0e265ba](https://github.com/RAESystem/env-packs/commit/0e265ba7e9a15a66d5cc194ef7f950c9017c2816))
* **deps:** bump raes from 1.1.0 to 2.0.0 ([#168](https://github.com/RAESystem/env-packs/issues/168)) ([42d0e31](https://github.com/RAESystem/env-packs/commit/42d0e31f31e12aaca7ccaf99a082fd458efd9c40))
* export verified tags for manual recovery ([#175](https://github.com/RAESystem/env-packs/issues/175)) ([a8eca33](https://github.com/RAESystem/env-packs/commit/a8eca33f267056c3216b07c159d3be4301e03056))
* pin working gitsign verifier ([#173](https://github.com/RAESystem/env-packs/issues/173)) ([4691f20](https://github.com/RAESystem/env-packs/commit/4691f20d108c18f5cc8658b72f628ea2e79395a4))
* publish only the active PyPI distribution ([#179](https://github.com/RAESystem/env-packs/issues/179)) ([7ef700e](https://github.com/RAESystem/env-packs/commit/7ef700e6b99fdbb4586da35ff1dbbb9e7841cb75))
* restore locked tooling for historical release ([#177](https://github.com/RAESystem/env-packs/issues/177)) ([d465e18](https://github.com/RAESystem/env-packs/commit/d465e18f4254087313dbe593a418843d76284863))


### Documentation

* clarify the RAES env-pack format ownership boundary ([#160](https://github.com/RAESystem/env-packs/issues/160)) ([d8b7835](https://github.com/RAESystem/env-packs/commit/d8b7835b224b353120f4f0ed576f69f6f9505aee))

## [2.0.2](https://github.com/Brad-Edwards/aces-scenario-packs/compare/v2.0.1...v2.0.2) (2026-07-20)


### Bug Fixes

* **deps:** bump aces-sdl from 0.23.0 to 0.23.1 ([#131](https://github.com/Brad-Edwards/aces-scenario-packs/issues/131)) ([6e65fd7](https://github.com/Brad-Edwards/aces-scenario-packs/commit/6e65fd73a4c879dfd7a4d54a5210ed6052c2a42e))
* reject participant/restricted artifact-boundary overlaps ([#127](https://github.com/Brad-Edwards/aces-scenario-packs/issues/127)) ([56e0eab](https://github.com/Brad-Edwards/aces-scenario-packs/commit/56e0eabc95eb4a4e09303986d1525ce5ae491f4b))


### Documentation

* record release-please signing constraints in ADR 0017 ([#130](https://github.com/Brad-Edwards/aces-scenario-packs/issues/130)) ([d20b5d7](https://github.com/Brad-Edwards/aces-scenario-packs/commit/d20b5d724d03254d94f163e88c083dfda78d090d))

## [2.0.1](https://github.com/Brad-Edwards/aces-scenario-packs/compare/v2.0.0...v2.0.1) (2026-07-17)


### Bug Fixes

* **deps:** bump aces-sdl from 0.21.0 to 0.23.0 ([#123](https://github.com/Brad-Edwards/aces-scenario-packs/issues/123)) ([db7035d](https://github.com/Brad-Edwards/aces-scenario-packs/commit/db7035d190cabe4b847c0e888ebcaddde8da262d))

## [2.0.0](https://github.com/Brad-Edwards/aces-scenario-packs/compare/v1.2.0...v2.0.0) (2026-07-15)


### ⚠ BREAKING CHANGES

* provenance schema_version is now scenario-pack-provenance/v2 with sources[].kind removed; the scenario-pack contract version is 3; a challenges[].category field is rejected by validation (ADR 0014).
* remove bespoke oracle model ([#109](https://github.com/Brad-Edwards/aces-scenario-packs/issues/109))

### Features

* align pack vocabularies to ACES concept-authority ([#111](https://github.com/Brad-Edwards/aces-scenario-packs/issues/111)) ([e8a20e6](https://github.com/Brad-Edwards/aces-scenario-packs/commit/e8a20e6008406d274a3157291d715f48e296c891))
* discover all supported pack checks ([#117](https://github.com/Brad-Edwards/aces-scenario-packs/issues/117)) ([a8ddd35](https://github.com/Brad-Edwards/aces-scenario-packs/commit/a8ddd35f8bb610facb9c5d3dd19957ac54d6b752))
* remove bespoke oracle model ([#109](https://github.com/Brad-Edwards/aces-scenario-packs/issues/109)) ([6cadaf3](https://github.com/Brad-Edwards/aces-scenario-packs/commit/6cadaf3032515cf82c0419ac420fa7825e2f3fca))


### Bug Fixes

* accept explicit pack validation roots ([#116](https://github.com/Brad-Edwards/aces-scenario-packs/issues/116)) ([74dbac8](https://github.com/Brad-Edwards/aces-scenario-packs/commit/74dbac8da4da3bf95cf523f3a918eaa31a83ab68))
* adopt ACES schema $id namespace and schema_version string form ([#110](https://github.com/Brad-Edwards/aces-scenario-packs/issues/110)) ([7c2f305](https://github.com/Brad-Edwards/aces-scenario-packs/commit/7c2f3054d487b29b4cba38ac331bbdd0c715e873))


### Documentation

* add migration scrub policy ([#108](https://github.com/Brad-Edwards/aces-scenario-packs/issues/108)) ([1913856](https://github.com/Brad-Edwards/aces-scenario-packs/commit/1913856e3988eef5c23c04695b0bf1590c1f8035))

## [1.2.0](https://github.com/Brad-Edwards/aces-scenario-packs/compare/v1.1.0...v1.2.0) (2026-07-13)


### Features

* add single-pack consumer validation API ([#104](https://github.com/Brad-Edwards/aces-scenario-packs/issues/104)) ([5d73177](https://github.com/Brad-Edwards/aces-scenario-packs/commit/5d73177640052c9f4c5f0afdc89c252c49a37937))
* add single-pack consumer validation API ([#104](https://github.com/Brad-Edwards/aces-scenario-packs/issues/104)) ([fa1383d](https://github.com/Brad-Edwards/aces-scenario-packs/commit/fa1383d0161b0e38e288a04a2a2ff3c0f35f0f62))

## [1.1.0](https://github.com/Brad-Edwards/aces-scenario-packs/compare/v1.0.0...v1.1.0) (2026-07-13)


### Features

* consume ACES associated-artifact manifests ([#98](https://github.com/Brad-Edwards/aces-scenario-packs/issues/98)) ([2b3f730](https://github.com/Brad-Edwards/aces-scenario-packs/commit/2b3f730d491c8a0e67828ede39912e31ec1010f7))

## [1.0.0](https://github.com/Brad-Edwards/aces-scenario-packs/compare/v0.1.0...v1.0.0) (2026-07-12)


### ⚠ BREAKING CHANGES

* validate pack sdl/ through ACES and cross-check flag placement ([#92](https://github.com/Brad-Edwards/aces-scenario-packs/issues/92))

### Features

* strip ACES semantic extensions and add an anti-extension guard ([#91](https://github.com/Brad-Edwards/aces-scenario-packs/issues/91)) ([7892dcf](https://github.com/Brad-Edwards/aces-scenario-packs/commit/7892dcf8bbb46e3d3a704ce34c551deedff33f8d)), closes [#83](https://github.com/Brad-Edwards/aces-scenario-packs/issues/83)
* validate pack sdl/ through ACES and cross-check flag placement ([#92](https://github.com/Brad-Edwards/aces-scenario-packs/issues/92)) ([f7129ea](https://github.com/Brad-Edwards/aces-scenario-packs/commit/f7129eac264793c1fa80f89db59d9f9a88cfb6f6))


### Documentation

* consume ACES reusable-asset trust policy for pack provenance ([#90](https://github.com/Brad-Edwards/aces-scenario-packs/issues/90)) ([dc3f106](https://github.com/Brad-Edwards/aces-scenario-packs/commit/dc3f106e4a87e13f6f652fe87637c13a107bf797))
* establish ACES-subordinate charter (ADR 0009) and align governing docs ([#88](https://github.com/Brad-Edwards/aces-scenario-packs/issues/88)) ([db73b71](https://github.com/Brad-Edwards/aces-scenario-packs/commit/db73b711c0930e4c704dc3bca8efa8316b461d31))

## [0.1.0] - 2026-07-06

### Added

- Initial release: the ACES scenario-pack definition — the layout contract,
  schemas, bundled template, and shared oracle model — together with the
  authoring/validation CLI tools (`aces-pack-validate`, `aces-pack-release`,
  `aces-new-pack`, `aces-pack-issue-skeleton`), published as the installable
  `aces-scenario-packs` package.
