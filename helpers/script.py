"""Keep selected dialogue identical across authored scripts and provider requests.

    script.py project script.json --segment hook
    script.py bind script.json --segment hook --template prompt.txt --out prompt.json

No automatic word rewriting, sentence splitting or model-specific pace rules.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path
from _common import TaketwoError

def project(path, segment):
    """Project one authored segment; no spelling or number conversion is implicit."""
    import hashlib
    from moments import parse
    source = Path(path).resolve()
    try:
        data = json.loads(source.read_text())
    except (OSError, ValueError) as e:
        raise TaketwoError(f"cannot read script source {source}: {e}") from e
    if not isinstance(data, dict) or set(data) != {"revision", "segments"}:
        raise TaketwoError("script source requires exactly revision and segments")
    if not isinstance(data["revision"], str) or not data["revision"].strip():
        raise TaketwoError("script revision must be a nonempty string")
    segments = data["segments"]
    if not isinstance(segments, dict) or not segments or any(not isinstance(k, str) or not k.strip() for k in segments):
        raise TaketwoError("script segments must be a nonempty object with named segments")
    if not isinstance(segment, str) or segment not in segments:
        raise TaketwoError(f"unknown script segment {segment!r}")
    # Validate the entire source, so a malformed alternative cannot silently persist.
    for name, entry in segments.items():
        if not isinstance(entry, dict) or set(entry) != {"units"} or not isinstance(entry["units"], list) or not entry["units"]:
            raise TaketwoError(f"segment {name!r} requires a nonempty units list")
        for unit in entry["units"]:
            if isinstance(unit, str):
                if not unit.strip():
                    raise TaketwoError(f"segment {name!r} has an empty unit")
                if "@{" in re.sub(r"@\{[^}]*\}", "", unit):
                    raise TaketwoError("unterminated script marker")
                parse(unit)
            elif isinstance(unit, dict) and set(unit) == {"display", "spoken"}:
                for field in ("display", "spoken"):
                    value = unit[field]
                    if not isinstance(value, str) or not value.strip() or "@{" in value or "||" in value:
                        raise TaketwoError(f"paired {field} must be nonempty plain text without markers or cues")
            else:
                raise TaketwoError(f"segment {name!r}: units must be strings or exact display/spoken pairs")
    entry = segments[segment]
    marked = " ".join(u if isinstance(u, str) else u["spoken"] for u in entry["units"])
    tokens, markers, breaks = parse(marked)
    if not tokens:
        raise TaketwoError("the script segment has no spoken words")
    units = []
    index = 0
    for unit in entry["units"]:
        if isinstance(unit, str):
            for token in parse(unit)[0]:
                units.append({"display": token, "spoken": token, "paired": False,
                              "spoken_start": index, "spoken_end": index + 1})
                index += 1
        else:
            end = index + len(unit["spoken"].split())
            units.append({**unit, "paired": True, "spoken_start": index, "spoken_end": end})
            index = end
    digest = hashlib.sha256(json.dumps(entry, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    return {"speech": " ".join(tokens), "display": " ".join(u["display"] for u in units),
            "marked_speech": marked, "units": units, "source": str(source), "segment": segment,
            "segment_sha256": digest, "revision": data["revision"]}


def _render_binding(projection, template):
    if not isinstance(template, str) or template.count("{{speech}}") != 1:
        raise TaketwoError("a bound prompt template needs exactly one {{speech}} placeholder")
    rendered = template.replace("{{speech}}", projection["speech"])
    if "{{speech}}" in rendered:
        raise TaketwoError("unresolved {{speech}} placeholder in script")
    return rendered


def bind(path, segment, template):
    """Freeze a segment hash and rendered dialogue into an explicitly bound prompt."""
    projection = project(path, segment)
    return {"_script_binding": {"source": projection["source"], "segment": segment,
                                "sha256": projection["segment_sha256"], "template": template},
            "text": _render_binding(projection, template)}


def resolve_bindings(value, *, collect=None):
    """Return a new JSON value after local verification of all marked bindings."""
    if isinstance(value, dict):
        if "_script_binding" in value:
            if set(value) != {"_script_binding", "text"}:
                raise TaketwoError("a bound prompt requires exactly _script_binding and text")
            meta = value["_script_binding"]
            if not isinstance(meta, dict) or set(meta) != {"source", "segment", "sha256", "template"}:
                raise TaketwoError("invalid script binding metadata")
            if any(not isinstance(meta[k], str) or not meta[k] for k in meta):
                raise TaketwoError("script binding metadata fields must be nonempty strings")
            if not Path(meta["source"]).is_absolute():
                raise TaketwoError("script binding source must be an absolute path; recreate it with script.bind")
            projection = project(meta["source"], meta["segment"])
            if meta["sha256"] != projection["segment_sha256"]:
                raise TaketwoError(f"stale script binding for segment {meta['segment']!r}; bind the current segment again")
            rendered = _render_binding(projection, meta["template"])
            if value["text"] != rendered:
                raise TaketwoError("bound prompt text was altered; bind the authored template again")
            if collect is not None:
                collect.append(projection)
            return rendered
        return {k: resolve_bindings(v, collect=collect) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve_bindings(v, collect=collect) for v in value]
    if isinstance(value, str) and "{{speech}}" in value:
        raise TaketwoError("unresolved {{speech}} placeholder; use script.bind")
    return value


def load_prompt(path):
    """Read a legacy text prompt or a JSON file containing exactly one bound prompt."""
    try:
        content = Path(path).read_text()
        if Path(path).suffix.lower() != ".json":
            return content
        value = json.loads(content)
    except (OSError, ValueError) as e:
        raise TaketwoError(f"cannot load prompt {path}: {e}") from e
    if not isinstance(value, dict) or "_script_binding" not in value:
        raise TaketwoError("a JSON prompt file must contain a bound prompt from script.bind")
    resolve_bindings(value)
    return value

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("project"); p.add_argument("source"); p.add_argument("--segment", required=True)
    b = sub.add_parser("bind"); b.add_argument("source"); b.add_argument("--segment", required=True); b.add_argument("--template", required=True); b.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "project":
        print(json.dumps(project(a.source, a.segment), indent=2))
    else:
        bound = bind(a.source, a.segment, Path(a.template).read_text())
        Path(a.out).write_text(json.dumps(bound, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (TaketwoError, OSError) as exc:
        sys.exit(f"refused: {exc}")
