# url_canon

Canonical URL normalization and content-key hashing for deduplication. Pure Python, no
dependencies, no network, no clock.

```python
from url_canon import normalize_url, mint_object_key, content_key

normalize_url("http://WWW.Example.com./a/?utm_source=x&b=2&a=1#frag")
# 'https://example.com/a?a=1&b=2'

content_key(url) == mint_object_key(url)   # sha256 hex of the normalized URL
```

## What normalization does

| Part | Rule |
|---|---|
| Scheme | forced to `https` |
| Host | lowercased; user info and port removed; trailing dot removed; leading `www.` and `m.` removed; IPv6 literals keep brackets |
| YouTube | `youtu.be`, `shorts`, `embed`, `v` and `watch` forms collapse to `https://www.youtube.com/watch?v=<id>` |
| Path | percent-escapes uppercased; trailing slash removed; empty path becomes `/` |
| Query | `utm_*` and common click-tracking keys removed; remaining tokens sorted by bytes, not re-encoded |
| Fragment | removed |
| Non-URL input | returned unchanged |

The rules are lossy by design: two URLs that differ only in scheme, port, `www.` or fragment get
the same key. Check that this suits your data before you use the key as an identity.

The behaviour is pinned by `tests/vectors/object_key_vectors.json`. A change to a vector changes
stored keys, so treat it as a breaking change.

## Install

```bash
pip install "url_canon @ git+https://github.com/Xlnte/url-canon.git@main"
```

Requires Python 3.10 or later.

## Test

```bash
pip install -e ".[test]"
pytest
```

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
