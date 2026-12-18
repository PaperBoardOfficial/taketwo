"""Local source integrity and real-word projection checks, without provider calls."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import script
import moments
from _common import TaketwoError
from transcribe import fix_words


def words(text):
    return [{'text': t, 'start': i * .5, 'end': i * .5 + .4} for i, t in enumerate(text.split())]


def source(tmp_path, units, body=None):
    path = tmp_path / 'script.json'
    path.write_text(json.dumps({'revision': 's01', 'segments': {'hook': {'units': units}, 'body': {'units': body or ['Keep this.']}}}))
    return path


def test_projection_and_binding(tmp_path):
    path = source(tmp_path, ['@{brand!} Check', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, '|| today.'])
    p = script.project(path, 'hook')
    assert p['speech'] == 'Check Bright Ledger today.'
    assert p['display'] == 'Check BrightLedger today.'
    assert p['units'][1]['spoken_start'] == 1 and p['units'][1]['spoken_end'] == 3
    bound = script.bind(path, 'hook', 'Bright phone take. Say: {{speech}}')
    original = copy.deepcopy(bound)
    collected = []
    value = script.resolve_bindings({'shots': [bound], 'legacy': 'hello'}, collect=collected)
    assert value == {'shots': ['Bright phone take. Say: Check Bright Ledger today.'], 'legacy': 'hello'}
    assert collected == [p] and bound == original


def test_stale_tampered_and_unchanged_body(tmp_path):
    path = source(tmp_path, ['Old hook'])
    hook = script.bind(path, 'hook', '{{speech}}')
    body = script.bind(path, 'body', '{{speech}}')
    body_projection = script.project(path, 'body')
    bad = copy.deepcopy(hook); bad['text'] = 'Manual change'
    with pytest.raises(TaketwoError, match='altered'):
        script.resolve_bindings(bad)
    data = json.loads(path.read_text()); data['revision'] = 's02'; data['segments']['hook']['units'] = ['New hook']; path.write_text(json.dumps(data))
    with pytest.raises(TaketwoError, match='stale'):
        script.resolve_bindings(hook)
    assert script.resolve_bindings(body) == 'Keep this.'
    assert not moments.resolve(body_projection, words('Keep this'))['unresolved']


@pytest.mark.parametrize('units', [[], [''], [{'spoken': 'Bright Ledger'}], [{'display': '', 'spoken': 'word'}], [{'display': 'word', 'spoken': ''}], [{'display': 'word', 'spoken': '@{a!} word'}], [{'display': 'word', 'spoken': 'word', 'extra': True}], [42], ['@{bad'], ['@{!bad}']])
def test_malformed_units_refused(tmp_path, units):
    with pytest.raises(TaketwoError):
        script.project(source(tmp_path, units), 'hook')


@pytest.mark.parametrize('template', ['plain', '{{speech}} {{speech}}', None])
def test_bad_template_refused(tmp_path, template):
    with pytest.raises(TaketwoError):
        script.bind(source(tmp_path, ['hello']), 'hook', template)


def test_malformed_bindings_refused(tmp_path):
    path = source(tmp_path, ['hello'])
    bound = script.bind(path, 'hook', '{{speech}}')
    for bad in [{'_script_binding': None}, {**bound, 'extra': 1}, {'prompt': '{{speech}}'}]:
        with pytest.raises(TaketwoError):
            script.resolve_bindings(bad)
    bound['_script_binding']['source'] = 'relative.json'
    with pytest.raises(TaketwoError, match='absolute'):
        script.resolve_bindings(bound)


@pytest.mark.parametrize('heard', ['Check Bright Ledger A T M pre scrip shuns today', 'Check BrightLedger ATM pre scrip shuns today'])
def test_pair_collapse_real_extent_and_canonical_asr(tmp_path, heard):
    path = source(tmp_path, ['Check || @{brand}', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, '@{/brand}', {'display': 'ATM', 'spoken': 'A T M'}, {'display': 'prescriptions', 'spoken': 'pre scrip shuns'}, 'today'])
    supplied = words(heard)
    res = moments.resolve(script.project(path, 'hook'), supplied)
    assert [w['text'] for w in res['words']] == ['Check', 'BrightLedger', 'ATM', 'prescriptions', 'today']
    assert not res['unresolved']
    assert not any(w.get('reviewed') for w in res['words'])
    assert res['words'][1]['break_before'] is True
    end = 1.4 if 'Bright Ledger' in heard else .9
    assert res['selections']['brand'] == [.5, end]
    assert (res['words'][1]['start'], res['words'][1]['end']) == (.5, end)


def test_repeated_occurrence_mapping(tmp_path):
    path = source(tmp_path, [{'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, 'then', {'display': 'ATM', 'spoken': 'A T M'}, 'then @{second!}', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}])
    res = moments.resolve(script.project(path, 'hook'), words('BrightLedger then A T M then Bright Ledger'))
    assert res['moments']['second'] == 3.0
    assert [(w['text'], w['start'], w['end']) for w in res['words'] if w['text'] == 'BrightLedger'] == [('BrightLedger', 0, .4), ('BrightLedger', 3., 3.9)]


@pytest.mark.parametrize(('units', 'heard'), [
    (['Save', {'display': '$100', 'spoken': 'one hundred dollars'}, 'today'], 'Save fifty dollars today'),
    (['Check', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, 'today'], 'Check Bright today'),
    (['you qualify'], 'you do not qualify'),
    (['you do not qualify'], 'you do qualify'),
    (['Get a claim'], 'Get claim'),
    (['See', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, 'now'], 'See garble now'),
])
def test_mismatch_stays_flagged_without_markers(tmp_path, units, heard):
    res = moments.resolve(script.project(source(tmp_path, units), 'hook'), words(heard))
    assert res['unresolved']
    assert any(w.get('inferred') and not w.get('reviewed') for w in res['words'])
    if heard == 'you do not qualify':
        assert 'not' in [v for w in res['words'] for v in w.get('dropped', [])]
        assert [1., 1.4] in [v for w in res['words'] for v in w.get('dropped_windows', [])]


def test_missing_pair_marker_refuses(tmp_path):
    path = source(tmp_path, ['Check @{brand!}', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, 'today'])
    with pytest.raises(TaketwoError, match='recognizer did not return'):
        moments.resolve(script.project(path, 'hook'), words('Check today'))


def test_existing_evidence_survives_pair(tmp_path):
    path = source(tmp_path, ['Check', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, 'today'])
    corrected = fix_words(words('Check Bright garble today'), 'Check Bright Ledger today')
    res = moments.resolve(script.project(path, 'hook'), corrected)
    brand = res['words'][1]
    assert brand['inferred'] and 'garble' in brand['heard'] and not brand.get('reviewed')
    reviewed = fix_words(words('Check Bright garble today'), 'Check Bright Ledger today', reviewed='Operator listened: Ledger')
    res = moments.resolve(script.project(path, 'hook'), reviewed)
    assert res['words'][1]['reviewed'] == 'Operator listened: Ledger'
    assert not res['unresolved']


def test_changed_correction_cannot_reuse_review(tmp_path):
    path = source(tmp_path, ['Check', {'display': 'BrightLedger', 'spoken': 'Bright Ledger'}, 'today'])
    old = fix_words(words('Check Bright garble today'), 'Check Bright Stranger today', reviewed='Heard Stranger')
    res = moments.resolve(script.project(path, 'hook'), old)
    assert res['unresolved'] and not res['words'][1].get('reviewed')


def test_source_and_bound_prompt_cli(tmp_path):
    path = source(tmp_path, ['@{hello!} Hello'])
    template = tmp_path / 'template.txt'; template.write_text('Say {{speech}}')
    out = tmp_path / 'bound.json'
    helper = Path(script.__file__)
    subprocess.run([sys.executable, str(helper), 'bind', str(path), '--segment', 'hook', '--template', str(template), '--out', str(out)], check=True)
    assert script.resolve_bindings(script.load_prompt(out)) == 'Say Hello'
    assert script.load_prompt(template) == 'Say {{speech}}'
    out.write_text('{}')
    with pytest.raises(TaketwoError, match='bound prompt'):
        script.load_prompt(out)
    timed = tmp_path / 'words.json'; timed.write_text(json.dumps(words('Hello')))
    run = subprocess.run([sys.executable, str(Path(moments.__file__)), str(path), str(timed), '--segment', 'hook'], capture_output=True, text=True, check=True)
    assert json.loads(run.stdout)['moments'] == {'hello': 0.0}


@pytest.mark.parametrize(('pair', 'heard'), [
    ({'display': 'qualify', 'spoken': 'do not qualify'}, 'You qualify'),
    ({'display': '$100', 'spoken': 'fifty dollars'}, 'You $100'),
    ({'display': '100%', 'spoken': 'one hundred dollars'}, 'You 100%'),
    ({'display': 'prescriptions', 'spoken': 'pre scrip shuns'}, 'You prescriptions'),
    ({'display': '$100', 'spoken': 'one hundred dollars'}, 'You one hundred'),
])
def test_incompatible_canonical_asr_cannot_certify_spoken_form(tmp_path, pair, heard):
    path = source(tmp_path, ['You', pair])
    res = moments.resolve(script.project(path, 'hook'), words(heard))
    assert res['unresolved'] and any(w.get('inferred') for w in res['words'])
    assert not any(w.get('reviewed') for w in res['words'])


@pytest.mark.parametrize('heard', ['Save one hundred dollars now', 'Save $100 now'])
def test_authored_amount_matches_actual_spoken_or_canonical(tmp_path, heard):
    path = source(tmp_path, ['Save', {'display': '$100', 'spoken': 'one hundred dollars'}, 'now'])
    res = moments.resolve(script.project(path, 'hook'), words(heard))
    assert not res['unresolved']
    assert res['words'][1]['text'] == '$100'


def test_reviewed_phonetic_caption_reuse_is_bound_to_same_pair(tmp_path):
    path = source(tmp_path, ['Check', {'display': 'prescriptions', 'spoken': 'pre scrip shuns'}])
    projection = script.project(path, 'hook')
    unresolved = moments.resolve(projection, words('Check prescriptions'))
    assert unresolved['unresolved'] == ['prescriptions']
    reviewed = fix_words(unresolved['words'], projection['display'], reviewed='Operator listened: prescriptions correct')
    res = moments.resolve(projection, reviewed)
    assert not res['unresolved']
    assert res['words'][1]['reviewed'] == 'Operator listened: prescriptions correct'
    assert res['words'][1]['heard'] == 'prescriptions'
    # New markers can use the same reviewed occurrence; they do not change the pair.
    data = json.loads(path.read_text())
    data['segments']['hook']['units'][0] = 'Check @{term!}'
    path.write_text(json.dumps(data))
    assert moments.resolve(script.project(path, 'hook'), reviewed)['moments']['term'] == .5
    # A note confirming this caption does not verify a new spoken phrase.
    data['segments']['hook']['units'][1]['spoken'] = 'do not prescribe'
    path.write_text(json.dumps(data))
    with pytest.raises(TaketwoError, match='recognizer did not return'):
        moments.resolve(script.project(path, 'hook'), reviewed)
    data['segments']['hook']['units'][0] = 'Check'
    path.write_text(json.dumps(data))
    changed = moments.resolve(script.project(path, 'hook'), reviewed)
    assert changed['unresolved'] == ['prescriptions']
    assert not changed['words'][1].get('reviewed')


def test_listening_note_without_matching_pair_provenance_is_not_reused(tmp_path):
    path = source(tmp_path, ['Check', {'display': 'qualify', 'spoken': 'do not qualify'}])
    unrelated = fix_words(words('Check garble'), 'Check qualify', reviewed='Operator heard qualify')
    res = moments.resolve(script.project(path, 'hook'), unrelated)
    assert res['unresolved'] == ['qualify']
    assert not res['words'][1].get('reviewed')
