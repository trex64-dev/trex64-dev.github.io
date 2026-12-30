"""Write the ROM files of every core in the registry to dist/mc/data/roms.txt, roms.csv and roms.json.

The rows come from the .cor files that prepare-mc-downloads.py fetched: record 6 is the core's description (its section 3 lists the ROM
files, section 14 a ROM chosen out of the folder), record 11 the SHA-1 of known dumps. The layouts are tools/descrec.py's in TRX64U-MultiCore.
For a core whose file lists no ROM, `roms` of the registry's notes/<id>.toml says what it needs: "none" or a sentence of its maintainer. Without it
the core is "not stated"; nothing is guessed.

    python3 tools/build-mc-rom-list.py [NOTES]      NOTES: the folder notes/ of a checkout of the registry (default: registry/notes)
"""

import csv, json, struct, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "dist/mc"
NOTES = ROOT.parents[1] / "registry/notes"
NONE = 0xFFFFFFFF
FOLDER = "MultiCore/cores/%s/roms/"
SETS = 0xFF


def records(data):
    if data[:8] != b"TRXCOR01":
        raise ValueError("not a .cor file")
    at, end, out = 12, 12 + struct.unpack_from("<I", data, 8)[0], {}
    while at < end:
        kind, size = struct.unpack_from("<II", data, at)
        out[kind] = data[at + 8:at + 8 + size]
        at += 8 + size
    return out


def sections(blob):
    """The text reader and the sections of a description, by number."""
    magic, version, header, _, _, text_at, text_size = struct.unpack_from("<IHHIIII", blob, 0)
    if magic != 0x44585254:
        raise ValueError("not a description")

    def text(offset):
        word = blob[text_at + offset:blob.index(b"\0", text_at + offset, text_at + text_size)].decode("utf-8")
        return "".join(c if c.isprintable() else "?" for c in word)

    out = {}
    if version == 6:
        at, size = struct.unpack_from("<II", blob, header - 8)
        end = at + size
        while at < end:
            number, size = struct.unpack_from("<II", blob, at)
            out[number] = blob[at + 8:at + 8 + size]
            at += 8 + size
    return text, out


def sums(blob):
    out = {}
    if blob and blob[:4] == b"TRXS":
        for i in range(struct.unpack_from("<I", blob, 8)[0]):
            digest, rom, label = struct.unpack_from("<20sI24s", blob, 12 + 48 * i)
            out.setdefault(rom, []).append({"sha1": digest.hex(), "label": label.rstrip(b"\0").decode("ascii")})
    return out


def rom_rows(parts):
    text, secs = sections(parts[6])
    known, rows = sums(parts.get(11)), []
    if 3 in secs:
        table = secs[3]
        for i in range(struct.unpack_from("<I", table, 0)[0]):
            w = struct.unpack_from("<16I", table, 4 + 64 * i)
            flags, part_of = w[2], w[2] >> 16
            choice = 0 if part_of else flags >> 8 & SETS
            rows.append({
                "role": text(w[0]), "files": [text(x) for x in w[6:16] if x != NONE], "sizes": [x for x in w[3:6] if x],
                "need": "part" if part_of else "set" if choice else "required" if flags & 1 else "optional",
                "sets": [n + 1 for n in range(8) if choice >> n & 1], "part_of": rows[part_of - 1]["role"] if part_of else None,
                "known_dumps": known.get(i, []),
            })
    if 14 in secs:
        w = struct.unpack_from("<8I", secs[14], 0)
        rows.append({"role": text(w[4]), "files": ["*" + text(w[5])], "sizes": [x for x in w[1:4] if x], "need": "required", "sets": [], "part_of": None,
                     "known_dumps": known.get(255, [])})
    return rows


def statement(folder, core):
    """`roms` of notes/<core>.toml as one line, or None. The text is data of others: a file that cannot be read says nothing."""
    path = folder / f"{core}.toml"
    try:
        word = tomllib.loads(path.read_text(encoding="utf-8")).get("roms") if path.is_file() else None
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        print(f"ROM lists: {path.name} not read: {error}")
        return None
    return "".join(c if c.isprintable() else " " for c in word).strip() or None if isinstance(word, str) else None


