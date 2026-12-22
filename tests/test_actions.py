"""Each action here is the common action of the same name, with the same settings, all handed on."""
import pathlib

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
