"""Create a project only when needed; inspect local setup without making API calls."""
import argparse
import importlib.util
import json
import re
import shutil
from _common import ROOT, TaketwoError, env, env_files, now, workspace


def new_project(slug):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise TaketwoError('use a lowercase project slug with letters, numbers and hyphens')
    out = workspace() / 'projects' / slug
    if out.exists():
        raise TaketwoError(f'{out} already exists; resume it')
    try:
        out.mkdir(parents=True)
    except OSError as e:
        raise TaketwoError(f'cannot create {out}: {e.strerror}; run from a writable working folder or set TAKETWO_WORKSPACE') from e
    (out / 'brief.md').write_text('# Brief\n\nWrite the user’s actual request, audience, product facts, reference links, supplied assets, requested variants and constraints here.\n\nRecord existing spending authorization in budget.json. Zero means no spend; null explicitly records uncapped authorization for that currency. Do not ask again when the user already authorized the work.\n')
    (out / 'project.md').write_text(f'# {slug}\n\nCreated {now()}.\n\n## Current direction\n\n## Decisions, sources and accepted assets\n\n## Work and review evidence\n\n## Next action\n')
    (out / 'budget.json').write_text(json.dumps({'usd': 0, 'kie_credits': 0, 'higgsfield_credits': 0, 'scrapecreators_credits': 0}, indent=2)+'\n')
    return {'project': str(out), 'files': ['brief.md', 'project.md', 'budget.json']}


def doctor():
    executables = {name: shutil.which(name) for name in ('ffmpeg', 'ffprobe', 'yt-dlp', 'node', 'browser-harness')}
    modules = {name: importlib.util.find_spec(name) is not None for name in ('requests', 'numpy', 'PIL')}
    keys = {name: bool(env(name, False)) for name in ('KIE_API_KEY', 'ELEVENLABS_API_KEY', 'WHISPER_API_KEY', 'SCRAPECREATORS_API_KEY', 'UPLOAD_SUPABASE_URL', 'UPLOAD_SUPABASE_KEY', 'UPLOAD_BUCKET')}
    return {'local_editing_ready': bool(executables['ffmpeg'] and executables['ffprobe'] and all(modules.values())),
            'executables': executables, 'python_modules': modules, 'credentials_configured': keys,
            'provider_access': 'not contacted; configured credentials do not prove access or credit',
            'taketwo_root': str(ROOT), 'projects_folder': str(workspace() / 'projects'),
            'env_files': {str(p): p.exists() for p in env_files()},
            'legacy_repo_required': False}


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command',choices=['new','doctor']);ap.add_argument('slug',nargs='?')
    a=ap.parse_args()
    if a.command=='new' and not a.slug:ap.error('new needs a slug')
    try:
        print(json.dumps(new_project(a.slug) if a.command=='new' else doctor(),indent=2))
    except TaketwoError as e:
        ap.exit(1,str(e)+'\n')
