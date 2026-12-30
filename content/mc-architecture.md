# TRX64U MultiCore architecture

One board, many machines: a host with a menu and one core at a time, each a complete FPGA bitstream. This page describes version 0.4.0 (December 2026) after the twelve chapters of arc42. Chapter 7, deployment, is the longest: how the parts are built, how they reach the board, and what happens there.

## 1. Introduction and goals

TRX64U MultiCore is a firmware for the C64 Ultimate and boards with the same mainboard. It turns the board into a machine with a boot menu: pick a core, and the FPGA becomes a VIC-20, an Amiga, a Commodore 128 or another computer or console.

| Goal | What it means for the architecture |
|---|---|
| Many machines on one board | A core is a file on a card or stick. Installing one writes nothing into the start area of the flash. |
| Whole FPGA for every core | Host and core never share the FPGA. A core gets all logic and memory of the chip. |
| Cores by many authors | A core lives in its own repository, with its own version and release. The registry brings it to the board. |
| A way back | The maker's firmware is saved before the first write. It can be started from the menu or written back. |
| One feel | Every core has the same menu, files, settings and web page, from one shared base. |

It is a hobby project without support or warranty. The sources are GPL-3.0-or-later (ADR-0029).

## 2. Constraints

| Constraint | Consequence |
|---|---|
| One FPGA, one configuration flash of 16 MiB (W25Q128) | Host, its application and one scratch copy of a core share the flash. The installer refuses any other chip. |
| FPGA is an XC7A50T or an XC7A100T | Every bitstream exists per type (7.5). |
| The bitstream at address 0 starts at power-on | The host lies there. Without it only a cable helps. |
| ROMs, Kickstart and disk images are not ours | They are never in a core, a package or a release. The user puts them on the medium. |
| Vivado 2024.1, about one long run per bitstream | A bitstream is built once per content and found again by its key (7.1). |

## 3. Context

{{context|Figure 1. The board, its user, the media and the outside sources. The board opens all connections to the internet itself.}}

Inside the scope: the host, the base of the core applications, the installer, F5 Download and the port diagnostics core. Outside: the machines themselves (each core repository), the TRX64 core (project TRX64-Ultimate, delivered here as `trx64u.cor` and `trx64uk.cor`), and the maker's firmware.

## 4. Solution strategy

- **Whole bitstreams only.** From 0.4 there is no partition and no partial core (ADR-0065). The host is one flat bitstream, and so is every core. A change of the host does not force a rebuild of any core.
- **Reconfiguration from the flash.** The application writes a flash address into the FPGA's configuration port and issues IPROG. The FPGA then loads the bitstream at that address (ADR-0058).
- **The same board side everywhere.** Each core contains its own copy of the host's board files: clocks, DDR2, picture, sound, USB, network, processor. It can keep that copy for as long as it likes.
- **One application base plus data.** What differs between cores stands in TOML files and in the library of the core, not in the shared code.
- **Content keys instead of build numbers.** What did not change is not built again.

## 5. Building blocks

{{blocks|Figure 2. Host and core have the same layers. Only the machine and the identity block differ.}}

### 5.1 Host

The host bitstream is `host/build.tcl` with the boot ROM and the identity block `host_menu.v`. It has no machine in it. Its application offers the boot menu (F1), files (F3), download (F5), the menu editor (F7) and the system settings (F8).

### 5.2 Core

A core is `layer2_<id>.v`, instantiated by the core's copy of the host's top file. The port list of `layer2` has 247 ports: the register port of the application, DDR2 clients, DMA, drive windows, the IEC bus, the expansion port, tape, audio input and debug. Lint checks the list. The core delivers its picture and sound; the board side scales, mixes in the menu and drives HDMI and the A/V port (ADR-0059, ADR-0061).

### 5.3 Processor and contract with the FPGA

The application runs on a RISC-V soft processor at 100 MHz. It sees the hardware as register windows:

