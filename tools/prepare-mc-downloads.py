#!/usr/bin/env python3
"""Prepare the same-origin download assets for the MultiCore bundle builder."""

import base64
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


REGISTRY = "https://github.com/trx64-mc/registry"
LATEST = "https://api.github.com/repos/Jondalar/TRX64U-MultiCore/releases/latest"
FFLATE_URL = "https://registry.npmjs.org/fflate/-/fflate-0.8.4.tgz"
FFLATE_SHA512 = "31zLjOeUJqsPvFbeH42HtJbWsD1yuoqmx8qkBr34rC7FbWbN8R8wdFydoXLcT2zM+LjOdXZxUQ6e7lcub5vuoQ=="
RELEASE_URL = re.compile(
    r"https://github\.com/[\w.-]+/[\w.-]+/releases/download/[\w.+%-]+/([\w.+-]+)",
    re.ASCII,
)
HASH = re.compile(r"[0-9a-f]{64}")
PARTS = {"t50": "0362c093", "t100": "03631093"}
FPGAS = {"t50": "50T", "t100": "100T"}


def fetch(url):
    # The GitHub API refuses requests without a login after a few per hour and address (403), and the build machines share their addresses: the workflow's
    # token is sent, to the API only and over stdin, so that it stands in no command line and in no error message.
    token = os.environ.get("GITHUB_TOKEN", "")
    header = f"Authorization: Bearer {token}\n" if token and url.startswith("https://api.github.com/") else ""
    return subprocess.run([
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--proto-redir", "=https",
        "--retry", "4", "--retry-delay", "15", "--retry-all-errors", "--max-time", "45", "--user-agent", "TRX64-website",
        *(["--header", "@-"] if header else []), url,
    ], input=header.encode(), stdout=subprocess.PIPE, check=True).stdout


def asset(url, size, sha256):
    match = RELEASE_URL.fullmatch(url)
    if not match or not HASH.fullmatch(sha256) or type(size) is not int or size <= 0:
        raise ValueError(f"Invalid asset metadata: {url}")
    name = match[1]
    return {
        "name": name, "url": url, "size": size, "sha256": sha256,
        "file": f"data/files/{sha256}/{name}",
    }


def release_asset(item):
    return asset(item["browser_download_url"], item["size"], item["digest"].removeprefix("sha256:"))


def host_files(release):
    version = release["tag_name"].removeprefix("v")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError(f"Unexpected host release version: {version}")
    assets = {item["name"]: item for item in release["assets"]}
    # From 0.4.0 the installer has a name of its own; the .txu keep theirs.
    names = {ext: next(name for name in (f"TRX64-MC-Install-{version}.{ext}", f"trx64host_update_{version}.{ext}") if name in assets) for ext in ("ue2", "cfw")}
    names.update({name: name for name in (
        "INSTALL.md", "ROMS.txt", "hostrecovery.bin", "trex_crt.u2a", "unzip.u2a", "registry.u2a",
    )})
    if "netdrives.u2a" in assets:
        names["netdrives.u2a"] = "netdrives.u2a"
    common = {key: release_asset(assets[name]) for key, name in names.items()}
    # From 0.4.0 the installers hold the host for both FPGAs, and each FPGA has a .txu of its own. An older release is for the XC7A50T only.
    updates = {part: f"trx64host_update_{version}_{fpga}.txu" for part, fpga in FPGAS.items()}
    if not any(name in assets for name in updates.values()):
        updates = {"t50": f"trx64host_update_{version}.txu"}
    return {part: {**common, "txu": release_asset(assets[name])} for part, name in updates.items()}


def read_index(part, release):
    url = f"{REGISTRY}/releases/download/index/index-{part}.json"
    index = json.loads(fetch(url))
    if index["format"] != 1 or index["part"] != part:
        raise ValueError(f"Invalid registry index: {url}")
    cores = []
    release_assets = {item["name"]: item for item in release["assets"]}
    for entry in index["entries"]:
        if entry["kind"] != "core" or entry.get("listed") == "hidden":
            continue
        item = asset(entry["url"], entry["size"], entry["sha256"])
        if entry["idcode"] != PARTS[part] or not item["name"].endswith(".cor"):
            raise ValueError(f"Invalid core for {part}: {entry['id']}")
        core = {**entry, **item, "title": entry["name"]}
        original = release_assets.get(item["name"])
        notice = release_assets.get(f"NOTICE-{entry['id']}")
        if original and original["browser_download_url"] == item["url"] and notice:
            core["notice"] = release_asset(notice)
        cores.append(core)
    return cores


def prepare_zip_library(output):
    data = fetch(FFLATE_URL)
    if hashlib.sha512(data).digest() != base64.b64decode(FFLATE_SHA512):
        raise ValueError("fflate package checksum mismatch")
    directory = output / "data"
    directory.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as package:
        for source, target in (("umd/index.js", "fflate.js"), ("LICENSE", "fflate.LICENSE")):
            with package.extractfile(f"package/{source}") as handle:
                (directory / target).write_bytes(handle.read())


def save_asset(output, entry):
    path = output / entry["file"]
    if path.exists():
        existing = path.read_bytes()
        if len(existing) == entry["size"] and hashlib.sha256(existing).hexdigest() == entry["sha256"]:
            return
    data = fetch(entry["url"])
    if len(data) != entry["size"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"Size or SHA-256 mismatch: {entry['url']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(data)
    Path(handle.name).replace(path)


def main(output):
    release = json.loads(fetch(LATEST))
    hosts = host_files(release)
    (output / "data").mkdir(parents=True, exist_ok=True)
    (output / "data/release.md").write_text(release.get("body") or "", encoding="utf-8")
    boards = {part: read_index(part, release) for part in PARTS}
    manifest = {
        "release": release["tag_name"],
        "boards": boards,
        "host": hosts,
    }
    cores = [*boards["t50"], *boards["t100"]]
    notices = [core["notice"] for core in cores if "notice" in core]
    files = {item["file"]: item for item in [*(item for host in hosts.values() for item in host.values()), *cores, *notices]}
    with ThreadPoolExecutor(max_workers=6) as pool:
        library = pool.submit(prepare_zip_library, output)
        list(pool.map(lambda item: save_asset(output, item), files.values()))
        library.result()
    manifest_path = output / "data" / "catalog.json"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=manifest_path.parent, delete=False) as handle:
        json.dump(manifest, handle, ensure_ascii=False)
    Path(handle.name).replace(manifest_path)
    print(f"{release['tag_name']}: {len(files)} verified release assets")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "dist/mc")
