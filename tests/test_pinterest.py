"""Pinterest sourcing without paid calls: provenance, bounded files, cache and failures."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
import requests
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import fetch
from _common import TaketwoError, spent


@pytest.fixture
def source(tmp_path, monkeypatch):
    (tmp_path / 'budget.json').write_text(json.dumps({'scrapecreators_credits': 2}))
    monkeypatch.setattr(fetch, 'env', lambda *a, **k: pytest.fail('Pinterest must use MCP credentials'))
    monkeypatch.setattr(requests.sessions.Session, 'request', lambda *a, **k: pytest.fail('live HTTP in offline test'))
    return tmp_path, tmp_path / 'refs'


def pin(i, size=(1600, 2400)):
    return {'id': str(i), 'url': f'https://pinterest.com/pin/{i}', 'link': f'https://example.invalid/original/{i}',
            'pinner': {'image_large_url': 'https://example.invalid/profile-avatar.jpg'},
            'images': {'orig': {'url': f'https://example.invalid/{i}.jpg', 'width': size[0], 'height': size[1]},
                       '236x': {'url': f'https://example.invalid/tiny-{i}.jpg', 'width': 236, 'height': 354}}}


def save_result(out, prepared, result):
    path = out / 'mcp-result.json'
    path.write_text(json.dumps({**prepared, 'result': result}))
    return path


def mock_search(source, pins, charged=1, query='selfie', cursor=None, shape='text'):
    project, out = source
    prepared = fetch.prepare_pinterest_search(query, out, project, cursor)
    assert prepared['call_mcp'] is True
    assert prepared['tool'] == 'mcp__scrapecreators__v1_pinterest_search'
    data = {'success': True, 'pins': pins, 'credits_charged': charged, 'cursor': 'next-page'}
    result = {'content': [{'type': 'text', 'text': json.dumps(data)}]}
    if shape == 'structured':
        result = {'structuredContent': data, 'content': []}
    elif shape == 'decoded':
        result = data
    return save_result(out, prepared, result)


def mock_photos(monkeypatch):
    downloads = []
    def download(url, path):
        downloads.append(url)
        value = int(url.rsplit('/', 1)[1].split('.')[0])
        Image.new('RGB', (1600, 2400), (value * 20, 40, 80)).save(path, format='JPEG')
    monkeypatch.setattr(fetch, 'download', download)
    return downloads


def test_search_download_sheet_provenance_and_reuse(source, monkeypatch):
    project, out = source
    result_file = mock_search(source, [pin(1), pin(1), pin(2)], query='car selfie')
    downloads = mock_photos(monkeypatch)
    result = fetch.fetch_pinterest('car selfie', out, project, n=2, mcp_result=result_file)
    assert result['candidates'] == 2 and len(downloads) == 2
    saved = json.loads((out / 'people.json').read_text())
    row = saved['candidates'][0]
    assert row['pin_url'] == 'https://pinterest.com/pin/1'
    assert row['source_url'] == 'https://example.invalid/original/1'
    assert row['image_url'] == 'https://example.invalid/1.jpg'
    assert row['inspection'].startswith('unreviewed')
    with Image.open(out / row['file']) as im:
        assert im.size == (720, 1080)
    with Image.open(result['sheets'][0]) as im:
        assert im.size == (720, 320)
    fetch.fetch_pinterest('car selfie', out, project, n=1)
    fetch.fetch_pinterest('car selfie', out, project, n=2)
    assert len(downloads) == 2
    assert fetch.prepare_pinterest_search('car selfie', out, project)['call_mcp'] is False
    receipt = json.loads((out / 'search.json').read_text())
    assert receipt['state'] == 'complete' and receipt['mcp_result']['content']
    assert spent(project, provider='scrapecreators') == 1
    assert spent(project, provider='kie') == 0


def test_missing_budget_stops_before_mcp_preparation(source):
    project, out = source
    (project / 'budget.json').write_text('{}')
    with pytest.raises(TaketwoError, match='exceeds'):
        fetch.prepare_pinterest_search('selfie', out, project)
    assert not out.exists()
    assert spent(project, provider='scrapecreators') == 0


def test_uncertain_search_not_repeated_and_original_result_recovers(source):
    project, out = source
    prepared = fetch.prepare_pinterest_search('selfie', out, project)
    # The agent may have called MCP but lost its response. Never authorize a second call.
    with pytest.raises(TaketwoError, match='uncertain'):
        fetch.prepare_pinterest_search('selfie', out, project)
    with pytest.raises(TaketwoError, match='uncertain'):
        fetch.pinterest_search('selfie', out, project)
    assert spent(project, provider='scrapecreators') == 1
    result_file = save_result(out, prepared, {'pins': [], 'credits_charged': 1})
    assert fetch.pinterest_search('selfie', out, project, mcp_result=result_file)['pins'] == []


def test_explicit_cursor_and_query_mismatch(source):
    project, out = source
    result_file = mock_search(source, [], cursor='page-two')
    assert json.loads(result_file.read_text())['arguments'] == {'query': 'selfie', 'cursor': 'page-two'}
    fetch.pinterest_search('selfie', out, project, cursor='page-two', mcp_result=result_file)
    with pytest.raises(TaketwoError, match='another search'):
        fetch.pinterest_search('news studio', out, project)
    assert spent(project, provider='scrapecreators') == 1


def test_bad_image_recovers_from_saved_search(source, monkeypatch):
    project, out = source
    result_file = mock_search(source, [pin(1)])
    monkeypatch.setattr(fetch, 'download', lambda url, dst: dst.write_text('<html>not a photo</html>'))
    with pytest.raises(TaketwoError, match='no candidate'):
        fetch.fetch_pinterest('selfie', out, project, mcp_result=result_file)
    assert not list(out.glob('*.download'))
    mock_photos(monkeypatch)
    assert fetch.fetch_pinterest('selfie', out, project)['candidates'] == 1
    assert spent(project, provider='scrapecreators') == 1


def test_cached_provider_result_can_charge_zero(source):
    project, out = source
    result_file = mock_search(source, [], charged=0)
    assert fetch.fetch_pinterest('selfie', out, project, mcp_result=result_file)['candidates'] == 0
    fetch.fetch_pinterest('selfie', out, project, mcp_result=result_file)
    assert spent(project, provider='scrapecreators') == 0


def test_no_pinner_avatar_fallback():
    assert fetch.pinterest_image({'pinner': {'image_large_url': 'https://example.invalid/avatar.jpg'}}) is None


def test_tiny_source_is_not_upscaled(source, monkeypatch):
    project, out = source
    result_file = mock_search(source, [pin(1, (90, 160))])
    monkeypatch.setattr(fetch, 'download', lambda url, dst: Image.new('RGB', (90, 160), 'red').save(dst, format='JPEG'))
    fetch.fetch_pinterest('selfie', out, project, mcp_result=result_file)
    row = json.loads((out / 'people.json').read_text())['candidates'][0]
    assert (row['width'], row['height']) == (90, 160)


@pytest.mark.parametrize('shape', ['text', 'structured', 'decoded'])
def test_mcp_result_forms(source, shape):
    project, out = source
    result_file = mock_search(source, [pin(1)], shape=shape)
    data = fetch.pinterest_search('selfie', out, project, mcp_result=result_file)
    assert data['pins'] == [pin(1)] and data['cursor'] == 'next-page'


@pytest.mark.parametrize('result', [
    {'isError': True, 'structuredContent': {'pins': []}},
    {'content': [{'type': 'text', 'text': 'provider unavailable'}]},
    {'structuredContent': {'success': False, 'pins': []}},
    {'pins': None},
    [],
])
def test_failed_mcp_result_retained_without_retry_or_refund(source, result):
    project, out = source
    prepared = fetch.prepare_pinterest_search('selfie', out, project)
    result_file = save_result(out, prepared, result)
    with pytest.raises(TaketwoError):
        fetch.pinterest_search('selfie', out, project, mcp_result=result_file)
    record = json.loads((out / 'search.json').read_text())
    assert record['state'] == 'uncertain' and record['mcp_result'] == result
    with pytest.raises(TaketwoError, match='uncertain'):
        fetch.prepare_pinterest_search('selfie', out, project)
    assert spent(project, provider='scrapecreators') == 1


@pytest.mark.parametrize('field,value', [('request_id', 'another-call'), ('arguments', {'query': 'another search'})])
def test_wrong_result_cannot_complete_receipt(source, field, value):
    project, out = source
    result_file = mock_search(source, [])
    envelope = json.loads(result_file.read_text())
    envelope[field] = value
    result_file.write_text(json.dumps(envelope))
    with pytest.raises(TaketwoError, match='prepared request_id'):
        fetch.pinterest_search('selfie', out, project, mcp_result=result_file)
    assert json.loads((out / 'search.json').read_text())['state'] == 'requested'
    assert spent(project, provider='scrapecreators') == 1


def test_import_requires_preparation(source):
    project, out = source
    with pytest.raises(TaketwoError, match='--prepare'):
        fetch.pinterest_search('selfie', out, project, mcp_result=project / 'result.json')
    assert not out.exists() and spent(project, provider='scrapecreators') == 0


def test_other_project_cannot_settle_reservation(source):
    project, out = source
    result_file = mock_search(source, [], charged=0)
    other = project / 'other'
    other.mkdir()
    with pytest.raises(TaketwoError, match='prepared in this project'):
        fetch.pinterest_search('selfie', out, other, mcp_result=result_file)
    assert spent(project, provider='scrapecreators') == 1
    assert spent(other, provider='scrapecreators') == 0


def test_settlement_is_idempotent_after_interrupted_receipt_write(source, monkeypatch):
    project, out = source
    result_file = mock_search(source, [], charged=0)
    save = fetch._save_json
    def interrupted(path, value):
        if value.get('state') == 'complete':
            raise OSError('disk unavailable after ledger settlement')
        save(path, value)
    monkeypatch.setattr(fetch, '_save_json', interrupted)
    with pytest.raises(OSError):
        fetch.pinterest_search('selfie', out, project, mcp_result=result_file)
    assert spent(project, provider='scrapecreators') == 0
    monkeypatch.setattr(fetch, '_save_json', save)
    fetch.pinterest_search('selfie', out, project, mcp_result=result_file)
    assert spent(project, provider='scrapecreators') == 0


def test_legacy_rest_receipt_reused_without_key_or_spend(source):
    project, out = source
    out.mkdir()
    record = {'request': {'query': 'selfie'}, 'state': 'complete',
              'endpoint': 'https://api.scrapecreators.com/v1/pinterest/search',
              'response': {'success': True, 'pins': [], 'credits_charged': 1}}
    (out / 'search.json').write_text(json.dumps(record))
    assert fetch.prepare_pinterest_search('selfie', out, project)['call_mcp'] is False
    assert fetch.fetch_pinterest('selfie', out, project)['candidates'] == 0
    assert json.loads((out / 'search.json').read_text()) == record
    assert spent(project, provider='scrapecreators') == 0


def test_cli_prepare_import_and_reuse(source):
    project, out = source
    command = [sys.executable, str(Path(fetch.__file__)), 'pinterest', 'selfie',
               '--project', str(project), '--out', str(out)]
    def run(*args):
        return json.loads(subprocess.run([*command, *args], check=True, capture_output=True, text=True).stdout)
    prepared = run('--prepare')
    assert prepared['call_mcp'] is True
    result_file = save_result(out, prepared, {'content': [{'type': 'text', 'text': '{"pins":[],"credits_charged":0}'}]})
    assert run('--mcp-result', str(result_file))['candidates'] == 0
    assert run()['candidates'] == 0
    assert run('--prepare')['call_mcp'] is False
    assert spent(project, provider='scrapecreators') == 0
