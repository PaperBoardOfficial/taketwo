# Openverse audio API recipes

Verified 2026-10-17 against the [official API](https://api.openverse.org/v1/) and
[schema](https://api.openverse.org/v1/schema/). Anonymous requests work without an
Authorization header. Limits can change: honor response rate-limit headers and
`Retry-After` on HTTP 429. Cache searches and selected assets; don't mirror the
catalogue or repeatedly retry throttled requests.

## Search

Run from the repository root. Replace `AD` with the current project. These commands
create only the directory receiving the search file:

```bash
mkdir -p projects/AD/audio
curl --fail-with-body --silent --show-error --max-time 45 --get \
  'https://api.openverse.org/v1/audio/' \
  --data-urlencode 'q=rain' \
  --data-urlencode 'license=cc0' \
  --data-urlencode 'page_size=5' \
  --output projects/AD/audio/rain-search.json
python3 - projects/AD/audio/rain-search.json <<'PY'
import json, sys
data = json.load(open(sys.argv[1]))
for item in data['results']:
    ms = item.get('duration')
    print(json.dumps({
        'id': item['id'], 'title': item['title'],
        'creator': item.get('creator'),
        'seconds': ms / 1000 if ms is not None else None,
        'license': item.get('license'),
        'source_page': item.get('foreign_landing_url'),
        'download_url': item.get('url'),
    }, ensure_ascii=False))
PY
```

Change `q` to the acoustic event. `license=cc0,by` includes attribution-licensed
results. `category=sound_effect` or `category=music` is an optional filter; remove
it if the result set is poor. Other supported parameters include `page`,
`extension`, `source` and `excluded_source`; consult the live schema before adding
filters. A reported result count is a search window, not a total catalogue census.

- `GET /v1/audio/{id}/` retrieves a candidate's detail record.
- `GET /v1/audio/{id}/related/` can help when a promising sound almost fits.
- `GET /v1/audio/stats/` lists providers and counts.

The response includes `id`, `title`, `creator`, `foreign_landing_url`, `url`,
`license`, `license_version`, `license_url`, `attribution`, `duration`, `category`,
and `alt_files`. Fields can be null. **Duration is milliseconds.**

`url` may be a compressed public preview, while an `alt_files` original download
may require a source account. Don't rename a preview `.wav` because the title says
WAV, or assume the source's sample-rate metadata describes the downloaded file.
If the preview is insufficient, obtain the original through its supported access
or pick another asset. Don't bypass source access restrictions.

## Download and retain the source

Open the selected `foreign_landing_url` to check its license and description. Copy
the chosen `url` and use an unused filename; don't overwrite accepted media:

```bash
scripts/taketwo run fetch url 'SELECTED_AUDIO_URL' --out projects/AD/audio/rain.mp3
ffprobe -v error -show_entries format=duration,size:stream=codec_name,sample_rate,channels,bit_rate \
  -of json projects/AD/audio/rain.mp3
```

Save the chosen result with the file hash. Replace `SELECTED_UUID` with the ID from
the search above. The record deliberately starts with unchecked inspection fields;
update them with actual observations, not the successful download status:

```bash
python3 - projects/AD/audio/rain-search.json SELECTED_UUID projects/AD/audio/rain.mp3 <<'PY'
import datetime, hashlib, json, pathlib, sys
search_path, selected_id, filename = sys.argv[1:]
items = json.loads(pathlib.Path(search_path).read_text())['results']
item = next(x for x in items if x['id'] == selected_id)
asset = pathlib.Path(filename)
record = {
    'openverse_result': item,
    'local_file': str(asset),
    'download_url': item['url'],  # Change if an alternate file was actually used.
    'sha256': hashlib.sha256(asset.read_bytes()).hexdigest(),
    'recorded_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source_license_check': {'verified': False, 'notes': None},
    'listening': {'status': 'unlistened', 'notes': None},
    'usage': [],  # Add excerpt, timeline placement and modifications after editing.
}
sidecar = asset.with_name(asset.name + '.source.json')
with sidecar.open('x') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(sidecar)
PY
```

For attribution-licensed assets, carry title, creator, original source link,
license/link and modifications into the delivery credits and publication context.
Keep the provenance record for CC0 assets too. Openverse's generated `attribution`
is a useful starting point, not a replacement for checking the source. See
[Openverse's licensing note](https://openverse.org/about),
[CC0](https://creativecommons.org/publicdomain/zero/1.0/) and
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Live check, not a sound-quality recommendation

On 2026-10-17, anonymous `q=rain&license=cc0&page_size=5` returned five candidates;
the first page's category fields were null. Adding `category=sound_effect` returned
zero. Candidate `a3fcc6d0-c4aa-4c1d-abfe-47287f48777e`,
[“1 Minute Rain (Medium)” by yzhamua](https://freesound.org/people/yzhamua/sounds/188655/),
had CC0 confirmed on its source page. Its public MP3 preview downloaded through
`fetch url`; ffprobe measured about 51.88 seconds, stereo, 44.1 kHz. The source
describes a thunderstorm recording. It was **not auditioned**, so this establishes
search/download operation and source metadata only, not suitability for a rain bed.
