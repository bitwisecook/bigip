# BIG-IP Pages

This repository publishes [BIG-IP tools and documentation](https://bitwisecook.github.io/bigip/).

- `/bigip/sdk/` contains the manuals and API references from [bigip-control-rs](https://github.com/bitwisecook/bigip-control-rs).
- `/bigip/report/` contains the browser generator and example estate from [bigip-report](https://github.com/bitwisecook/bigip-report).
- [Tcl-LSP](https://bitwisecook.github.io/tcl-lsp/) publishes its own Tcl tools.

The Pages workflow calls each repository's build workflow at a pinned revision.
It builds both sites from exact commits and keeps the original UTC render dates
when it assembles the shared site. The deployed `build-info.json` records the
commits, versions and render dates.

The hub and its two Getting started guides share a language picker. The
`lang` query parameter makes selections shareable and carries them across
guide links. The browser also remembers the selection for visits without a
language in the URL. The native manuals have a direct link back to the hub.
Keep language routes in `tools/onboarding.py` aligned with the SDK producer.
Assembly checks that each native manual and linked estate section exists.

The [visual style guide](style-guide/index.html) defines the Golden Oat and
Glacier palette, shapes and components for the docs and Control Offsite.
Use [the shared CSS tokens](style-guide/tokens.css) in consuming themes.
