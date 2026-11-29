# Changelog

## 1.1.0

`normalize_url`: IPv6 literal hosts keep their brackets (`https://[2001:db8::1]/` was the ambiguous
`https://2001:db8::1/`), and a trailing root dot is dropped (`example.com.` == `example.com`).
Keys for all other URLs are unchanged.

## 1.0.0

Initial release.
