/* Run with: node --test scripts/test-roman-a11y.js */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const patch = fs.readFileSync(path.join(__dirname, "../_static/roman-a11y.js"), "utf8");

function element(textContent = "", attributes = {}) {
  return {
    textContent, attributes: {...attributes},
    nodeType: 1,
    hasAttribute(name) { return name in this.attributes; },
    setAttribute(name, value) { this.attributes[name] = value; },
  };
}

test("repairs shared theme labels and recognized notebook outputs only", () => {
  const landmark = element();
  const home = {parentElement: landmark, closest: () => null};
  const summary = element();
  summary.parentElement = {parentElement: {querySelector: () => element("CRDS Reference Files")}};
  const authored = element("", {"aria-label": "Existing label"});
  authored.parentElement = summary.parentElement;
  const logo = element();
  const missingUnit = element();
  const namedUnit = element("deg");
  const index = element("objid");
  const col = element("ramean");
  const rows = [
    {cells: [index, col]}, {cells: [missingUnit, namedUnit]},
    {cells: [element("int64"), element("float64")]},
  ];
  const table = {previousElementSibling: {matches: () => true, textContent: "Table length=1"},
                 querySelectorAll: () => rows};
  const unrelated = {previousElementSibling: null, querySelectorAll: () => { throw Error("Not an Astropy table"); }};
  const bokeh = {...element(), target: "_blank"};
  const lateLink = {...element(), target: "", matches: () => true};
  let callback;
  const document = {
    readyState: "complete", querySelector: () => home,
    querySelectorAll(selector) {
      if (selector.includes("summary")) return [summary, authored];
      if (selector.includes("img[")) return [logo];
      if (selector.includes("table-condensed")) return [table, unrelated];
      if (selector.includes("bk-notebook-logo")) return [bokeh];
      if (selector === ".output.text_html") return [{}];
      throw Error("Unexpected selector " + selector);
    },
  };
  class MutationObserver {
    constructor(fn) { callback = fn; }
    observe() {}
  }
  vm.runInNewContext(patch, {document, MutationObserver, Node: {ELEMENT_NODE: 1}});
  assert.deepEqual(landmark.attributes, {"role": "navigation", "aria-label": "Site home"});
  assert.equal(summary.attributes["aria-label"], "Subsections for CRDS Reference Files");
  assert.equal(authored.attributes["aria-label"], "Existing label");
  assert.equal(logo.alt, "Space Telescope Science Institute");
  assert.equal(missingUnit.attributes["aria-label"], "No unit");
  assert.deepEqual(namedUnit.attributes, {});
  assert.equal(bokeh.attributes["aria-label"], "Bokeh project website (opens in a new tab)");
  callback([{addedNodes: [lateLink]}]);
  assert.equal(lateLink.attributes["aria-label"], "Bokeh project website");
});

test("light and dark table-reference colors pass WCAG AA against striped rows", () => {
  const css = fs.readFileSync(path.join(__dirname, "../_static/roman-a11y.css"), "utf8");
  const luminance = color => color.match(/[0-9a-f]{2}/gi).map(x => parseInt(x, 16) / 255)
    .map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4)
    .reduce((a, x, i) => a + x * [.2126, .7152, .0722][i], 0);
  for (const [theme, background] of [["light", "#f3f4f5"], ["dark", "#252a31"]]) {
    const foreground = css.match(new RegExp(`data-theme="${theme}"[^}]+color: (#[0-9a-f]{6})`, "i"))[1];
    const [dark, light] = [foreground, background].map(luminance).sort((a, b) => a - b);
    assert.ok((light + .05) / (dark + .05) >= 4.5, `insufficient ${theme} contrast`);
  }
});
