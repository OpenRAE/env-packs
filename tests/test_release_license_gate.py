"""Release license wiring and executable checked-file boundary tests (ASP-0007)."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / 'tools/release_tag_gate.py'


def workflow(name):
    return yaml.safe_load((ROOT / '.github/workflows' / name).read_text())


def scripts(job):
    return '\n'.join(s.get('run', '') for s in job['steps'])


class ReleaseLicenseWorkflowTests(unittest.TestCase):
    def test_licenses_job_runs_both_checks(self):
        job = workflow('ci.yml')['jobs'].get('licenses', {})
        run = scripts(job) if job else ''
        self.assertIn('tools/check_licenses.py content', run)
        self.assertIn('tools/check_licenses.py distribution', run)
        self.assertIn('RAES_LICENSE_WHEELS', str(job))
        self.assertIn('test_locked_runtime_closure_passes', run)
        self.assertIn('pip download --require-hashes --no-deps --only-binary :all:', run)

    def test_verify_requires_licenses_on_merge_groups(self):
        data = workflow('ci.yml')
        self.assertIn('merge_group', data.get('on', data.get(True)))
        self.assertIn('licenses', data['jobs']['verify']['needs'])
        self.assertIn('needs.licenses.result', str(data['jobs']['verify']))

    def test_license_checks_precede_tag(self):
        jobs = workflow('release-please.yml')['jobs']
        self.assertIn('build', jobs['publish']['needs'])
        run = scripts(jobs.get('build', {'steps': []}))
        self.assertIn('tools/check_licenses.py content', run)
        self.assertIn('tools/check_licenses.py distribution', run)
        self.assertNotIn('git tag -s', run)
        steps = jobs['publish']['steps']
        guard = next(i for i,s in enumerate(steps) if ' files verify ' in s.get('run',''))
        tag = next(i for i,s in enumerate(steps) if 'git tag -s' in s.get('run',''))
        self.assertLess(guard, tag)
        self.assertIn('needs.build.outputs.sha256', str(steps[guard]))

    def test_publish_never_builds(self):
        run = scripts(workflow('release-please.yml')['jobs']['publish'])
        for forbidden in ('-m build', 'pip install', 'cyclonedx-py', '--clobber'):
            self.assertNotIn(forbidden, run)
        self.assertIn('gh release create "${TAG}" release-files/*', run)
        self.assertNotIn('gh release upload', run)

    def test_every_recoverable_file_is_attested(self):
        publish = workflow('release-please.yml')['jobs']['publish']
        attest = next(s for s in publish['steps'] if s.get('uses', '').startswith('actions/attest-build-provenance@'))
        subjects = attest['with']['subject-path']
        self.assertIn('release-files/*.whl', subjects)
        self.assertIn('release-files/*.tar.gz', subjects)
        self.assertIn('release-files/*.cdx.json', subjects)
        target_attest = next(s for s in publish['steps']
                             if s.get('with', {}).get('predicate-path') == 'release-target.json')
        self.assertEqual(target_attest['with']['subject-path'], subjects)
        self.assertEqual(target_attest['with']['predicate-type'],
                         'https://github.com/OpenRAE/env-packs/attestations/release-target/v1')
        steps = publish['steps']
        create = next(s for s in steps if 'gh release create' in s.get('run', ''))
        self.assertLess(steps.index(target_attest), steps.index(create))

    def test_recovery_reuses_public_assets_and_authorizes_drafts(self):
        jobs = workflow('release-please.yml')['jobs']
        build = scripts(jobs.get('build', {'steps': []}))
        publish = scripts(jobs['publish'])
        self.assertIn('verify-assets', build)
        self.assertIn('release-state', build)
        self.assertIn('release-state', publish)
        self.assertIn('gh release delete', publish)
        self.assertIn('--target "${TARGET_SHA}"', publish)
        self.assertNotIn('--cleanup-tag', publish)

    def test_build_and_licenses_have_no_signing_authority(self):
        for file, name in [('ci.yml', 'licenses'), ('release-please.yml', 'build')]:
            job = workflow(file)['jobs'].get(name)
            self.assertIsNotNone(job)
            self.assertTrue(all(v == 'read' for v in job['permissions'].values()))
            self.assertNotIn('secrets.', str(job))
            self.assertNotIn('environment', job)
            self.assertIn('persist-credentials', str(job))
            for step in job['steps']:
                self.assertNotIn('${{', step.get('run', ''))


class ReleaseFilesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.files = self.root / 'files'
        self.files.mkdir()
        self.packs = self.root / 'packs'
        self.packs.mkdir()
        for name in ('ai-escape-lab', 'techvault', 'techvault-participant-study'):
            pack = self.packs / name
            pack.mkdir()
            (pack / 'pack.yaml').write_text('name: ' + name)
        for name in ['raes_env_packs-1.0.0-py3-none-any.whl', 'raes_env_packs-1.0.0.tar.gz',
                     'raes-env-packs.cdx.json', 'ai-escape-lab-1.0.0.cdx.json',
                     'techvault-1.0.0.cdx.json', 'techvault-participant-study-1.0.0.cdx.json']:
            (self.files / name).write_bytes(name.encode())
        self.manifest = json.dumps({p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.files.iterdir()}, sort_keys=True)

    def call(self, *args, env=None):
        return subprocess.run([sys.executable, str(GATE), *args], env=env, cwd=self.root,
                              capture_output=True, text=True)

    def verify(self, manifest=None):
        return self.call('files', 'verify', '--directory', str(self.files),
                         '--version', '1.0.0', '--manifest', manifest or self.manifest)

    def test_new_target_pack_requires_its_sbom(self):
        pack = self.packs / 'new-pack'
        pack.mkdir()
        (pack / 'pack.yaml').write_text('name: new-pack')
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('release file set mismatch', result.stderr)
        sbom = self.files / 'new-pack-1.0.0.cdx.json'
        sbom.write_bytes(b'new pack SBOM')
        manifest = json.loads(self.manifest)
        manifest[sbom.name] = hashlib.sha256(sbom.read_bytes()).hexdigest()
        self.assertEqual(self.verify(json.dumps(manifest)).returncode, 0)

    def test_publish_verifies_exact_file_set(self):
        self.assertEqual(self.verify().returncode, 0)
        for change in ['missing', 'added', 'changed']:
            with self.subTest(change=change):
                file = self.files / 'raes-env-packs.cdx.json'
                original = file.read_bytes()
                if change == 'missing': file.unlink()
                elif change == 'added': (self.files / 'extra').write_text('extra')
                else: file.write_bytes(b'changed')
                result = self.verify()
                self.assertNotEqual(result.returncode, 0, result.stdout)
                file.write_bytes(original)
                (self.files / 'extra').unlink(missing_ok=True)

    def test_file_guard_refuses_symlinks_paths_and_flag_injection(self):
        outside = self.root / 'outside'
        outside.write_text('sentinel')
        path = self.files / 'raes-env-packs.cdx.json'
        path.unlink()
        path.symlink_to(outside)
        self.assertNotEqual(self.verify().returncode, 0)
        path.unlink()
        path.write_text('restored')
        for name in ['../outside', '--help', '$(touch sentinel)']:
            data = json.loads(self.manifest)
            data[name] = 'a' * 64
            self.assertNotEqual(self.verify(json.dumps(data)).returncode, 0)
        self.assertEqual(outside.read_text(), 'sentinel')

    def test_seal_requires_complete_expected_release(self):
        output = self.root / 'output'
        result = self.call('files', 'seal', '--directory', str(self.files), '--version', '1.0.0', '--github-output', str(output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(output.read_text().split('=',1)[1]), json.loads(self.manifest))
        (self.files / 'techvault-1.0.0.cdx.json').unlink()
        self.assertNotEqual(self.call('files', 'seal', '--directory', str(self.files), '--version', '1.0.0').returncode, 0)

    def test_release_retry_preserves_bytes_and_refuses_foreign_identity(self):
        # Execute the real production adapter with a synthetic gh executable.
        gh = self.root / 'gh'
        gh.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALLS"\ncase "$*" in\n *"--cert-identity https://github.com/OpenRAE/env-packs/.github/workflows/release-please.yml@refs/heads/main"*)\n if [ "$VERIFY_STATUS" != 0 ]; then exit "$VERIFY_STATUS"; fi\n case "$*" in *"--format json"*) printf \'%s\\n\' \'[{"verificationResult":{"statement":{"predicate":{"target":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"1.0.0"}}}}]\';; esac;;\n *) exit 92;;\nesac\n')
        gh.chmod(0o755)
        calls = self.root / 'calls'
        env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'], CALLS=str(calls), VERIFY_STATUS='0')
        before = {p.name: p.read_bytes() for p in self.files.iterdir()}
        args = ['verify-assets', '--directory', str(self.files), '--version', '1.0.0', '--target', 'a'*40]
        result = self.call(*args, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(calls.read_text().splitlines()), 12)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.files.iterdir()})
        env['VERIFY_STATUS'] = '1'
        self.assertNotEqual(self.call(*args, env=env).returncode, 0)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.files.iterdir()})

    def test_target_predicate_binds_version_and_validated_commit(self):
        output = self.root / 'predicate.json'
        result = self.call('target-predicate', '--version', '1.0.0', '--target', 'a'*40, '--output', str(output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(output.read_text()), {'target': 'a'*40, 'version': '1.0.0'})
        output.unlink()
        for target in ('main', '--help', '$(touch sentinel)'):
            result = self.call('target-predicate', '--version', '1.0.0', '--target', target, '--output', str(output))
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())

    def test_recovery_requires_signed_release_target(self):
        gh = self.root / 'gh'
        gh.write_text('#!/bin/sh\nprintf \'%s\\n\' \'[{"verificationResult":{"statement":{"predicate":{"target":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","version":"1.0.0"}}}}]\'\n')
        gh.chmod(0o755)
        env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'])
        result = self.call('verify-assets', '--directory', str(self.files), '--version', '1.0.0', '--target', 'a'*40, env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('release target attestation mismatch', result.stderr)

    def test_release_creation_retry_after_tag_release_and_pypi(self):
        import shutil
        tools = self.root / 'tools'
        tools.mkdir()
        (tools / GATE.name).symlink_to(GATE)
        self.files.rename(self.root / 'release-files')
        self.files = self.root / 'release-files'
        gh = self.root / 'gh'
        gh.write_text("#!" + sys.executable + "\n" + r"""
