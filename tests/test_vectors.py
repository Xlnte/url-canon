"""url_canon unit tests over the vector file. Locks normalize_url, mint_object_key and
content_key byte for byte.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from url_canon import normalize_url, mint_object_key, content_key

VECTORS = json.loads((Path(__file__).parent / "vectors" / "object_key_vectors.json").read_text())


@pytest.mark.parametrize("vec", VECTORS, ids=[v["input"] for v in VECTORS])
def test_normalize_url_matches_pinned(vec):
    assert normalize_url(vec["input"]) == vec["normalized"]


def test_mint_is_sha256_of_normalized():
    for vec in VECTORS:
        expected = hashlib.sha256(vec["normalized"].encode("utf-8")).hexdigest()
        assert mint_object_key(vec["input"]) == expected


def test_content_key_alias_matches_mint_object_key():
    for vec in VECTORS:
        assert content_key(vec["input"]) == mint_object_key(vec["input"])


def test_mint_byte_contract():
    key = mint_object_key("https://youtu.be/WqWMszBB9t0")
    assert len(key) == 64
    assert key == key.lower()
    assert "\n" not in key and not key.startswith("mp_")
    assert all(c in "0123456789abcdef" for c in key)
