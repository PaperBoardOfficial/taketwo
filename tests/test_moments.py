import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "helpers"))
import moments  # noqa: E402

WORDS = [{"text": t, "start": i * 0.5, "end": i * 0.5 + 0.4, "type": "word"} for i, t in enumerate(
    "Hold on could they owe you money Receipts only for larger claims".split())]
SCRIPT = "Hold on, || @{q}could they owe @{owed!}you money?@{/q} || @{~receipts!}Receipts are only for larger claims."


def test_parse_strips_markers_and_breaks():
    tokens, markers, breaks = moments.parse(SCRIPT)
    assert tokens == "Hold on, could they owe you money? Receipts are only for larger claims.".split()
    assert [m["name"] for m in markers] == ["q", "owed", "q", "receipts"] and breaks == [2, 7]


def test_moments_and_selections_take_the_heard_times():
    r = moments.resolve(SCRIPT, WORDS)
    assert r["moments"]["owed"] == 2.5                 # start of "you", the 6th heard word
    assert r["selections"]["q"] == [1.0, 3.4]          # start of "could" to end of "money"
    assert r["moments"]["receipts"] == 3.4             # left-absorbing: end of the previous word
    assert r["words"][2]["break_before"] is True and r["words"][7]["break_before"] is True
    assert [w["text"] for w in r["words"]][:3] == ["Hold", "on,", "could"]   # script text on heard timings


def test_script_word_the_asr_dropped_still_gets_a_time():
    heard = [w for w in WORDS if w["text"] != "they"]
    r = moments.resolve(SCRIPT, heard)
    assert r["selections"]["q"][0] == 1.0 and len(r["words"]) == 13   # 13 script words, all timed, "they" on a split slot


def test_edl_references_resolve_and_unknown_names_are_refused():
    r = moments.resolve(SCRIPT, WORDS)
    edl = {"overlays": [{"kind": "super", "at": "@q", "until": "@q.end"}, {"kind": "stamp", "at": "@owed", "until": "@owed+0.8"}],
           "audio": {"sfx": [{"src": "x.mp3", "at": "@receipts-0.1"}]}, "segments": [{"src": "a.mp4", "at": 0}]}
    out = moments.resolve_edl(edl, r)
    assert out["overlays"][0]["at"] == 1.0 and out["overlays"][0]["until"] == 3.4
    assert out["overlays"][1]["until"] == 3.3 and out["audio"]["sfx"][0]["at"] == 3.3 and out["segments"][0]["at"] == 0
    with pytest.raises(moments.TaketwoError):
        moments.resolve_edl({"at": "@nowhere"}, r)
    with pytest.raises(moments.TaketwoError):
        moments.resolve_edl({"at": "@owed.end"}, r)


def test_unbalanced_selection_is_refused():
    with pytest.raises(moments.TaketwoError):
        moments.resolve("@{a}never closed", WORDS[:2])


def test_cli(tmp_path):
    (tmp_path / "s.txt").write_text(SCRIPT); (tmp_path / "w.json").write_text(json.dumps({"words": WORDS}))
    (tmp_path / "e.json").write_text(json.dumps({"overlays": [{"at": "@owed", "until": "@q.end"}]}))
    r = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "helpers" / "moments.py"), str(tmp_path / "s.txt"), str(tmp_path / "w.json"),
                        "--edl", str(tmp_path / "e.json"), "--out", str(tmp_path / "o.json"), "--words-out", str(tmp_path / "wm.json")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert json.load(open(tmp_path / "o.json"))["overlays"][0] == {"at": 2.5, "until": 3.4}
    assert json.load(open(tmp_path / "wm.json"))["words"][2]["break_before"] is True


