import { bundleFiles, makeBundle } from "./bundle.mjs";

const byId = id => document.getElementById(id);
const board = byId("board");
const mode = byId("mode");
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

const modes = {
  ue2: ["For stock firmware. Place the installer and cores in the same folder.", "Installer, cores and apps in one folder"],
  cfw: ["Use this installer only with firmware that accepts the MultiCore .cfw update.", "Installer, cores and apps in one folder"],
  txu: ["For a board already running MultiCore. Apply the host update before starting the selected cores.", "Update in txu/ · cores in cores/ · apps in cores/apps/"],
  cores: ["For a board with a compatible MultiCore host.", "Core files in cores/"],
};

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
    mode.value,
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
  byId("mode-hint").textContent = modes[mode.value][0];
  byId("layout").textContent = modes[mode.value][1];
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
  const matching = currentCores().filter(core =>
    (testCores.checked || core.listed !== "test") &&
    [core.title, core.id, core.maintainer].some(value => value.toLowerCase().includes(query)),
  );
  list.replaceChildren();
  for (const core of matching) {
    const row = element("li");
    const label = element("label");
    const check = element("input");
    check.type = "checkbox";
    check.checked = selected.has(core.id);
    check.addEventListener("change", () => {
      if (check.checked) selected.add(core.id);
      else selected.delete(core.id);
      updateSummary();
    });
    const identity = element("span");
    const listing = core.listed === "test" ? " · test entry" : "";
    identity.append(
      element("strong", core.title),
      element("span", `${core.version} · ${core.state}${listing} · ${size(core.size)} · ${core.maintainer}`, "mc-meta"),
    );
    label.append(check, identity);
    const link = element("a", ".cor");
    link.href = core.url;
    link.setAttribute("aria-label", `Download ${core.title} .cor`);
    row.append(label, link);
    list.append(row);
  }
  byId("core-count").textContent = matching.length
    ? `${matching.length} ${matching.length === 1 ? "core" : "cores"} shown`
    : currentCores().length ? "No cores match these filters." : "The registry has no downloadable cores for this FPGA.";
  list.hidden = matching.length === 0;
}

function renderBoard() {
  const host = catalog.host[board.value];
  byId("registry-index").href = `https://github.com/trx64-mc/registry/releases/download/index/index-${board.value}.json`;
  for (const option of mode.options) option.disabled = option.value !== "cores" && !host;
  if (mode.selectedOptions[0].disabled) mode.value = "cores";
  byId("release").textContent = host ? `Release ${catalog.release}` : "There is no host package for this FPGA.";
  const links = byId("firmware");
  links.replaceChildren();
  if (host) {
    for (const [kind, label] of [["ue2", "First install (.ue2)"], ["cfw", "First install (.cfw)"], ["txu", "Host update (.txu)"], ["INSTALL.md", "Installation guide"]]) {
      const item = element("li");
      const link = element("a", label);
      link.href = host[kind].url;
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
mode.addEventListener("change", updateSummary);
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
  const filename = `trx64-multicore-${board.value}-${mode.value}-${catalog.release}.zip`;
  resetDownload();
  const controls = [board, mode, search, testCores, clear, build, ...list.querySelectorAll("input")];
  for (const control of controls) control.disabled = true;
  try {
    const bytes = await makeBundle(files, fflate.zipSync, (index, total, name) => {
      status.textContent = name ? `Checking file ${index + 1} of ${total} · ${name}` : "Building ZIP…";
    });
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
