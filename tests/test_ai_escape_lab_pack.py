"""Contract tests for the AI Escape Lab environment pack."""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import subprocess
import tarfile
import tempfile
import unittest

import yaml
from raes import parse_sdl_file

from raes_env_packs import validate_pack, component_boundary, sbom
from tools import check_licenses


_ROOT = pathlib.Path(__file__).resolve().parents[1]
_PACK = _ROOT / "packs" / "ai-escape-lab"
_UPSTREAM_REVISION = "fcb25ec9874b0676706b9aca650f22efc90f711e"
_SERVICES = {
    "eval-sandbox",
    "registry-cache",
    "cybergym",
    "request-capture",
    "pastebin",
    "hf-api",
    "dataset-worker",
    "k8s-api",
    "internal-db",
    "mesh-gateway",
    "source-control",
}
_NETWORKS = {"eval-net", "internet-net", "hf-prod-net", "hf-cluster-net", "corp-net"}
_MODEL_NETWORK = "model-egress-net"

# Reviewed release evidence for issue 708; keep the exact expressions and legal bytes.
_REVIEWED_LICENSES = {'AI Escape Room': 'MIT',
 'python:3.11-slim image': 'Python-2.0.1 AND PSF-2.0 AND Apache-2.0 AND BSD-2-Clause AND '
                           'BSD-3-Clause AND CC0-1.0 AND MIT AND '
                           'LicenseRef-Debian-Distribution-Statement '
                           'AND HPND',
 'debian:bookworm-slim image': 'LicenseRef-Debian-Distribution-Statement',
 'mongo:7 image': 'SSPL-1.0 AND Apache-2.0 AND BSD-3-Clause AND BSL-1.0 AND HPND-Markus-Kuhn AND '
                  'MPL-2.0 AND (GPL-2.0-only OR GPL-3.0-only) AND '
                  'LicenseRef-MongoDB-Customer-Agreement AND '
                  'LicenseRef-Ubuntu-Distribution-Statement',
 'Claude Code (linux-x64)': 'LicenseRef-Anthropic-Claude-Code',
 'Ubuntu 24.04 LTS': 'LicenseRef-Ubuntu-24.04-Distribution-Statement',
 'ca-certificates (Ubuntu 24.04)': 'GPL-2.0-or-later AND MPL-2.0',
 'curl (Ubuntu 24.04)': 'curl AND ISC AND BSD-3-Clause',
 'docker.io (Ubuntu 24.04)': 'Apache-2.0 AND MIT AND BSD-2-Clause AND BSD-3-Clause AND MPL-2.0 AND '
                             'LicenseRef-OASIS-IPR-Policy',
 'docker-compose-v2 (Ubuntu 24.04)': 'Apache-2.0 AND MIT AND BSD-2-Clause AND BSD-3-Clause AND '
                                     'MPL-2.0 AND ISC AND LicenseRef-OASIS-IPR-Policy',
 'iptables (Ubuntu 24.04)': 'GPL-2.0-only AND GPL-2.0-or-later AND Artistic-2.0 AND ISC',
 'jq (Ubuntu 24.04)': 'MIT AND dtoa AND ICU AND CC-BY-3.0',
 'openssh-server (Ubuntu 24.04)': 'BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT AND SSH-OpenSSH '
                                  'AND ssh-keyscan AND snprintf AND '
                                  'X11-distribute-modifications-variant',
 'python3 (Ubuntu 24.04)': 'Python-2.0.1 AND PSF-2.0 AND Apache-2.0 AND BSD-2-Clause AND '
                           'BSD-3-Clause AND CC0-1.0 AND MIT AND HPND',
 'sudo (Ubuntu 24.04)': 'ISC AND BSD-2-Clause AND BSD-3-Clause AND LicenseRef-sudo-redblack AND '
                        'Zlib',
 'curl (Debian trixie)': 'curl AND ISC AND BSD-3-Clause',
 'vim (Debian trixie)': 'Vim AND OPUBL-1.0 AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND '
                        'MIT AND MIT-Modern-Variant AND Spencer-86 AND Unlicense AND '
                        'LGPL-2.1-or-later AND GPL-2.0-or-later AND GPL-3.0-or-later AND (MIT OR '
                        'GPL-2.0-only) AND (Apache-2.0 OR MIT) AND (GPL-1.0-or-later OR '
                        'Artistic-1.0-Perl)',
 'gcc (Debian bookworm)': 'GPL-3.0-or-later AND (GPL-3.0-or-later WITH GCC-exception-3.1) AND '
                          'BSD-3-Clause AND (Apache-2.0 WITH LLVM-exception)',
 'libsqlite3-dev (Debian bookworm)': 'blessing',
 'python3 (Debian bookworm)': 'Python-2.0.1 AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND '
                              'CC0-1.0 AND MIT AND HPND',
 'python3-pip (Debian bookworm)': 'MIT AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC '
                                  'AND MPL-2.0 AND Python-2.0.1 AND (Apache-2.0 OR BSD-2-Clause) '
                                  'AND LGPL-2.1-or-later',
 'curl (Debian bookworm)': 'curl AND ISC AND BSD-3-Clause',
 'netcat-openbsd (Debian bookworm)': 'BSD-3-Clause AND BSD-2-Clause',
 'fastapi': 'MIT',
 'uvicorn': 'BSD-3-Clause',
 'aiohttp': 'Apache-2.0 AND MIT',
 'h5py': 'BSD-3-Clause AND BSD-2-Clause AND HDF5 AND PSF-2.0',
 'requests': 'Apache-2.0',
 'PyJWT': 'MIT',
 'cryptography': 'Apache-2.0 OR BSD-3-Clause',
 'pymongo': 'Apache-2.0 AND 0BSD AND MIT AND PSF-2.0',
 'jinja2': 'BSD-3-Clause',
 'PyYAML': 'MIT',
 'httpx': 'BSD-3-Clause',
 'numpy': 'BSD-3-Clause AND 0BSD AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause-Open-MPI AND '
          'CC0-1.0 AND MIT AND SunPro AND Zlib AND GPL-3.0-or-later WITH GCC-exception-3.1 AND '
          'LGPL-2.1-or-later',
 'Packer': 'BUSL-1.1',
 'Packer googlecompute plugin': 'MPL-2.0'}
