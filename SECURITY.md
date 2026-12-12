# Security policy

This repository publishes measured research artifacts and tooling. Its attack surface is
small, but two areas deserve care:

- **The dashboard** (`docs/index.html`) is a static page that reads `docs/feed.json`. Feed
  content is rendered as text; if you add rendering code, never inject feed strings as raw
  HTML.
- **The tools and validators** parse JSON and Markdown from this repository. They are not
  intended to process untrusted input from the network; `tools/feed_query.py` fetches the
  published feed over HTTPS only.

## Reporting

If you find a vulnerability, please open a private report (GitHub Security Advisories on
this repository) rather than a public issue. Include the affected file, a reproduction and
the impact. We will acknowledge within a reasonable delay and credit you in the fix unless
you prefer otherwise.

## Scope

Not in scope: the scientific claims themselves (open an issue with a reproduction if a
number does not match its report), and the third-party libraries listed in
`requirements.txt`.
