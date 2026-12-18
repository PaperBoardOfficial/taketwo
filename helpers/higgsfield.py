"""Higgsfield OAuth/MCP transport retained from Taketwo. No creative or model routing.

Use provider.py for submitted jobs and local receipts. Existing sign-in state is
shared at ~/.taketwo/higgsfield.json; source prompts never contain credentials.
"""
from __future__ import annotations
import base64
import hashlib
import json
import os
import secrets
import time
import urllib.parse
import requests
from _common import STATE_DIR, TaketwoError
HF_MCP = "https://mcp.higgsfield.ai/mcp"
HF_AUTH = "https://mcp.higgsfield.ai/oauth2/authorize"
HF_TOKEN = "https://mcp.higgsfield.ai/oauth2/token"
HF_CLIENT = "XaeMsGuCwT95womu"
HF_REDIRECT = "http://127.0.0.1:8765/callback"
UA = "taketwo/0.1"
TOK = STATE_DIR / "higgsfield.json"
_rpc = [1]
_SCHEMAS = {}


def _b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")



def hf_login() -> None:
    verifier = _b64url(secrets.token_bytes(64)); challenge = _b64url(hashlib.sha256(verifier.encode()).digest()); state = secrets.token_urlsafe(16)
    url = HF_AUTH + "?" + urllib.parse.urlencode({"response_type": "code", "client_id": HF_CLIENT, "redirect_uri": HF_REDIRECT, "scope": "openid email offline_access", "code_challenge": challenge, "code_challenge_method": "S256", "state": state})
    print("Open this URL in a browser where you are logged in to Higgsfield, approve, then paste the FULL redirect URL you land on (it starts with http://127.0.0.1:8765/callback?...):\n\n" + url + "\n")
    redirect = input("redirect URL: ").strip()
    q = urllib.parse.parse_qs(urllib.parse.urlparse(redirect).query)
    if q.get("state", [""])[0] != state or not q.get("code"):
        raise TaketwoError("bad redirect URL (state mismatch or no code)")
    r = requests.post(HF_TOKEN, data={"grant_type": "authorization_code", "code": q["code"][0], "redirect_uri": HF_REDIRECT, "client_id": HF_CLIENT, "code_verifier": verifier}, headers={"Accept": "application/json", "User-Agent": UA}, timeout=30)
    if r.status_code >= 300:
        raise TaketwoError(f"token exchange failed {r.status_code}: {r.text[:200]}")
    _save_tokens(r.json()); print("signed in:", TOK)