| Address | Block |
|---|---|
| `0x10060000` | SD card |
| `0x10060200` | Flash |
| `0x10060600` | ICAP, the configuration port |
| `0x10060800` | Ethernet |
| `0x10060900` | Serial line to the ESP32 module (WiFi) |
| `0x10080000` | USB |
| `0x10140000` | Menu overlay |
| `0x101A0000` | Register block of the host or the core. It starts with an ID word, `TRX2` for the host. |

The file `gateware.toml` of a core describes its register block. `tools/rtl_check.py` compares it with the Verilog source, so software and hardware cannot drift apart unnoticed.

### 5.4 Application base and services

| Part | Content |
|---|---|
| `coreapp/src` | Base of every application: menus, file manager, `.cor` reader, settings, ROM search, REST |
| `uicore` | Service between a surface and the functions: screen state out, actions in; access key and PIN; the web page |
| `app/` | Shared modules: software for the 1541, loaders, video modes, file views |
| `.u2a` files | Programs loaded at run time: `registry.u2a` (F5), `netdrives.u2a`, `unzip.u2a` |
| `cores/<id>/app` | What only this core has: TOML files and a library |

### 5.5 Room on the chip

Values after routing, for released versions. The 50T has 32,600 LUT and 75 block RAMs, the 100T has 63,400 and 135.

| Bitstream | LUT, 50T | Block RAM, 50T | LUT, 100T |
|---|---|---|---|
| Host 0.4.0 | 14,883 (46 %) | 28.5 | 14,869 (23 %) |
| VIC-20 0.10.0 | 19,012 (58 %) | 46.5 | 19,035 (30 %) |
| C16, Plus/4 0.6.0 | 19,894 (61 %) | 72.5 | 19,893 (31 %) |
| Amiga 500 0.10.0 | 26,481 (81 %) | 69.5 | 26,531 (42 %) |
| Commodore 128 0.7.0 | 26,914 (83 %) | 73 | 26,728 (42 %) |
| Super Nintendo 0.4.0 | 24,552 (75 %) | 75 | 24,511 (39 %) |
| MSX2 0.3.0 | 27,817 (85 %) | 62.5 | 27,593 (44 %) |

On the 50T block RAM usually runs out before the logic does. The host's part is what every core carries as well, more or less.

## 6. Runtime

Three sequences, read from top to bottom. A solid arrow is a call or a write, a dashed one is an answer or a picture. An arrow back to its own line is work inside that part.

### 6.1 The host starts and runs

{{seq-host|Figure 3. From power on to the main loop of the host.}}

**Power on.** The boot ROM of the host reads the type of the FPGA to find the application. It compares the application with the guard record. The host then decides in this order: a fast start that failed, settings that could not be read, a return from a core, C= held, fire held, boot behaviour `Menu`, the setup pages of a new installation. Only if none applies, it starts the default entry (`Auto`) or the core started last (`Last`).

**Safe start.** There are three:

| Where | How | Effect |
|---|---|---|
| Host | Hold C= or fire of joystick port 1 at power-on | The menu shows, nothing starts by itself |
| Host, for one start | "Boot safe graphics mode" | The core starts once in a safe picture mode |
| Core | Hold RESTORE at the start of the core | The defaults run; the stored settings are not changed |

### 6.2 The host starts a core

{{seq-start|Figure 4. The host hands the FPGA over to a core. After the IPROG nothing of the host runs any more.}}

**Start of a core.** With the default setting, a core's bitstream goes into the scratch copy and its application straight into memory. The host puts the path of the `.cor` into the hand-over page in DDR2 and starts the core without a power cycle. A maker's firmware always takes the second way, because it expects a real power-on.

### 6.3 The core runs: bitstream and application

{{seq-core|Figure 5. Core bitstream and core application: start, running, menu, and the way back to the host.}}

A core is two things that belong together: a whole bitstream (host part and machine) and an application that runs on the processor in it. The machine runs in the FPGA on its own. The application serves it: disk images, tape, cartridges, ROMs. Every surface (menu, browser, REST) ends in the same operation. Settings go into the `.cfg` file of the core, not into the flash.

**When a core hangs,** nothing returns to the host by itself. Switch the power off and on.

## 7. Deployment

### 7.1 How a core gets from a push into F5

