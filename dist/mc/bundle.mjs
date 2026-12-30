// The record F5 Download of the board writes beside a core it installed (MultiCore: <medium>/cores/<id>/<id>.source). With it the board knows the core
// from the registry and offers its updates. The registry is the one this catalog is made from.
// First install: the record lies beside the .cor, and the installer takes both into the MultiCore folder. A folder cores/ in the root of the ZIP would keep
// the installation in the root of the medium.
const REGISTRY = "trx64-mc/registry";
export function sourceRecords(cores, firstInstall) {
  return cores.map(core => ({
    path: firstInstall ? `${core.id}.source` : `cores/${core.id}/${core.id}.source`,
    text: `url=https://github.com/${REGISTRY}\nname=${REGISTRY}\n`,
  }));
}

// On the board a core has the name <id>.cor for either FPGA; only the release files tell them apart.
const boardName = name => name.replace(/_(50|100)T\.cor$/, ".cor");

export function bundleFiles(cores, host, formats) {
  const firstInstall = formats.includes("ue2") || formats.includes("cfw");
  const files = cores.map(core => ({ ...core, path: firstInstall ? boardName(core.name) : `cores/${boardName(core.name)}` }));
  for (const { notice, repository } of cores) {
    if (notice) files.push({ ...notice, repository, path: `notices/${notice.name}` });
  }
  for (const format of formats) {
    const installer = host[format];
    files.push({ ...installer, path: format === "txu" ? `txu/${installer.name}` : installer.name });
  }
  if (formats.length) {
    for (const name of ["INSTALL.md", "ROMS.txt", "hostrecovery.bin"]) {
      files.push({ ...host[name], path: name });
    }
    for (const name of ["trex_crt.u2a", "unzip.u2a"]) {
      files.push({ ...host[name], path: firstInstall ? name : `cores/apps/${name}` });
    }
    if (firstInstall && host["netdrives.u2a"]) files.push({ ...host["netdrives.u2a"], path: "netdrives.u2a" });
    if (firstInstall) files.push({ ...host["registry.u2a"], path: "registry.u2a" });
  }
  if (new Set(files.map(item => item.path.toLowerCase())).size !== files.length) {
    throw new Error("Two selected cores use the same filename. Choose one of them.");
  }
  return files;
}

export async function makeBundle(files, zip, progress, load = fetch, records = []) {
  const contents = Object.create(null);
  const sources = [];
  for (const [index, item] of files.entries()) {
    progress(index, files.length, item.name);
    const response = await load(item.file);
    if (!response.ok) throw new Error(`Could not download ${item.name} (HTTP ${response.status}).`);
    const bytes = new Uint8Array(await response.arrayBuffer());
    const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
    const hex = Array.from(digest, byte => byte.toString(16).padStart(2, "0")).join("");
    if (bytes.length !== item.size || hex !== item.sha256) {
      throw new Error(`Verification failed for ${item.name}.`);
    }
    contents[item.path] = bytes;
    sources.push({
      file: item.path,
      size: item.size,
      sha256: item.sha256,
      url: item.url,
      ...(item.repository && { repository: `https://github.com/${item.repository}` }),
      ...(item.version && { version: item.version }),
    });
  }
  for (const record of records) contents[record.path] = new TextEncoder().encode(record.text);
  contents["BUNDLE-SOURCES.json"] = new TextEncoder().encode(JSON.stringify(sources, null, 2) + "\n");
  progress(files.length, files.length);
  return zip(contents, { level: 0 });
}
