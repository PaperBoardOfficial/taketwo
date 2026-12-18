"""Verified local stage artifacts, used by compose.py and project-local render code.

    cache = ArtifactCache(project / '.cache' / 'compose')
    picture = cache.stage('picture', inputs, 'picture.mp4', build)

`inputs` must describe all content, settings and implementation dependencies. build
receives a fresh directory and writes the named output there. Never put paid calls
in build: a failed local stage may be run again. Completed stages survive failures
elsewhere; incomplete stages are never hits. Per-key process locks prevent duplicate
local work. Manifests and append-only run events record executed/reused/failed work.
Deleting the project cache only loses local reuse, not delivered videos or sources.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import re
import time
import uuid
from pathlib import Path


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def content_key(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


class ArtifactCache:
    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        self.run_id = uuid.uuid4().hex
        self.events = []
        self.log = self.root / 'runs' / f'{self.run_id}.jsonl'

    def record(self, **event):
        event = {'time': time.time(), 'run': self.run_id, **event}
        self.events.append(event)
        self.log.parent.mkdir(parents=True, exist_ok=True)
        with self.log.open('a') as f:
            f.write(json.dumps(event, sort_keys=True) + '\n')

    def stage(self, name: str, inputs: dict, output: str, build, *, reuse: bool = True) -> Path:
        if not re.fullmatch(r'[a-z][a-z0-9_-]*', name) or Path(output).name != output:
            raise ValueError('stage needs a simple name and an output filename')
        inputs = json.loads(json.dumps(inputs, allow_nan=False))
        key = content_key({'stage': name, 'inputs': inputs})
        parent = self.root / name
        parent.mkdir(parents=True, exist_ok=True)
        dest = parent / key
        with (parent / f'{key}.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if reuse and dest.exists():
                try:
                    m = json.loads((dest / 'manifest.json').read_text())
                    valid = (isinstance(m['run'], str) and m['key'] == key and m['inputs'] == inputs and m['output'] == output
                             and file_hash(dest / output) == m['sha256'])
                except (OSError, ValueError, KeyError, TypeError):
                    valid = False
                if valid:
                    self.record(stage=name, key=key, status='reused', artifact=str(dest / output),
                                built_by=m['run'], sha256=m['sha256'])
                    return dest / output
                invalid = parent / f'{key}.invalid-{uuid.uuid4().hex}'
                dest.rename(invalid)
                self.record(stage=name, key=key, status='invalid', artifact=str(invalid))
            attempt = parent / f'{key}.attempt-{uuid.uuid4().hex}'
            attempt.mkdir()
            started = time.monotonic()
            self.record(stage=name, key=key, status='started', artifact=str(attempt), reuse_enabled=reuse)
            try:
                build(attempt)
                result = attempt / output
                if not result.is_file() or not result.stat().st_size:
                    raise RuntimeError(f'{name} did not produce nonempty {output}')
                digest = file_hash(result)
                manifest = {'key': key, 'inputs': inputs, 'output': output, 'sha256': digest, 'run': self.run_id}
                (attempt / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
                # Untracked custom work remains an attempt, never a reusable entry.
                if reuse:
                    attempt.rename(dest)
                else:
                    dest = attempt
                self.record(stage=name, key=key, status='executed', artifact=str(dest / output),
                            sha256=digest, seconds=round(time.monotonic() - started, 3))
                return dest / output
            except BaseException as e:
                self.record(stage=name, key=key, status='failed', artifact=str(attempt),
                            error=f'{type(e).__name__}: {e}', seconds=round(time.monotonic() - started, 3))
                raise
