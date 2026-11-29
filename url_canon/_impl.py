"""Pure-string URL normalization + sha256 key mint.

PURITY INVARIANT: normalize_url makes NO network/IO/clock call. Redirect unwrapping and
enrichment belong to your intake step, never inside the hash; otherwise the key would be
non-deterministic and the test vectors that lock it would be worthless.

object_key = sha256(normalize_url(url)) hex: 64-char lowercase, no prefix/salt/newline.

Query handling is raw token surgery (no decode / re-encode) with a case-folded denylist and a
byte-order token sort, so that a SQL implementation can match it byte for byte. Locked by
tests/test_vectors.py.
"""
from __future__ import annotations

import hashlib
import re
from urllib.parse import urlsplit, parse_qsl

_YT_HOSTS = {"youtube.com", "youtu.be"}
_YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
_YT_PATH = re.compile(r"^/(?:shorts|embed|v)/([A-Za-z0-9_-]{11})")
# Denylist: any utm_* (prefix) plus this exact (case-folded) set.
_DENY = {"gclid", "fbclid", "msclkid", "mc_eid", "igshid", "si",
         "ref", "ref_src", "yclid", "_branch_match_id"}
_PCT = re.compile(r"%[0-9A-Fa-f]{2}")


def _pct_upper(s: str) -> str:
    """Normalize percent-encoding to uppercase hex: %2f -> %2F."""
    return _PCT.sub(lambda m: m.group(0).upper(), s)


def _strip_host_prefix(host: str) -> str:
    for p in ("www.", "m."):
        if host.startswith(p):
            return host[len(p):]
    return host


def _denied(key: str) -> bool:
    k = key.lower()
    return k.startswith("utm_") or k in _DENY


def _youtube_id(host: str, path: str, qpairs: list[tuple[str, str]]) -> str | None:
    if host == "youtu.be":
        cand = path.lstrip("/").split("/", 1)[0]
        return cand if _YT_ID.match(cand) else None
    if host == "youtube.com":
        if path == "/watch":
            for k, v in qpairs:
                if k == "v" and _YT_ID.match(v):
                    return v
        m = _YT_PATH.match(path)
        if m:
            return m.group(1)
    return None


def normalize_url(raw_url: str) -> str:
    """Pure-string canonical form. Non-URL input returned unchanged."""
    s = (raw_url or "").strip()
    parts = urlsplit(s)
    if not parts.scheme or not parts.netloc:
        return raw_url  # non-URL passthrough

    # parts.hostname is lowercased and strips userinfo + port (matches SQL host scrubbing).
    host = (parts.hostname or "").lower()
    # FQDN root dot is the same host: example.com. == example.com. IPv6 literals keep their
    # brackets, because urlsplit().hostname strips them and a bare '2001:db8::1' is ambiguous with host:port.
    host = _strip_host_prefix(host.rstrip(".")) if ":" not in host else f"[{host}]"

    # YouTube rule: collapse to canonical watch form, keep `v` only.
    if host in _YT_HOSTS:
        vid = _youtube_id(host, parts.path, parse_qsl(parts.query, keep_blank_values=True))
        if vid:
            return f"https://www.youtube.com/watch?v={vid}"

    # General URL: scheme->https, percent-upper path, trailing-slash, root '/'.
    path = _pct_upper(parts.path) or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    if path == "":
        path = "/"

    # Query: RAW token surgery (no decode/re-encode) — drop empties, denylist by case-folded
    # key, keep blanks, sort whole tokens by UTF-8 bytes (== SQL ORDER BY tok COLLATE "C").
    kept = [tok for tok in parts.query.split("&") if tok != "" and not _denied(tok.split("=", 1)[0])]
    kept.sort(key=lambda t: t.encode("utf-8"))
    query = "&".join(kept)

    return f"https://{host}{path}" + (f"?{query}" if query else "")


def mint_object_key(raw_url: str) -> str:
    """sha256 hex of normalize_url(raw_url): 64-char lowercase, no prefix/salt/newline."""
    return hashlib.sha256(normalize_url(raw_url).encode("utf-8")).hexdigest()
