"use strict";

const pickers = [...document.querySelectorAll(".language-picker")].map((picker) => ({
  list: picker.querySelector(".language-tabs"),
  tabs: [...picker.querySelectorAll("[data-language]")],
  panels: [...picker.querySelectorAll(".language-panel")],
}));
const languages = new Set(pickers.flatMap(({ tabs }) => tabs.map((tab) => tab.dataset.language)));
const preferenceKey = "bigip-doc-language";
const journeyLinks = [...document.querySelectorAll("a[data-carry-language]")];
const nativeLink = document.querySelector("[data-current-manual]");

function savedLanguage() {
  try {
    return localStorage.getItem(preferenceKey);
  } catch {
    return null;
  }
}

function languageFromLocation() {
  const language = new URL(location.href).searchParams.get("lang");
  return [language, savedLanguage(), "rust"].find((value) => languages.has(value));
}

function showLanguage(language, { writeURL = false, focus = null } = {}) {
  for (const { tabs, panels } of pickers) {
    for (const tab of tabs) {
      const current = tab.dataset.language === language;
      tab.setAttribute("aria-selected", String(current));
      tab.tabIndex = current ? 0 : -1;
    }
    for (const panel of panels) {
      panel.hidden = panel.dataset.panelLanguage !== language;
    }
  }

  for (const link of journeyLinks) {
    const url = new URL(link.href);
    url.searchParams.set("lang", language);
    link.href = url.href;
  }
  if (nativeLink) {
    const reference = pickers[0].panels
      .find((panel) => panel.dataset.panelLanguage === language)
      .querySelector("[data-native-reference]");
    nativeLink.href = reference.href;
    nativeLink.textContent = reference.textContent;
  }

  try {
    localStorage.setItem(preferenceKey, language);
  } catch {
    // The URL still carries the preference when storage is disabled.
  }
  if (writeURL) {
    const url = new URL(location.href);
    url.searchParams.set("lang", language);
    if (url.href !== location.href) history.pushState(history.state, "", url);
  } else if (focus === null && !new URL(location.href).searchParams.has("lang")) {
    // Give the initial page its own state so Back restores its original tab.
    const url = new URL(location.href);
    url.searchParams.set("lang", language);
    history.replaceState(history.state, "", url);
  }
  focus?.focus();
}

for (const { list, tabs, panels } of pickers) {
  list.setAttribute("role", "tablist");
  for (const panel of panels) {
    panel.setAttribute("role", "tabpanel");
  }
  for (const tab of tabs) {
    tab.setAttribute("role", "tab");
    tab.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      showLanguage(tab.dataset.language, { writeURL: true, focus: tab });
    });
  }
  list.addEventListener("keydown", (event) => {
    const index = tabs.indexOf(event.target);
    if (index < 0) return;
    let next;
    switch (event.key) {
      case "ArrowLeft": next = (index + tabs.length - 1) % tabs.length; break;
      case "ArrowRight": next = (index + 1) % tabs.length; break;
      case "Home": next = 0; break;
      case "End": next = tabs.length - 1; break;
      case " ":
      case "Enter": next = index; break;
      default: return;
    }
    event.preventDefault();
    showLanguage(tabs[next].dataset.language, { writeURL: true, focus: tabs[next] });
  });
}

if (pickers.length) {
  showLanguage(languageFromLocation());
  window.addEventListener("popstate", () => showLanguage(languageFromLocation()));
  window.addEventListener("pageshow", () => showLanguage(languageFromLocation()));
}