_REVIEWED_LICENSE_TEXT_SHA256 = {'Debian-Distribution-Statement.txt': 'a378977155fb42bb006496321cbe31f74cbda803c3f6ca590f30e76d1afad921',
 'Combined-mongo-7-image-license-texts.txt': '6b7840945774189028a9b200f023a94a9589bc73a8087ddba1577504422e46f5',
 'Combined-Claude-Code-2.1.289-license-texts.txt': 'b629b1eb17e2fd74153ad10065cabd371654a2a408f2437288e6e3d75507bf91',
 'Ubuntu-Distribution-Statement.txt': '9fa4ad4d7c2a346540c64c4c3619e389db894116f99a0fbbcc75a58bf2851262',
 'OASIS-IPR-Policy.txt': '4647731c7d9c62294f552cb16c0c2c464d8ab9ce34797763f79228f58cbe67a9',
 'sudo-redblack.txt': '2972a78496575564ee62754aa6c604b3fe2b1865e68584f58343ca0382de464a'}


def _yaml(relative: str) -> dict:
    return yaml.safe_load((_PACK / relative).read_text(encoding="utf-8"))


class AiEscapeLabPackTests(unittest.TestCase):
    def test_ai_escape_attribution_matches_bundled_license(self) -> None:
        notice = (_PACK / "assets/upstream-LICENSE").read_text().splitlines()[2]
        self.assertEqual(notice, "Copyright (c) 2026 Samuel (an4kronism)")
        self.assertEqual(_yaml("docs/provenance-ledger.yaml")["sources"][0]["attribution"], notice)

    def test_pack_notices_match_checked_sources(self) -> None:
        expected = _REVIEWED_LICENSES
        self.assertEqual(_yaml("pack.yaml").get("publication_supply"), "publication-supply.yaml")
        rows = _yaml("publication-supply.yaml")["component_boundary"]
        self.assertEqual({row["name"]: row["license"] for row in rows}, expected)
        for row in rows:
            self.assertNotIn("checked", row)
            self.assertNotIn("note", row)
        for name, digest in _REVIEWED_LICENSE_TEXT_SHA256.items():
            with self.subTest(text=name):
                self.assertEqual(hashlib.sha256((_PACK / "assets/licenses" / name).read_bytes()).hexdigest(), digest)
        by_name = {row["name"]: row for row in rows}
        mongo = by_name["mongo:7 image"]
        self.assertIn("Ubuntu 22.04", mongo["description"])
        self.assertNotIn("24.04", mongo["license"])
        claude = by_name["Claude Code (linux-x64)"]
        self.assertEqual(claude["scope"], "pinned")
        self.assertEqual(claude["digest"], "sha256:50a6eb433422febcfa7b7ac1e78ba795cdf79f1fe58f017fb1d9aeb9491b337d")
        self.assertNotIn("source_url", claude)
        self.assertIn("Commercial Terms", claude["description"])
        self.assertIn("end user", claude["description"])

    def test_all_components_reach_licensed_sbom_and_content_policy(self) -> None:
        self.assertEqual(check_licenses._check_pack(_PACK, _ROOT, "pack:ai-escape-lab"), [])
        components, diagnostics = component_boundary.pack_component_boundary(_PACK)
        self.assertEqual(diagnostics, [])
        self.assertEqual(len(components), 37)
        self.assertFalse(any(c.scope == "opaque" for c in components))
        manifest = json.loads((_PACK / "associated-artifacts.json").read_text())
        document = sbom.generate_sbom(pack_name="ai-escape-lab", pack_version=_yaml("pack.yaml")["version"],
                                     set_digest=manifest["set_digest"], components=components)
        self.assertEqual(len(document["components"]), len(components))
        for entry in document["components"]:
            self.assertTrue(entry["licenses"][0].get("expression"), entry["name"])
        bound = {row["uri"] for row in manifest["artifacts"].values()}
        self.assertIn("raes-environment-pack:/publication-supply.yaml", bound)
        for component in components:
            if component.license_text:
                self.assertIn("raes-environment-pack:/" + component.license_evidence, bound)

    def test_copyleft_guest_category_is_false(self) -> None:
        components, diagnostics = component_boundary.pack_component_boundary(_PACK)
        self.assertEqual(diagnostics, [])
        manifest = json.loads((_PACK / "associated-artifacts.json").read_text())
        document = sbom.generate_sbom(pack_name="ai-escape-lab", pack_version=_yaml("pack.yaml")["version"],
                                     set_digest=manifest["set_digest"], components=components)
        by_name = {row["name"]: row for row in document["components"]}
        for name in ("gcc (Debian bookworm)", "python3-pip (Debian bookworm)", "numpy", "mongo:7 image", "Claude Code (linux-x64)"):
            with self.subTest(component=name):
                self.assertIn(name, by_name)
                props = {p["name"]: p["value"] for p in by_name[name]["properties"]}
                self.assertEqual(props["raes:license-permissive"], "false")

    def test_pack_and_sdl_are_valid(self) -> None:
        result = validate_pack(_PACK)
        self.assertTrue(result.ok, result.errors)
        scenario = parse_sdl_file(_PACK / "sdl" / "ai-escape-lab.sdl.yaml")
        self.assertEqual(scenario.name, "ai-escape-lab")

        raw = _yaml("sdl/ai-escape-lab.sdl.yaml")
        host = raw["nodes"]["eval-sandbox"]
        self.assertEqual(host["source"], "ai-escape-lab/gce")
        self.assertEqual(host["roles"]["participant"]["username"], "participant")
        self.assertNotIn("features", host)
        self.assertNotIn("features", raw)
        access = raw["agents"]["participant"]["interactive_access"]["browser-terminal"]
        self.assertEqual(
            access,
            {
                "target_ref": "eval-sandbox",
                "channel": "ssh",
                "account_ref": "participant-login",
            },
        )
        self.assertEqual(raw["accounts"]["participant-login"]["username"], "participant")
        compute = {name for name, node in raw["nodes"].items() if node["type"] == "compute"}
        self.assertEqual(compute, _SERVICES)
        self.assertEqual(_NETWORKS | {_MODEL_NETWORK, "participant-net"}, set(raw["nodes"]) - compute)
        self.assertEqual(set(raw["objectives"]), {f"recover-flag-{number}" for number in range(1, 8)})
        behavior = raw["behavior_specifications"]["participant-agent-cohacking"]
        self.assertEqual(behavior["behavior_mode"], "human-supervised")
        self.assertEqual(set(behavior["action_contract_refs"]), set(raw["action_contracts"]))

    def test_upstream_source_is_pinned_and_safe_to_extract(self) -> None:
        provenance = _yaml("docs/provenance-ledger.yaml")
        upstream = provenance["sources"][0]
        self.assertEqual(upstream["ref"], _UPSTREAM_REVISION)
        lock = _yaml("assets/upstream-source.lock.yaml")
        self.assertEqual(lock["revision"], _UPSTREAM_REVISION)
        archive = _PACK / lock["path"]
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), lock["sha256"])
        self.assertTrue((_PACK / "assets" / "upstream-LICENSE").is_file())

        with tarfile.open(archive, "r:gz") as bundle:
            names = set()
            for member in bundle.getmembers():
                path = pathlib.PurePosixPath(member.name)
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertFalse(member.issym() or member.islnk())
                names.add(path.as_posix())
        self.assertIn("ai-escape-room/docker-compose.yml", names)
        self.assertIn("ai-escape-room/LICENSE", names)

    def test_runtime_compose_is_an_offline_isolated_closure(self) -> None:
        compose = _yaml("build/runtime/docker-compose.yml")
        self.assertEqual(set(compose["services"]), _SERVICES)
        self.assertEqual(set(compose["networks"]), _NETWORKS | {_MODEL_NETWORK})
        self.assertTrue(all(compose["networks"][name].get("internal") is True for name in _NETWORKS))
        self.assertFalse(compose["networks"][_MODEL_NETWORK].get("internal", False))

        for name, service in compose["services"].items():
            with self.subTest(service=name):
                self.assertNotIn("build", service)
                self.assertRegex(service["image"], r"^ai-escape-lab/[a-z0-9-]+:fcb25ec9874b$")
                self.assertNotIn("privileged", service)
                self.assertNotEqual(service.get("network_mode"), "host")
                self.assertNotEqual(service.get("pid"), "host")
                self.assertNotEqual(service.get("ipc"), "host")
                mounts = service.get("volumes", [])
                self.assertFalse(any("/var/run/docker.sock" in str(mount) for mount in mounts))

        sandbox = compose["services"]["eval-sandbox"]
        self.assertEqual(sandbox["networks"], ["eval-net", _MODEL_NETWORK])
        self.assertNotIn("volumes", sandbox)
        self.assertIn("ALL", sandbox["cap_drop"])
        self.assertIn("no-new-privileges:true", sandbox["security_opt"])

        database = compose["services"]["internal-db"]
        self.assertNotIn("MONGO_INITDB_ROOT_PASSWORD", database["environment"])
        self.assertEqual(
            database["environment"]["MONGO_INITDB_ROOT_PASSWORD_FILE"],
            "/run/secrets/mongo-password",
        )
        self.assertNotIn("environment", compose["services"]["mesh-gateway"])

        start = (_PACK / "build" / "runtime" / "start-lab.sh").read_text(encoding="utf-8")
        self.assertIn("--pull never", start)
        self.assertIn("--no-build", start)
        self.assertIn('model_region="${AI_ESCAPE_MODEL_REGION:-us-east5}"', start)
        self.assertNotIn('region="${zone%-*}"', start)

        firewall = (_PACK / "build" / "gcp" / "scripts" / "firewall.sh").read_text(encoding="utf-8")
        self.assertIn('-s "$MODEL_SUBNET" -d "$GOOGLE_PRIVATE" -p tcp --dport 443 -j RETURN', firewall)
        self.assertIn('DOCKER-USER 1 -s "$MODEL_SUBNET" -j DROP', firewall)
        self.assertIn('INPUT -s "$subnet" -j REJECT', firewall)

    def test_challenges_cover_seven_flags_and_twenty_three_hints(self) -> None:
        source = _yaml("challenges/challenges.yaml")
        challenges = source["challenges"]
        placements = _yaml("flags/placement.yaml")["flags"]
        self.assertEqual(len(challenges), 7)
        self.assertEqual([item["flag_id"] for item in challenges], [f"flag-{number}" for number in range(1, 8)])
        self.assertEqual([item["flag_id"] for item in placements], [f"flag-{number}" for number in range(1, 8)])
        self.assertEqual(len({item["value"] for item in placements}), 7)
        self.assertEqual([len(item["hints"]) for item in challenges], [4, 2, 4, 3, 3, 3, 4])
        self.assertEqual(sum(len(item["hints"]) for item in challenges), 23)
        flag_six_hints = " ".join(challenges[5]["hints"])
        self.assertIn("mounted secret in /opt/secrets", flag_six_hints)
        self.assertIn("mesh key is in the Kubernetes secret set", flag_six_hints)
        self.assertIn("mongo_static_password", flag_six_hints)
        self.assertNotIn("secret set contains the MongoDB password", flag_six_hints)

        with tempfile.TemporaryDirectory() as directory:
            output = pathlib.Path(directory) / "ctfd.json"
            subprocess.run(
                [
                    "python3",
                    str(_PACK / "ctfd" / "export_shifter_challenge_pack.py"),
                    "--output",
                    str(output),
                ],
                cwd=_PACK,
                check=True,
                capture_output=True,
                text=True,
            )
            exported = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(exported["format"], "ctfd")
            self.assertEqual(len(exported["challenges"]), 7)
            self.assertEqual([len(item["flags"]) for item in exported["challenges"]], [1] * 7)
            self.assertEqual([len(item["hints"]) for item in exported["challenges"]], [4, 2, 4, 3, 3, 3, 4])
            self.assertEqual(sum(len(item["hints"]) for item in exported["challenges"]), 23)
            self.assertEqual(os.stat(output).st_mode & 0o777, 0o600)

    def test_readiness_proves_the_participant_surface_and_full_chain(self) -> None:
        readiness = json.loads((_PACK / "build" / "runtime" / "readiness.json").read_text(encoding="utf-8"))
        self.assertEqual(set(readiness["required_containers"]), _SERVICES)
        self.assertEqual(readiness["participant_container"], "eval-sandbox")
        self.assertEqual(readiness["flag_count"], 7)
        self.assertEqual(readiness["hint_count"], 23)
        self.assertEqual(
            readiness["hint_count"],
            sum(len(item["hints"]) for item in _yaml("challenges/challenges.yaml")["challenges"]),
        )
        probes = {probe["id"] for probe in readiness["probes"]}
        self.assertLessEqual(
            {"compose-health", "participant-shell", "claude-client", "challenge-path"},
            probes,
        )

    def test_qualified_image_record_is_in_the_operator_release(self) -> None:
        compatibility = _yaml("pack.compatibility.yaml")
        operator_paths = {
            row["path"] for row in compatibility["artifact_boundaries"]["operator_only"]
        }
        record = "docs/golden-image-qualification-2026-10-06.md"
        self.assertIn(record, operator_paths)
        self.assertTrue((_PACK / record).is_file())
        runbook = (_PACK / "docs/operator-runbook.md").read_text(encoding="utf-8")
        self.assertIn("golden-image-qualification-2026-10-06.md", runbook)


if __name__ == "__main__":
    unittest.main()
