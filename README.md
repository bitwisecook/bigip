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

The [visual style guide](https://bitwisecook.github.io/bigip/style-guide/)
defines the Golden Oat and Glacier palette, shapes and components for BIG-IP
docs and applications. Tcl-LSP has its own design.

The private BIG-IP design repository owns the guide and CSS. This hub
publishes the three approved release files from the pinned
[design bundle](vendor/bigip-design/source.json). Pages verifies the file
hashes and needs no private repository credentials. Use the same pinned
[tokens](vendor/bigip-design/style-guide/tokens.css) in consumer builds.

To update the bundle from an authorised local checkout, run:

```sh
python3 tools/design_kit.py /path/to/bigip-design v1.0.0
```

Commit the updated assets and source manifest together.