def test_marker_on_a_word_the_take_never_spoke_is_refused_and_the_words_are_listed():
    # E04 fixture (2026-09-24): take 2 of the ice-bath clone never spoke one sentence; a transcript fix
    # gives those words borrowed times, and nothing downstream may treat that as evidence they were spoken.
    heard = [w for w in WORDS if w["text"] != "they"]
    r = moments.resolve(SCRIPT, heard)
    assert r["unresolved"] == ["they", "are"] and [w["text"] for w in r["words"] if w.get("inferred")] == ["they", "are"]   # "are" is dropped by the fixture too
    with pytest.raises(moments.TaketwoError, match="did not return"):
        moments.resolve("Hold on, could @{x!}they owe you money? Receipts are only for larger claims.", heard)
    with pytest.raises(moments.TaketwoError, match="did not return"):
        moments.resolve("Hold on, could they@{~x!} owe you money? Receipts are only for larger claims.", heard)
    ok = moments.resolve("Hold on, could they @{x!}owe you money? Receipts are only for larger claims.", heard)
    assert ok["moments"]["x"] == 2.0  # a heard word next to the gap still binds
    # a reviewed correction binds: the words are marked reviewed by fix_words, so resolve accepts the marker
    reviewed = [dict(w) for w in heard]
    import transcribe
    fixed = transcribe.fix_words(reviewed, "Hold on, could they owe you money? Receipts are only for larger claims.", reviewed="listened 2026-09-25")
    assert all(w.get("reviewed") for w in fixed if w.get("inferred"))



def test_second_correction_and_deletion_are_refused_downstream():
    """Follow-up audit 2026-09-25: a stale listening or a dropped negation must not certify a marker (F1, F2)."""
    import transcribe
    def heard(text, step=0.3):
        return [{"text": w, "start": round(i * step, 3), "end": round(i * step + step, 3)} for i, w in enumerate(text.split())]
    c1 = transcribe.fix_words(heard("we saw offers today"), "we found offers today", reviewed="listened: found")
    assert moments.resolve("we @{x!}found offers today", c1)["moments"]["x"] == 0.3        # reviewed: the marker binds
    c2 = transcribe.fix_words(c1, "we stole offers today")
    with pytest.raises(moments.TaketwoError, match="did not return"):
        moments.resolve("we @{x!}stole offers today", c2)                                  # the audit's reproduction, now refused
    d1 = transcribe.fix_words(heard("you do not qualify"), "you do qualify")
    with pytest.raises(moments.TaketwoError, match="did not return"):
        moments.resolve("you do @{x!}qualify", d1)                                         # the dropped negation pins to "qualify"
    d1r = transcribe.fix_words(heard("you do not qualify"), "you do qualify", reviewed="listened: she says do qualify, the not is an ASR insertion")
    assert moments.resolve("you do @{x!}qualify", d1r)["moments"]["x"] == 0.9


def test_source_cut_is_not_a_deletion():
    """Verification 2026-09-25 (F2.3): words removed with their audio leave nothing to flag; the same text deleted while the audio words stay is flagged."""
    import transcribe
    def heard(text, step=0.3):
        return [{"text": w, "start": round(i * step, 3), "end": round(i * step + step, 3)} for i, w in enumerate(text.split())]
    cut = [w for w in heard("check if you qualify today") if w["text"] != "today"]      # a words file re-derived from the cut audio
    fixed = transcribe.fix_words(cut, "check if you qualify")
    assert not any(w.get("inferred") for w in fixed) and moments.resolve("check if you @{x!}qualify", fixed)["moments"]["x"] == 0.9
    mid = [w for w in heard("check if you qualify today") if w["text"] != "you"]         # a cut in the middle
    assert not any(w.get("inferred") for w in transcribe.fix_words(mid, "check if qualify today"))
    kept = transcribe.fix_words(heard("check if you qualify today"), "check if you qualify")   # the audio still says "today"
    assert kept[-1]["dropped"] == ["today"] and kept[-1]["dropped_windows"] == [[1.2, 1.5]]
    with pytest.raises(moments.TaketwoError, match="did not return"):
        moments.resolve("check if you @{x!}qualify", kept)
