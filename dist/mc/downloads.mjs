import { bundleFiles, makeBundle, sourceRecords } from "./bundle.mjs?v=5";

const byId = id => document.getElementById(id);
const board = byId("board");
const firmware = [...document.querySelectorAll('input[name="host"]')];
const formats = () => firmware.filter(box => box.checked).map(box => box.value);
const all = byId("all");
let matching = [];
const search = byId("search");
const testCores = byId("test-cores");
const clear = byId("clear");
const list = byId("cores");
const build = byId("build");
const status = byId("build-status");
const save = byId("save");
const selected = new Set();
let catalog;
let downloadUrl;

function maintainer(core) {
  return core.maintainer === "Jondalar" ? "dkl/trx" : core.maintainer;
}

function syncAll() {
  const count = matching.filter(core => selected.has(core.id)).length;
  all.disabled = matching.length === 0;
  all.checked = count > 0 && count === matching.length;
  all.indeterminate = count > 0 && count < matching.length;
}

function size(bytes) {
  return `${(bytes / 1e6).toFixed(1)} MB`;
}

function element(tag, value, className) {
  const node = document.createElement(tag);
  if (value) node.textContent = value;
  if (className) node.className = className;
  return node;
}

function currentCores() {
  return catalog.boards[board.value];
}

function currentFiles() {
  return bundleFiles(
    currentCores().filter(core => selected.has(core.id)),
    catalog.host[board.value],
    formats(),
  );
}

function resetDownload() {
  if (downloadUrl) URL.revokeObjectURL(downloadUrl);
  downloadUrl = undefined;
  save.hidden = true;
  save.removeAttribute("href");
  status.textContent = "";
}

function updateSummary() {
  resetDownload();
  syncAll();
  const types = formats();
  const install = types.includes("ue2") || types.includes("cfw");
  byId("layout").textContent = [
    install ? "Installers and cores at ZIP root" : "Cores in cores/",
    types.includes("txu") ? "Update in txu/" : "",
  ].filter(Boolean).join(" · ");
  clear.disabled = selected.size === 0;
  try {
    const files = currentFiles();
    const total = files.reduce((bytes, item) => bytes + item.size, 0);
    byId("total").textContent = `${selected.size} ${selected.size === 1 ? "core" : "cores"} · ${size(total)}`;
    build.disabled = files.length === 0;
  } catch (error) {
    byId("total").textContent = `${selected.size} cores`;
    status.textContent = error.message;
    build.disabled = true;
  }
}

function renderCores() {
  const query = search.value.trim().toLowerCase();
  matching = currentCores().filter(core =>
    (testCores.checked || core.listed !== "test") &&
    [core.title, core.id, core.maintainer, maintainer(core)].some(value => value.toLowerCase().includes(query)),
  );
  syncAll();
  list.replaceChildren();
  for (const core of matching) {
    const row = element("tr");
    const label = element("label");
    const check = element("input");
    check.type = "checkbox";
    check.checked = selected.has(core.id);
    check.addEventListener("change", () => {
      if (check.checked) selected.add(core.id);
      else selected.delete(core.id);
      updateSummary();
    });
    const name = element("th");
    name.scope = "row";
    label.append(check, element("strong", core.title));
    name.append(label);
    row.append(name);
    const state = core.listed === "test" ? core.state + " (test)" : core.state;
    for (const value of [core.version, state, size(core.size), maintainer(core)]) {
      row.append(element("td", value));
    }
    const file = element("td");
    const link = element("a", ".cor");
    link.href = core.file;
    link.download = core.name;
    link.setAttribute("aria-label", `Download ${core.title} .cor`);
    file.append(link);
    row.append(file);
    list.append(row);
  }
  byId("core-count").textContent = matching.length
    ? `${matching.length} ${matching.length === 1 ? "core" : "cores"} shown`
    : currentCores().length ? "No cores match these filters." : "The registry has no downloadable cores for this FPGA.";
  byId("core-table").hidden = matching.length === 0;
}

function renderBoard() {
  const host = catalog.host[board.value];
  for (const box of firmware) {
    box.disabled = !host?.[box.value];
    if (box.disabled) box.checked = false;
  }
  byId("release").textContent = host ? `Release ${catalog.release}` : "There is no host package for this FPGA.";
  const links = byId("firmware");
  links.replaceChildren();
  if (host) {
    for (const [kind, label] of [["ue2", "First install (.ue2)"], ["cfw", "First install (.cfw)"], ["txu", "Host update (.txu)"], ["INSTALL.md", "Installation guide"]]) {
      const item = element("li");
      const link = element("a", label);
      link.href = kind === "INSTALL.md" ? "manual/02-installation.html" : host[kind].file;
      if (kind !== "INSTALL.md") link.download = host[kind].name;
      item.append(link);
      links.append(item);
    }
  }
  renderCores();
  updateSummary();
}

board.addEventListener("change", () => {
  selected.clear();
  renderBoard();
});
for (const box of firmware) box.addEventListener("change", updateSummary);
all.addEventListener("change", () => {
  for (const core of matching) {
    if (all.checked) selected.add(core.id);
    else selected.delete(core.id);
  }
  renderCores();
  updateSummary();
});
search.addEventListener("input", renderCores);
testCores.addEventListener("change", () => {
  if (!testCores.checked) {
    for (const core of currentCores()) {
      if (core.listed === "test") selected.delete(core.id);
    }
  }
  renderCores();
  updateSummary();
});
clear.addEventListener("click", () => {
  selected.clear();
  renderCores();
  updateSummary();
  search.focus();
});

build.addEventListener("click", async () => {
  const files = currentFiles();
  const filename = `trx64-multicore-${board.value}-${formats().join("-") || "cores"}-${catalog.release}.zip`;
  resetDownload();
  const controls = [board, ...firmware, all, search, testCores, clear, build, ...list.querySelectorAll("input")].filter(control => !control.disabled);
  for (const control of controls) control.disabled = true;
  try {
    const bytes = await makeBundle(files, fflate.zipSync, (index, total, name) => {
      status.textContent = name ? `Checking file ${index + 1} of ${total} · ${name}` : "Building ZIP…";
    }, undefined, sourceRecords(currentCores().filter(core => selected.has(core.id)), formats().some(type => type === "ue2" || type === "cfw")));
    downloadUrl = URL.createObjectURL(new Blob([bytes], { type: "application/zip" }));
    save.href = downloadUrl;
    save.download = filename;
    save.hidden = false;
    status.textContent = `${files.length} files verified against SHA-256.`;
    save.focus();
  } catch (error) {
    status.textContent = `Bundle failed. ${error.message}`;
  } finally {
    for (const control of controls) control.disabled = false;
    clear.disabled = selected.size === 0;
  }
});

try {
  const response = await fetch("data/catalog.json", { cache: "no-cache" });
  if (!response.ok || !globalThis.fflate || !globalThis.crypto?.subtle) throw new Error();
  catalog = await response.json();
  renderBoard();
  byId("builder").hidden = false;
  byId("catalog-status").hidden = true;
} catch {
  byId("catalog-status").textContent = "The bundle builder is unavailable. Use the latest release or the registry for individual downloads.";
}