def need_text(row):
    if row["need"] == "part":
        return f"optional, a part of: {row['part_of']} (all its parts together replace it)"
    if row["need"] == "set":
        return "needed for set " + " and ".join(map(str, row["sets"]))
    return row["need"]


def main(notes=NOTES):
    if not notes.is_dir():
        print(f"ROM lists: no folder {notes}, a core without ROM rows is \"not stated\"")
    catalog = json.loads((ROOT / "data/catalog.json").read_text())
    entries = {}
    for board in ("t50", "t100"):
        for entry in catalog["boards"][board]:
            entries.setdefault(entry["id"], entry)
    cores = []
    for entry in sorted(entries.values(), key=lambda e: e["id"]):
        try:
            parts = records((ROOT / entry["file"]).read_bytes())
            described, roms = 6 in parts, rom_rows(parts) if 6 in parts else []
        except (ValueError, struct.error, IndexError) as error:      # one odd core file must not stop the site
            print(f"ROM lists: {entry['id']} not read: {error}")
            described, roms = False, []
        said = None if roms else statement(notes, entry["id"])      # the core file comes first
        need = "files" if roms else "none" if said == "none" else "note" if said else "unknown"
        cores.append({"id": entry["id"], "name": entry["title"], "version": entry["version"], "listed": entry["listed"],
                      "folder": FOLDER % entry["id"], "repository": "https://github.com/" + entry["repository"],
                      "described": described, "need": need, "note": said if need == "note" else None, "roms": roms})

    (ROOT / "data/roms.json").write_text(json.dumps({"format": 1, "cores": cores}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    with open(ROOT / "data/roms.csv", "w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["core", "core_name", "core_version", "folder", "rom", "need", "sets", "part_of", "file", "preferred", "sizes", "sha1"])
        for core in cores:
            if not core["roms"]:
                out.writerow([core["id"], core["name"], core["version"], core["folder"], core["note"] or "", core["need"], "", "", "", "", "", ""])
            for row in core["roms"]:
                for i, name in enumerate(row["files"]):
                    out.writerow([core["id"], core["name"], core["version"], core["folder"], row["role"], row["need"], " ".join(map(str, row["sets"])),
                                  row["part_of"] or "", name, "yes" if i == 0 else "no", " ".join(map(str, row["sizes"])),
                                  " ".join(d["sha1"] for d in row["known_dumps"])])

    lines = ["ROM files of the TRX64U MultiCore cores", "", "Made from the core files in the registry. One of the names is enough, the first is the preferred one.",
             "Put the files into the folder of the core on the SD card or USB stick. MultiCore contains no ROM files.",
             "TRX64U copies BASIC, KERNAL and CHAR from the flash of the board at its first start.", ""]
    for core in cores:
        lines += [f"[{core['id']}] {core['name']} {core['version']}" + (" (test entry)" if core["listed"] == "test" else ""), f"  folder: {core['folder']}"]
        if core["need"] == "none":
            lines.append("  Needs no ROM files.")
        elif core["need"] == "note":
            lines.append(f"  ROM files: {core['note']}")
        elif core["need"] == "unknown":
            lines.append(f"  Not stated which ROMs it needs, see {core['repository']}")
        for row in core["roms"]:
            lines += [f"  {row['role']}: {need_text(row)}", "    size: " + " or ".join(map(str, row["sizes"])) + " bytes"]
            lines += ["    " + ("any file " if name.startswith("*") else "") + name for name in row["files"]]
            lines += [f"    sha1: {d['sha1']} {d['label']}".rstrip() for d in row["known_dumps"]]
        if any(row["sets"] for row in core["roms"]):
            lines.append("  One complete set is enough.")
        lines.append("")
    (ROOT / "data/roms.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"ROM lists: {len(cores)} cores, {sum(len(c['roms']) for c in cores)} ROMs")


if __name__ == "__main__":
    main(*[Path(a) for a in sys.argv[1:2]])