import json, os, shutil, sys
from pathlib import Path
a = sys.argv[1:]
root = Path(os.environ['RUNNER_TEMP'])
state = root / 'remote.json'
log = root / 'effects'
if a[0] == 'api' or a[:2] == ['release', 'view']:
    if os.environ.get('API_STATUS'): sys.exit(1)
    if a[:2] == ['release', 'view'] and not state.exists(): sys.exit(1)
    if state.exists(): print(state.read_text())
elif a[:2] == ['release', 'create']:
    assert '--target' in a and a[a.index('--target') + 1] == os.environ['TARGET_SHA']
    assets = [Path(arg) for arg in a if arg.startswith('release-files/')]
    assert len(assets) == 6
    destination = root / 'public'
    destination.mkdir()
    for asset in assets: shutil.copyfile(asset, destination / asset.name)
    state.write_text(json.dumps({'tagName':os.environ['TAG'], 'targetCommitish':os.environ['TARGET_SHA'], 'isDraft':False}))
    with log.open('a') as f: f.write('create\n')
elif a[:2] == ['release', 'download']:
    shutil.copytree(root / 'public', a[a.index('--dir') + 1])
elif a[:2] == ['attestation', 'verify']:
    print(json.dumps([{'verificationResult':{'statement':{'predicate':{'target':os.environ['TARGET_SHA'], 'version':os.environ['VERSION']}}}}]))
