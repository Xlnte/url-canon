"""url_canon: canonical URL normalization + content-key hashing.

One implementation of a dedup-key contract, so that every service that hashes a URL gets the
same key:

    normalize_url(url)      -- canonical string form
    mint_object_key(url)    -- sha256 hex of the canonical form
    content_key(url)        -- alias of mint_object_key

PURITY INVARIANT: normalize_url makes NO network/IO/clock call. The output is locked by
tests/test_vectors.py against tests/vectors/object_key_vectors.json.
"""
from ._impl import normalize_url, mint_object_key

content_key = mint_object_key

__all__ = ["normalize_url", "mint_object_key", "content_key"]