def _save_tokens(tok: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    cur = json.load(open(TOK)) if TOK.exists() else {}
    cur.update({"access_token": tok["access_token"], "refresh_token": tok.get("refresh_token", cur.get("refresh_token")), "expires_at": time.time() + float(tok.get("expires_in", 3600)), "client_id": HF_CLIENT})
    TOK.write_text(json.dumps(cur, indent=1)); os.chmod(TOK, 0o600)



def hf_token(force: bool = False) -> str:
    if not TOK.exists():
        raise TaketwoError("Higgsfield: not signed in. Run: python helpers/provider.py hf login   (or use provider.py kie)")
    t = json.load(open(TOK))
    if force or t["expires_at"] - time.time() < 120:
        r = requests.post(HF_TOKEN, data={"grant_type": "refresh_token", "refresh_token": t["refresh_token"], "client_id": t.get("client_id", HF_CLIENT)}, headers={"Accept": "application/json", "User-Agent": UA}, timeout=30)
        if r.status_code >= 300:
            raise TaketwoError(f"Higgsfield token refresh failed {r.status_code}: {r.text[:200]}; run provider.py hf login again")
        _save_tokens(r.json()); t = json.load(open(TOK))
    return t["access_token"]



def hf_call(name: str, args: dict) -> dict:
    for attempt in range(2):
        tok = hf_token(force=attempt == 1)
        r = requests.post(HF_MCP, headers={"Authorization": f"Bearer {tok}", "User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
                          json={"jsonrpc": "2.0", "id": _rpc[0], "method": "tools/call", "params": {"name": name, "arguments": args}}, timeout=120)
        _rpc[0] += 1
        if r.status_code == 401 and attempt == 0:
            continue
        data = None
        for line in r.text.splitlines():
            if line.startswith("data:"):
                try:
                    data = json.loads(line[5:].strip())
                except Exception:
                    pass
        if data is None:
            try:
                data = json.loads(r.text)
            except Exception:
                raise RuntimeError(f"Higgsfield {name}: unreadable response {r.status_code} {r.text[:200]}")
        if data.get("error"):
            raise RuntimeError(f"Higgsfield {name}: {data['error'].get('message') or data['error']}")
        res = data.get("result") or {}
        text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        structured = res.get("structuredContent")
        blob = f"{text} {json.dumps(structured or '')}"
        if attempt == 0 and any(k in blob.lower() for k in ("session has expired", "session expired", "no longer valid", "re-authorize")):
            continue
        return {"structured": structured, "text": text, "isError": bool(res.get("isError"))}
    raise RuntimeError(f"Higgsfield {name}: unauthorized after refresh")



def ids_in_results(s: dict) -> list[str]:
    """Job ids in a generation-shaped response: results[] items with id, job_id or jobId."""
    items = s.get("results") if isinstance(s.get("results"), list) else s.get("jobs") if isinstance(s.get("jobs"), list) else []
    return [str(x.get("id") or x.get("job_id") or x.get("jobId")) for x in items if isinstance(x, dict) and (x.get("id") or x.get("job_id") or x.get("jobId"))]



def hf_schema(tool: str) -> dict:
    """The tool's own input schema from tools/list (fetched once per process): says whether it takes the {"params": ...} wrapper and
    whether it answers a get_cost preflight. The tool list is the owner of these facts, not this file."""
    if not _SCHEMAS:
        for attempt in range(2):
            tok = hf_token(force=attempt == 1)
            r = requests.post(HF_MCP, headers={"Authorization": f"Bearer {tok}", "User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
                              json={"jsonrpc": "2.0", "id": _rpc[0], "method": "tools/list", "params": {}}, timeout=60)
            _rpc[0] += 1
            if r.status_code != 401 or attempt:
                break
        data = None
        for line in r.text.splitlines():
            if line.startswith("data:"):
                try:
                    data = json.loads(line[5:].strip())
                except Exception:
                    pass
        if data is None:
            try:
                data = r.json()
            except Exception:
                raise RuntimeError(f"Higgsfield tools/list {r.status_code}: {r.text[:200]}")
        for t in (data.get("result") or {}).get("tools") or []:
            _SCHEMAS[t["name"]] = t.get("inputSchema") or {}
        if not _SCHEMAS:
            raise RuntimeError(f"Higgsfield tools/list came back empty ({r.status_code}): {str(data)[:200]}")
    if tool not in _SCHEMAS:
        raise TaketwoError(f"Higgsfield has no tool named {tool!r}; the tool list has {len(_SCHEMAS)} names (provider.py hf tools)")
    return _SCHEMAS[tool]



def hf_models(query: str | None = None, kind: str = "video", limit: int = 100) -> dict:
    """The Higgsfield catalog, the source of truth for every model's parameters, media roles and aspect ratios: get by id, else search,
    else the list for --type. The catalog pages at 20 by default; --limit asks for more in one page."""
    if query and " " not in query:
        s_ = hf_call("models_explore", {"action": "get", "model_id": query}).get("structured") or {}
        if s_ and "error" not in s_:
            return s_
    if query:
        s_ = hf_call("models_explore", {"action": "search", "query": query, "type": kind, "limit": limit}).get("structured") or {}
        if s_ and "error" not in s_ and (s_.get("models") or s_.get("results") or s_.get("items")):
            return s_
    return hf_call("models_explore", {"action": "list", "type": kind, "limit": limit}).get("structured") or {}

