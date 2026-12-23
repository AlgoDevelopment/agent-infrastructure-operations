"""Each action here is the common action of the same name, with the same settings, all handed on.  And the workflows let nobody from
outside spend the key or merge."""
import pathlib
import tomllib

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMMON = 'Level5Factory/common-agent-infrastructure-operations/actions/'
HERE = sorted(p.parent.name for p in ROOT.glob('actions/*/action.yml'))


def read(path):
    return yaml.safe_load(path.read_text(encoding='utf-8'))


def test_the_readme_lists_every_action():
    text = (ROOT / 'README.md').read_text(encoding='utf-8')
    assert HERE and [n for n in HERE if '`actions/%s`' % n not in text] == []


@pytest.mark.parametrize('name', HERE)
def test_an_action_hands_every_setting_to_the_common_one(name):
    ours, common = read(ROOT / 'actions' / name / 'action.yml'), read(ROOT / 'common' / 'actions' / name / 'action.yml')
    (step,) = ours['runs']['steps']
    assert step['uses'].split('@')[0] == COMMON + name
    assert ours['inputs'] == common['inputs'], 'the settings or their defaults are not those of the common action'
    assert step['with'] == {k: '${{ inputs.%s }}' % k for k in common['inputs']}
    handed = {k: v['value'] for k, v in ours.get('outputs', {}).items()}
    assert handed == {k: '${{ steps.%s.outputs.%s }}' % (step.get('id'), k) for k in common.get('outputs', {})}


WORKFLOWS = {p.name: read(p) for p in sorted(ROOT.glob('.github/workflows/*.yml'))}
JOBS = [(name, job) for name, flow in WORKFLOWS.items() for job in flow['jobs']]
INSIDE = 'github.event.pull_request.head.repo.full_name == github.repository'


def test_the_readme_lists_every_shared_workflow():
    text = (ROOT / 'README.md').read_text(encoding='utf-8')
    assert [n for n in WORKFLOWS if n.startswith('shared-') and '`%s`' % n not in text] == []


@pytest.mark.parametrize('name', WORKFLOWS)
def test_nobody_from_outside_starts_a_workflow_that_has_rights(name):
    """Somebody without rights here can open a pull request, an issue or a comment.  Of those, only the first starts anything, by the
    event for which GitHub gives a fork no secrets and a token that can only read."""
    on = WORKFLOWS[name][True]                                                    # YAML reads the word `on` as true
    assert set(on) <= {'pull_request', 'push', 'schedule', 'workflow_call', 'workflow_dispatch'}


@pytest.mark.parametrize('name, job', JOBS)
def test_a_job_with_a_key_or_with_rights_leaves_forks_alone(name, job):
    flow, does = WORKFLOWS[name], WORKFLOWS[name]['jobs'][job]
    rights = does.get('permissions', flow.get('permissions'))
    assert isinstance(rights, dict)
    if 'uses' in does:                                                            # the workflow that it calls is looked at itself
        assert does['uses'].startswith('./.github/workflows/')
    elif 'write' in rights.values() or 'secrets.' in str(does):
        first = flow['jobs'][does['needs']] if 'needs' in does else does
        assert INSIDE in first['if'] and ('needs' not in does or does['if'] == "needs.%s.outputs.verdict == 'approve'" % does['needs'])


def test_a_session_merges_by_the_same_rules_as_the_workflow():
    jobs = WORKFLOWS['shared-review-and-merge.yml']['jobs']
    review, merge = jobs['review']['steps'][-1]['with'], jobs['merge']['steps'][-1]['with']
    land = tomllib.loads((ROOT / '.github/land.toml').read_text(encoding='utf-8'))
    named = [line.split(': ')[1] for line in WORKFLOWS['shared-review-and-merge.yml']['env']['CHECKS'].splitlines()]
    assert (land['method'], land['person'], merge['by-hand'], land['checks']) == (merge['method'], [], 'none', named)
    assert [land[k] for k in ('light', 'trusted', 'generated')] == [review[k].split() for k in ('light', 'trusted', 'generated')]


def test_every_kind_has_the_job_that_checks_it():
    flow = WORKFLOWS['shared-review-and-merge.yml']
    named = dict(line.split(': ') for line in flow['env']['CHECKS'].splitlines())
    (caller,) = WORKFLOWS['checks.yml']['jobs']
    kinds = WORKFLOWS['shared-checks.yml']['jobs']['check']['strategy']['matrix']['kind']
    assert named == {kind: '%s / %s' % (caller, kind) for kind in kinds if kind != 'docs'} and len(named) == 6


def test_a_timer_does_not_stand_in_a_file_with_checks():
    """GitHub disables a workflow with a timer after 60 days without activity, and a pull request needs its checks all the same."""
    on = {name: flow[True] for name, flow in WORKFLOWS.items()}
    checks = [n for n in on if 'pull_request' in on[n] and (on[n]['pull_request'] or {}).get('types') != ['closed']]
    assert 'checks.yml' in checks and [n for n in checks if 'schedule' in on[n]] == []
    called = {job['uses'] for job in WORKFLOWS['daily.yml']['jobs'].values()}
    assert 'schedule' in on['daily.yml'] and called == {'./.github/workflows/checks.yml', './.github/workflows/test.yml'}
