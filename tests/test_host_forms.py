"""Regression: IPv6 literals keep their brackets; a trailing root dot is the same host."""
import pytest

from url_canon import content_key, normalize_url


@pytest.mark.parametrize("raw,want", [
    ("http://[2001:db8::1]/x", "https://[2001:db8::1]/x"),
    ("https://[::1]:8080/", "https://[::1]/"),
    ("https://[2001:DB8::1]/a?b=1", "https://[2001:db8::1]/a?b=1"),
    ("https://example.com./a", "https://example.com/a"),
    ("http://user@Example.com.:80/", "https://example.com/"),
    ("https://www.example.com../", "https://example.com/"),
])
def test_host_forms(raw, want):
    assert normalize_url(raw) == want


def test_trailing_dot_same_key():
    assert content_key("https://example.com./p") == content_key("https://example.com/p")


def test_ipv6_not_confusable_with_host_port():
    assert normalize_url("https://[::1]/") != normalize_url("https://::1/")