elif a[:2] == ['release', 'delete']:
    assert json.loads(state.read_text())['isDraft'] is True
    state.unlink()
    with log.open('a') as f: f.write('delete\n')
else: sys.exit(90)
""")
        gh.chmod(0o755)
        step = next(s for s in workflow('release-please.yml')['jobs']['publish']['steps']
                    if s.get('name') == 'Create the GitHub Release from the signed tag')
        env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'],
                   RUNNER_TEMP=str(self.root), TAG='v1.0.0', VERSION='1.0.0',
                   TARGET_SHA='a'*40, GITHUB_REPOSITORY='OpenRAE/env-packs', CHECKED_SHA256=self.manifest)
        before = {p.name: p.read_bytes() for p in self.files.iterdir()}
        for point in ('after-tag', 'after-release', 'after-pypi'):
            shutil.rmtree(self.root / 'public-release', ignore_errors=True)
            result = subprocess.run(['bash', '-c', step['run']], cwd=self.root, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((self.root / 'effects').read_text(), 'create\n')
            self.assertEqual(before, {p.name: p.read_bytes() for p in (self.root / 'public').iterdir()})

        effects = (self.root / 'effects').read_bytes()
        for target in ('b'*40, 'a'*40):
            (self.root / 'remote.json').write_text(json.dumps({
                'tagName': 'v1.0.0', 'targetCommitish': target, 'isDraft': True}))
            if target == 'a'*40:
                shutil.rmtree(self.root / 'public')
            result = subprocess.run(['bash', '-c', step['run']], cwd=self.root, env=env, capture_output=True, text=True)
            if target == 'b'*40:
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual((self.root / 'effects').read_bytes(), effects)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((self.root / 'effects').read_text(), 'create\ndelete\ncreate\n')
                self.assertEqual(before, {p.name: p.read_bytes() for p in (self.root / 'public').iterdir()})
        effects = (self.root / 'effects').read_bytes()
        result = subprocess.run(['bash', '-c', step['run']], cwd=self.root,
                                env=dict(env, API_STATUS='1'), capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / 'effects').read_bytes(), effects)

    def test_old_target_guard_executes_before_build(self):
        step = next(s for s in workflow('release-please.yml')['jobs']['build']['steps']
                    if s.get('name') == 'Require target license tooling and evidence')
        result = subprocess.run(['bash', '-c', step['run']], cwd=self.root, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        (self.root / 'tools').mkdir()
        (self.root / 'requirements').mkdir()
        for name in ('tools/check_licenses.py', 'tools/distribution_sbom.py', 'requirements/license-evidence.yaml'):
            (self.root / name).write_text('fixture')
        result = subprocess.run(['bash', '-c', step['run']], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode, 0)

    def test_old_release_target_fails_closed(self):
        jobs = workflow('release-please.yml')['jobs']
        self.assertIn('test -f tools/check_licenses.py', scripts(jobs.get('build', {'steps': []})))

    def test_draft_recovery_requires_authorized_target(self):
        metadata = self.root / 'release.json'
        for target, expected in [('a'*40, 0), ('main', 1), ('b'*40, 1)]:
            metadata.write_text(json.dumps({'tagName':'v1.0.0','targetCommitish':target,'isDraft':True}))
            result = self.call('release-state', '--metadata', str(metadata), '--target', 'a'*40, '--version', '1.0.0')
            self.assertEqual(result.returncode, expected, result.stderr)


if __name__ == '__main__':
    unittest.main()
