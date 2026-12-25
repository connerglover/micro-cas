"""The release workflow (.github/workflows/build.yml, docs/HOSTING.md): it runs only for pushed
v* tags (and by hand) on GitHub Actions; jobs test and build, and one, for tags only,
attaches microcas-<tag>.zip to the tag's GitHub Release (tools/publish-release.sh) and updates
the pages branch, which Cloudflare deploys.
Text checks: the suite has no YAML parser."""
from pathlib import Path

import pytest

pytestmark = [pytest.mark.no_depth, pytest.mark.no_invariants]

WORKFLOW = (Path(__file__).resolve().parents[1] / '.github/workflows/build.yml').read_text()


def block(name, indent=2):
    """The lines of a job (or the top-level 'on:' block with indent 0)."""
    lines = WORKFLOW.splitlines()
    head = ' ' * indent + name + ':'
    start = lines.index(head, 0 if name == 'on' else lines.index('jobs:'))
    out = []
    for line in lines[start + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        out.append(line)
    return '\n'.join(out)


def test_runs_only_for_v_tags_and_by_hand():
    on = block('on', 0)
    assert "tags: ['v*']" in on and 'workflow_dispatch:' in on
    assert 'branches' not in on and 'pull_request' not in on and 'release' not in on


def test_one_run_per_tag_at_a_time():
    head = WORKFLOW[:WORKFLOW.index('jobs:')]
    assert 'group: ${{ github.workflow }}-${{ github.ref_name }}' in head
    assert 'cancel-in-progress: false' in head


def test_only_the_publish_job_may_write_and_only_for_tags():
    assert WORKFLOW.count('contents: write') == 1
    assert 'permissions:\n  contents: read' in WORKFLOW
    text = block('publish')
    assert 'contents: write' in text and 'needs: [test, build]' in text
    assert "startsWith(github.ref, 'refs/tags/v')" in text
    assert 'contents: write' not in block('build')


def test_both_suites_run_in_full():
    text = block('test')
    run = "python -m pytest -q -n auto --shard ${{ matrix.shard }} -m 'not slow' --strict-depth"
    assert 'suite: [source, bundle]' in text and 'shard: [1/2, 2/2]' in text
    assert text.count(run) == 2 and run + ' --bundled' in text
    assert "== 'source'" in text and "== 'bundle'" in text and 'continue-on-error' not in text


def test_publish_job_creates_or_reuses_the_release_and_uploads_the_zip():
    # tools/publish-release.sh finds or creates the tag's GitHub Release with the built-in
    # token (no extra secret) and replaces an asset of the same name.
    text = block('publish')
    assert 'tools/publish-release.sh' in text and '"$RUNNER_TEMP/microcas-$TAG.zip"' in text
    assert 'GH_TOKEN: ${{ github.token }}' in text
    assert 'GH_REPO: ${{ github.repository }}' in text
    assert 'secrets.GH_RELEASE_TOKEN' not in WORKFLOW
    assert 'name: microcas-calculator' in text and 'name: microcas-web-installer' in text


def test_publish_script_replaces_assets_on_github():
    script = (Path(__file__).resolve().parents[1] / 'tools/publish-release.sh').read_text()
    assert 'GH_TOKEN' in script and 'FORGEJO' not in script
    assert '/releases/assets/$old' in script  # a same-named asset is replaced


def test_publish_job_checks_the_tag():
    assert '--ref "$GITHUB_REF"' in block('publish')


def test_cloudflare_deploys_pages_without_repository_secrets():
    # Cloudflare builds from the pages branch itself (docs/HOSTING.md)
    text = block('publish')
    assert text.index('publish-release.sh') < text.index('publish_site.py')
    assert 'secrets.' not in WORKFLOW and 'wrangler' not in WORKFLOW


def test_actions_are_pinned_to_full_commits():
    for line in WORKFLOW.splitlines():
        if 'uses:' in line:
            ref = line.split('@', 1)[1].split()[0]
            assert len(ref) == 40 and all(c in '0123456789abcdef' for c in ref), line


def test_heap_gates_run_every_suite_on_the_compiled_release():
    text = block('build')
    gates = text.split("<<'GATES'", 1)[1].split('GATES', 1)[0].split()
    rows = []
    while gates:
        suite, heap = gates[0], int(gates[1])
        bits = gates[2] if len(gates) > 2 and gates[2] in ('32', '64') else None
        gates = gates[3:] if bits else gates[2:]
        rows.append((suite, heap, bits))
    for suite in ('startup', 'ui', 'ui_edit', 'ui_calculus', 'ui_definite', 'ui_steps',
                  'ui_steps_session', 'ui_ode', 'ui_long', 'ui_new', 'ui_restart', 'names', 'probe'):
        assert any(r[0] == suite and r[2] is None for r in rows), suite
    assert ('startup', 95000, None) in rows and ('all', 500000, '64') in rows
    assert '--archive dist/archive' in text and 'micropython-cas${bits:-32}' in text
