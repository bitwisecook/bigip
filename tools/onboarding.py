"""Render shared onboarding pages with direct links into the producer's SDK site."""

from dataclasses import dataclass
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class Language:
    label: str
    native: str
    guide: str
    estate_section: str = "rehearse-checkout-publication-and-rollback"


NODE = "bindings/js/docs/getting-started.html"
LANGUAGES = {
    "rust": Language("Rust", "rustdoc/bigip_control/index.html", "crates/control/docs/getting-started.html"),
    "python": Language("Python", "python-api/index.html", "bindings/python/docs/getting-started.html",
                       "rehearse-an-application-across-ltm-and-dns"),
    "swift": Language("Swift", "swift-api/documentation/index.html", "bindings/swift/docs/getting-started.html",
                      "plan-and-preview-an-estate"),
    "kotlin": Language("Kotlin", "kotlin-api/index.html", "bindings/kotlin/docs/getting-started.html",
                       "plan-a-deployment-across-ha-and-dns"),
    "go": Language("Go", "go-api/index.html", "bindings/go/docs/getting-started.html"),
    "ruby": Language("Ruby", "ruby-api/index.html", "bindings/ruby/docs/getting-started.html"),
    "java": Language("Java", "java-api/index.html", "bindings/java/docs/getting-started.html"),
    "javascript": Language("JavaScript", "typescript-api/index.html", NODE),
    "typescript": Language("TypeScript", "typescript-api/index.html", NODE),
    "c": Language("C", "c-family-api/index.html", "bindings/c/docs/getting-started.html"),
    "cpp": Language("C++", "c-family-api/cpp_binding.html", "bindings/cpp/docs/getting-started.html"),
    "tcl": Language("Tcl", "tcl-api/index.html", "bindings/tcl/docs/getting-started.html"),
    "wasm": Language("WebAssembly", "wasm-api/index.html", "bindings/wasm/docs/getting-started.html"),
}

HEADER = """<a class="skip" href="#main">Skip to content</a>
  <header>
    <div class="wrap">
      <a class="brand" href="{root}" data-carry-language>BIG-IP</a>
      <nav aria-label="Main navigation">
        {getting_started}
        <a href="{root}sdk/rustdoc/bigip_control/index.html" data-current-manual>Rust native docs</a>
        <a href="{root}sdk/docs/design/layers.html">Architecture</a>
        <a href="{root}report/">Report</a>
      </nav>
    </div>
  </header>"""

GUIDES = {
    "device": "Configure one BIG-IP",
    "estate": "Deploy to an estate",
}


def language_picker(root, journey, is_home):
    tabs = []
    panels = []
    for key, language in LANGUAGES.items():
        tab_id = f"{journey}-tab-{key}"
        panel_id = f"{journey}-{key}"
        tabs.append(
            f'<a id="{tab_id}" href="#{panel_id}" aria-controls="{panel_id}" '
            f'data-language="{key}">{language.label}</a>'
        )
        if is_home:
            target = f"{root}getting-started/{journey}.html?lang={key}"
            label = f"Start in {language.label}"
        else:
            section = f"#{language.estate_section}" if journey == "estate" else ""
            target = f"{root}sdk/{language.guide}{section}"
            label = f"{language.label} steps and examples"
        panels.append(
            f'<div class="language-panel" id="{panel_id}" aria-labelledby="{tab_id}" '
            f'data-panel-language="{key}">'
            f'<a class="start" href="{target}">{label}</a>'
            f'<a href="{root}sdk/{language.native}" data-native-reference>{language.label} native docs</a>'
            "</div>"
        )
    return (
        '<div class="language-picker">'
        '<p>Language</p>'
        f'<div class="language-tabs" aria-label="Language for {GUIDES[journey]}">{"".join(tabs)}</div>'
        f'{"".join(panels)}</div>'
    )


def native_landing_languages():
    """Route each native landing page back to onboarding, including the shared TypeDoc entry."""
    routes = {}
    for key, language in LANGUAGES.items():
        routes.setdefault(language.native, []).append(key)
    return routes


def assemble_onboarding(source: Path, destination: Path, stamps):
    footer = (
        f'<footer><p>BIG-IP SDK {stamps["sdk"]}</p>'
        f'<p>BIG-IP report {stamps["report"]}</p><p>Site {stamps["site"]}</p>'
    )
    destinations = ["index.html", *(f"getting-started/{journey}.html" for journey in GUIDES)]
    for relative in destinations:
        root = "./" if relative == "index.html" else "../"
        template = (source / relative).read_text(encoding="utf-8")
        getting_started = (
            '<a href="../" data-carry-language>Getting started</a>'
            if relative != "index.html" else ""
        )
        values = {
            "root": root,
            "header": HEADER.format(root=root, getting_started=getting_started),
            "footer": footer + f'<p><a href="{root}style-guide/">Visual style guide</a></p></footer>',
        }
        for journey in GUIDES:
            values[f"{journey}-tabs"] = language_picker(root, journey, relative == "index.html")
        for key, value in values.items():
            template = template.replace("{{" + key + "}}", value)
        page = destination / relative
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(template, encoding="utf-8")


def return_link(back, languages):
    query = f"?lang={languages[0]}" if len(languages) == 1 else ""
    return f'<a href="{escape(back + query, quote=True)}">BIG-IP getting started</a>'