{{core-delivery|Figure 6. Steps 1 to 7 run in the core's own repository, 8 to 10 in the registry, 11 to 14 on the board.}}

- **Key first.** The key is taken from the content of the files that the gateware reads. Comments, documentation and the version number are not part of it. If a bitstream with this key exists, no Vivado runs.
- **A missing bitstream** is built by Vivado on the server that the repository names in `trx64.toml`: a runner of its own, a rented server, or the project's own build machine. A push by someone who is not on the list of approvers waits for a click. A pull request never starts Vivado. A result with negative timing slack is not published.
- **Tag.** `v<x.y.z>` makes the full release. Only a full release goes to the registry.
- **Signature.** The maintainer's SSH key signs the registry entry. The index that the board reads is not signed. The board trusts the HTTPS connection to GitHub, and the size and SHA-256 of each file in the index.
- **Visibility.** An entry is `stable`, `test` (shown only with "Show test entries") or `hidden`. The index also names up to eight older versions of a core.

### 7.2 How host and installer are made

{{host-delivery|Figure 7. The package is built once, on integration. Main and the tag take it over.}}

- **Bitstreams** come by key, as for a core. The host has two, one per FPGA. A missing one is built on a rented server or on the project's own build machine, whichever the repository is set to.
- **Promotion.** A push to `main` looks for the green run on `integration` with the same git tree and takes its package. A tag takes the package of the same commit on `main`. Only the version texts change, never a bitstream. If there is no package to take over, the run builds one.
- **`.cfw` and `.ue2`** are the same installer program. The `.cfw` has a short header in front. Both hold the two host bitstreams, the host application and the recovery program.
- **`.txu`** is the update for a board that already has the host. There is one file per FPGA, with bitstream, application and the loadable programs for F5 and network drives.
- **Release.** The pipeline publishes a pre-release in the builds repository. The release itself is assembled from it by script and published by hand. Then a workflow offers the two `.txu` files to the registry, and the download page of the website picks the release up at its next build (at the latest after six hours).

### 7.3 What lies where

{{flash|Figure 8. The flash. The host replaces the maker's bitstream and application. The flash drive and the settings store stay.}}

| Region | XC7A50T | XC7A100T | Written by |
|---|---|---|---|
| Host bitstream | `0x000000` | `0x000000` | installer, `.txu` |
| Recovery program | `0x1E0000` | `0x380000` | installer, host after an update |
| Guard record: length and CRC-32 of the application | `0x21F000` | `0x3BF000` | installer, host after an update |
| Host application | `0x220000` | `0x3C0000` | installer, `.txu`, recovery |
| Flash drive | `0x400000` | `0x580000` | host, cores, maker's firmware |
| Settings store of the maker's firmware | `0xFE8000` | `0xFE8000` | maker's firmware; the host swaps its content |

**What stays of the maker's firmware:** the flash drive with its files and the settings store. Bitstream and application are replaced; they live on in the backup. The host does not use the settings store itself. When you start different maker's firmwares, it saves the store of one and puts the store of the other in place.

**What of a core is in the flash:** only the scratch copy on the flash drive. It holds the core started last. Starting another core overwrites it.

{{folder|Figure 9. One folder on one medium holds everything a user collects. The flash drive holds what the board needs without a card.}}

- The folder of a new installation is `/MultiCore`. The name can be another one. Installations from before that have `/cores` and `/trx` in the root of the medium stay valid.
- The pointer `settings.ptr` finds the medium by its serial number, not by the slot it sits in. The host waits up to 2 seconds for an SD card and 6 seconds for a stick.
- Settings live in the flash (`/Flash/trx`) or in the folder (`MultiCore/trx`), as the pointer says.
- A core started from its `.cor` reads ROMs only from its own folder, `cores/<id>/roms`.
- The programs for F5 and network drives lie in `cores/apps`. Host and cores look there first, then in `/Flash/trx`, where earlier versions put them.

### 7.4 First installation, update, ways back

{{install|Figure 10. The installer runs inside the maker's firmware, the update inside the host.}}

**What can go wrong, and what then:**

| Event | Result |
|---|---|
| Update file damaged or for the other FPGA | Refused before the first erase |
| Power fails while the application is written | The recovery program starts and repairs it from its copy |
| Power fails while the bitstream is written | The FPGA may have nothing to load. The cable is the way back. |
| A write fails while the board is on | The installer keeps the old firmware in memory and can start it from there |
| The maker's updater was run | It replaces the host. Run the installer again. |

The first installation makes a backup. An update started by the host makes none; the old version comes back by installing its `.txu`.

### 7.5 XC7A50T and XC7A100T

{{parts|Figure 11. Bitstreams exist twice, software and data once.}}

- **Chosen by the software:** the installer picks the bitstream, the boot ROM and the host pick the flash addresses, F5 picks the index. Nobody has to know the type. F8 shows it.
- **Checked by the file:** the type number (IDCODE) is inside every bitstream. A `.cor`, `.txu` or `.cfw` for the other type is refused.
- **Built twice:** a core author asks for it with `parts = ["t50","t100"]` in `core.toml`. The two builds have their own keys and timing results. A core without it exists for the 50T only, as `trx64u.cor` does today.
- **Different room:** the 100T has about twice the logic and block RAM. Its bitstreams are larger, so its flash drive is smaller by 1.5 MiB.

### 7.6 SDK and gateware blocks

{{sdk|Figure 12. The SDK version travels through core-example. Blocks are copies that the owner renews.}}

- **SDK.** A core repository holds only `sdk.pin`. The build downloads the package and checks its SHA-256. After an SDK release, core-example gets the new pin by itself. Other repositories take it with a merge from core-example or by their own commit.
- **Blocks.** They are files in the core's repository and may be changed there. `trx64.sources.toml` records where each came from. `trx64mc-cli update` merges a newer version with the owner's changes and stops at a conflict before it writes.
- **core-example** is a working small core to start from, not a dependency. A repository made from it, or with `trx64mc-cli init`, builds without the others.
- **Nothing is pushed into a core.** A new SDK, block or host changes a core only when its owner decides so.

### 7.7 What is reached over the network

{{network|Figure 13. The board serves its page and files in the local network. Downloads go out over HTTPS.}}

| Service | Protection |
|---|---|
| Web page | Asks for a PIN of four digits once per browser. The first visitor chooses it; later it is changed at the board or in F8. The PIN is exchanged for the access key. |
| REST and WebSocket | The access key, as `Authorization: Bearer`, `X-Trx-Token` or `?t=`. After ten different wrong keys the sender waits 30 seconds. |
| Requests from other websites | Refused: the board checks the names in `Host` and `Origin`. |
| FTP | On by default. Without a network password it takes any login. It can be switched off in F8. |
| Files with secrets | Passwords of network drives and TLS sessions are in no listing. The file with the access key can be read over FTP. |
| F5 | HTTPS with certificate check, a fixed list of hosts, and SHA-256 for every file |

The board has no HTTPS server: PIN, key and files cross the local network in clear text. Use it only in a network you trust. While a core runs, its application serves the same page and key, with the operations of that core under `/v1/ops`.

## 8. Cross-cutting concepts

### 8.1 Settings

A core reads three layers: its own `.cfg`, then the settings of the host (read only), then the default of the descriptor. It writes only its `.cfg`. "Save as config" makes a full copy of settings and mounted media in `configs/`. The host keeps its settings in `host.cfg`.

### 8.2 ROMs

ROMs come from the user. The descriptor of a core lists names, sizes and purpose. Every Commodore core also accepts the file names that VICE uses.

### 8.3 One operation for every surface

A function is declared in a table, and board menu, web page and REST call the declared function. In 0.4.0 this is true for the operations of the cores and for most of the host. Some actions of the host's web page (start, default, video, move) still have entries of their own. Closing this gap is planned (Next).

### 8.4 No core-specific code in shared parts (D24)

What belongs to one core goes into its TOML files or its library. `tools/check_d24.py` runs in lint and turns red when a core's file in the shared code grows or a new one appears. The older files that remain are listed in `tools/d24_ledger.txt`. The list may only shrink; exceptions are written down there.

### 8.5 Integrity

Every part of a `.cor` and a `.txu` has a SHA-256. These sums find damage. They do not prove who made a file. Only registry entries carry a signature.

### 8.6 Picture and sound

Every application chooses its video mode, and the screen decides which modes are offered (ADR-0057, ADR-0062). The picture path from the scaler to HDMI and the A/V port is the host's, in every core.

## 9. Decisions

| ADR | Decision |
|---|---|
| 0065 | From 0.4 every core is a whole bitstream; no partition in the host |
| 0058 | Cores start by IPROG from a file in the flash |
| 0064 | Open source, non-commercial, public |
| 0029 | Licence GPL-3.0-or-later |
| 0059 | The picture path belongs to the host's files, for every core |
| 0061 | One video output for host and cores |
| 0057, 0062 | The application chooses the mode; the screen decides what is offered |
| 0022 | An own, small DDR2 controller |
| 0032 | SID sound is reDIP-SID, no engine of our own |

Some decisions that shape 0.4 have no ADR and stand in specs: the XC7A100T (T53), own repositories for cores (T329, T336), the registry (T239.4), the foundation (T334), no core-specific code (T192, D24).

## 10. Quality

| Aim | How it is checked |
|---|---|
| A build is repeatable | Images, actions, SDK and imported cores are pinned by digest or SHA-256 |
| Nothing is built or tested twice | Content keys for bitstreams; a git tree that was green once is taken over by `main` and the tag |
| A bitstream meets its timing | No publication with negative slack |
| The software fits the gateware | Lint compares register description and Verilog, and the port list |
| The menus work | The real application runs in an emulator with each package |
| No ROMs or private files get out | A check of tree, commits and package before each publication |
| The installer writes what the update holds | The pre-release compares both |

`main` and tags run no tests of their own: they carry the package that `integration` has tested. Long simulations run on release branches and on demand.

## 11. Risks and limits

| Risk | What reduces it |
|---|---|
| The bitstream at address 0 has no second copy | Read-back after writing; backup; cable |
| A started firmware can write the whole flash | "Protect Flash from updates" in F8 locks the first 4 MiB until power-off. It is off by default. On the 50T this covers bitstream and application. On the 100T it ends at `0x400000`, so most of the application (from `0x3C0000`) is outside. |
| Local network without encryption | PIN and key; a network you trust |
| Block RAM of the 50T is full in some cores | New functions there need room first, or the 100T |
| Cores of different age | Each has its own copy of host files and SDK. A fix reaches a core only with its next build. |
| The registry and all downloads depend on GitHub | Cores work without a network once installed; the download page makes a ZIP |

## 12. Glossary

| Term | Meaning |
|---|---|
| Access key | Text `trx_…` that opens the REST interface of the board; one for host and cores |
| `.cfw`, `.ue2` | Update files of the maker's firmware format. Our installer has both forms. |
| `.cor` | A core as a file: manifest, application, icon, bitstream, menu description |
| Guard record | Length and CRC of the host application; the boot ROM checks it at power-on |
| Hand-over page | A page in DDR2 that host and core use to pass a request across an IPROG |
| Host | The bitstream and application that show the boot menu |
| ICAP, IPROG | The FPGA's inner configuration port, and its command to load a new bitstream |
| IDCODE | Type number of an FPGA; it is inside every bitstream |
| Key (content key) | Short SHA-256 of all inputs of a bitstream |
| Kit | Release of the gateware blocks |
| `layer2` | The machine part of a core |
| Maker's firmware | The firmware the board was sold with, or a later one from the maker |
| Registry | The list of cores that F5 reads |
| `.txu` | Update of the host, one file per FPGA type |
| `.u2a` | Program that an application loads at run time |

## Next

Planned for 0.4.1. None of this is in 0.4.0.

- **T389, one interface:** every function of host and core becomes one declared operation. Board menu, web page and terminal call the same one.
- **T386, terminal:** the same functions as commands, in a terminal on the computer and on the board.
- **T324, applications in the host:** the host finds and starts `.u2a` applications, as a core's menu does today.
- **T385, LEDs and S/PDIF:** a function for each of the three case lights, and sound on the optical output in every core.
