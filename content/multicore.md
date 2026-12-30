# Before you install

MultiCore lets you choose which machine to run when you switch on your C64 Ultimate. You install the host once. The machines, called **cores**, live on your USB stick or SD card.

## Check your board

Version **0.4.0** runs on both FPGAs of these boards:

| FPGA | Board |
|---|---|
| **XC7A50T** | C64 Ultimate, Ultimate 64 Elite II |
| **XC7A100T** | C64C Ultimate with this chip, beige and Starlight |

**Not sure which one you have?** Choose the XC7A50T. A wrong choice does no harm: the installer holds the host for both FPGAs, picks the right one and skips cores for the other. It tells you when it leaves cores out. Get the right ones with [F5](06-download.md) afterwards. Once MultiCore runs, **F8** shows your FPGA.

MultiCore was tested successfully in the team on the C64C Ultimate in beige and Starlight with the XC7A100T. More cores for it follow.

## Get ready

- A USB stick or SD card formatted as FAT32 or exFAT, with room for a backup.
- A screen connected by HDMI.
- A copy of any files or settings you want to keep.

> **WARNING** Installation changes the board’s flash memory and may affect your warranty. A power cut during the write can leave the board unable to start.

[Install for the first time](02-installation.md) or [update an existing installation](09-update-restore-package.md).

# Install MultiCore

Already see the MultiCore boot menu? Use the [update instructions](09-update-restore-package.md).

The installer backs up your original firmware and settings to your USB stick or SD card. Your original firmware stays the default, so your C64 Ultimate starts as usual, unless you choose the boot menu.

## Prepare your USB stick or SD card

1. Open [Download](../download.html) and choose your FPGA. Choose **.ue2** for stock Commodore firmware. Use **.cfw** only if your current firmware accepts that installer.
2. Select **TRX64U** for a first test on an XC7A50T. It runs the C64 using the ROMs on your board.
3. Choose **Build ZIP**, then **Download ZIP**.
4. Extract the ZIP to your stick or card. Keep the installer, cores and applications together in one folder.
5. Keep the update file of your current firmware on the same drive. You need it only if writing the flash fails.

## Run the installer

> **WARNING** Keep the board powered and the storage connected until the installer finishes.

Insert the stick or card and open your current firmware’s file browser. Select the installer and choose **Run Update**. Then answer its questions. Cursor keys select, **RETURN** continues, **F1** goes back.

### Where to install?

![Installer page with the drives to choose from](img/installer-medium.png)

*Every drive with enough room is listed. With one drive, the page is skipped.*

### Which folder?

![Installer page with the folder to choose](img/installer-folder.png)

*Cores, ROMs, saves, settings and patches go into one folder. MultiCore is the suggestion.*

### What starts at power-on?

![Installer page with the power-on choice](img/installer-power.png)

*Hold C= at power-on for the boot menu whenever you keep your old firmware as the default.*

### Move or copy the cores?

The installer finds the cores beside it. On the same drive it moves them into the folder, which takes seconds. On another drive it copies and compares them.

### Ready to install

![Summary page of the installer](img/installer-ready.png)

*Cancel is selected. Press cursor right for Install, then RETURN.*

Nothing is written before this point.

## Check the result

![Last page of the installer](img/installer-done.png)

*The board restarts by itself.*

**Installed** — Continue with [First start](03-first-start.md). If the board stays dark, switch it off, wait a few seconds and switch it on again.

**Flash NOT complete** — Keep the power on. Select **Start it now**, then run the original update file of your firmware. See [Troubleshooting](15-troubleshooting.md).

Keep a private copy of the `TRXBK` files from the cores folder. They contain your board’s settings.

# Start your first core

If you kept your original firmware as the default, hold **C=** while you switch on the board to open MultiCore. Release it when the menu appears.

![Boot menu with the available machines](img/boot-current.png)

*The highlighted row is the machine you’re about to start.*

## Finish setup

Use **UP** and **DOWN** to choose an option and **RETURN** to continue. You can reopen the wizard later under **F8** → **Setup**.

## Try the C64

1. Press **F1** and select **TRX64U**.
2. Press **RETURN**. Wait for the C64 screen.
3. To switch machines, open the core menu and choose **F8** → **System** → **Return to host menu**.

On the C64 keyboard, press **SHIFT** + **F7** for **F8**.

**No return option?** Switch off, then hold **C=** as you switch back on.

**Empty list?** Press **F5** to [install a core online](06-download.md) or **F3** to [add a file from your drive](05-file-browser.md).

# Boot menu · F1

Press **F1** to see your machines. Select one with **UP** or **DOWN** and press **RETURN** to start.

![Boot menu with VIC-20 selected](img/boot-current.png)

*The outline shows your selection. The auto badge marks the power-on default.*

The menu holds up to **256 entries**. Press **+** or **−** to move one page. Hold **SHIFT** with either key to jump four pages.

## Choose a different setup

A **C** beside a machine means it has saved configurations. Press **RIGHT** to see them.

![Saved configurations for the VIC-20](img/host-config-overlay.png)

*Choose No config to ignore the default for this session.*

Press **RETURN** to start with the highlighted configuration. Press **A** to make it the default.

## If a core won’t start

Read the line below the list, or press **SHIFT** + **R** to check every core that is not ready. For **missing**, reconnect the drive. For **changed**, press **R** to check the file. For **damaged**, [download a fresh copy](06-download.md).

[Change the default machine](07-edit-menu.md) or [show the menu every time](08-settings.md).

# Browse files · F3

Press **F3** and select your USB stick, SD card or [network drive](16-network-services.md). Press **RETURN** to open it. **LEFT** takes you back one folder.

![File Browser showing mounted drives](img/host-browser-media.png)

*Choose the drive on the left. Stop scrolling to see file details on the right.*

## Find your cores

New installations keep them in `/MultiCore/cores`. Older ones use `/cores`. MultiCore finds both, including on SD cards with several partitions. Keep using the folder that already contains your cores, or [move everything into one folder](08-settings.md#keep-everything-in-one-folder).

## Add a machine

1. Open the `cores` folder and select a `.cor` file.
2. Press **A** to add it to the menu.
3. Press **F1** to find it there.

To try a core just once, press **S** instead of **A**.

## Manage files

| Key | Action |
|---|---|
| **C** | Copy the file to another folder |
| **M** | Move the file |
| **Z** | Open a ZIP archive |
| **DEL** twice | Delete a file or empty folder |

> **CAUTION** To remove only a menu entry, use [Edit menu](07-edit-menu.md). Deleting a file here removes it from the drive.

# Download cores · F5

Connect the board to your network. Insert an SD card or USB stick, then press **F5**.

![Download list with the host at the top](img/host-download-list.png)

*The first row updates MultiCore itself. Choose a row below it to install a machine.*

## Install or update one core

1. Press **R** to refresh the list.
2. Choose a core and press **RETURN**. Follow the prompts.
3. Press **F1** and select the new entry.

Press **D** if you only want the file. You can [add it to the menu later](05-file-browser.md).

## A copied core shows “no source”

Press **R** in **F5 Download**. MultiCore recognises matching registry versions even if you copied the core by hand, by FTP or from a ZIP.

If **no source** remains, back up any custom build before pressing **I**. This replaces the core with the registry version and keeps your settings and saves.

## Get the original firmware or a patch

The list also offers the current firmware of Commodore and Gideon, downloaded from their makers, and patches for them such as PRKL. Install the firmware first.

To start with a patch, select the firmware in the [boot menu](04-boot-menu.md), press **RIGHT** and choose the patch.

## Remove a core

Select the installed core and press **DEL**. Confirm with **RETURN**. This removes its menu entries and core file. The folder with your settings and saves stays on the drive.

**No connection?** [Build a ZIP on your computer](../download.html) and copy the extracted files to your drive.

# Edit the menu · F7

Press **F7** and highlight the entry you want to change.

![Edit menu showing the selected entry](img/host-edit-menu.png)

*Moving an entry leaves the default machine unchanged.*

## Pick a favourite

Press **A** to mark the selected machine as the default. Choose **Auto** in [System settings](08-settings.md) to start it at power-on.

## The menu is full

Remove an entry you no longer use with **DEL** twice. Its file stays on the drive. You can start it later from **F3** with **S**.

## Organise the list

- Press **+** to move an entry up or **-** to move it down.
- Press **C** to rename it. Type the new name and press **RETURN**.


Press **F1** to check the result.

# System settings · F8

Press **F8** or **SHIFT** + **F7** on the C64 keyboard.

![System settings with the Host menu tab open](img/host-settings.png)

*Use the number keys 1 to 5 to switch tabs.*

## Keep everything in one folder

The MultiCore folder holds your cores, ROMs, saves, settings, patches, reports and updates.

![MultiCore folder page](img/host-multicore-folder.png)

*Shown when something of MultiCore still lies outside the folder.*

1. Open the **Flash** tab (**3**), select **MultiCore folder** and press **RETURN**.
2. Choose **Put everything into the folder**. Or choose **Move all to another medium or folder**.
3. Read what will happen and press **RETURN**. Keep the drive connected until the board restarts.

If the power fails, nothing is lost. The next start uses the old place or finishes the move.

## Connect a NAS or PC

Open **Network drives** (tab **5**) and press **A**. Follow the [network drive instructions](16-network-services.md) to add and test a share.

## Choose what starts at power-on

Under **Host menu**, find the boot behaviour setting.

| Choose | What happens |
|---|---|
| Menu | Wait for you to select a machine |
| Auto | Start the [default machine](07-edit-menu.md) |
| Last | Start the machine you used last |

Hold **C=** at power-on to open the menu for one session.

## Adjust the picture

Press **V**. Choose a mode and press **RETURN**. If the picture looks right, press a key within eight seconds to keep it.

![Picture page with display modes](img/host-picture-page.png)

*The current mode is marked “now”.*

## Find another setting

Press **C=** + **SPACE** and type part of a setting’s name. Select a result and press **RETURN**.

# Update MultiCore

**From 0.3.5 or newer** — Use the **.txu** update for your FPGA. Your boot menu and settings stay in place. Update the host before replacing any cores.

> **WARNING** If you go back to 0.3.6 or earlier, the boot menu will be empty. Use [F3](05-file-browser.md) to add your cores again. Your cores, ROMs and saves stay on the drive.

**From 0.2.x through 0.3.4** — Follow section 3a of the [installation guide](installer.md).

**Only updating cores?** Use [F5 Download](06-download.md). Core updates are independent of host releases.

## Prepare the update

1. On [Download](../download.html), choose your FPGA, then **.txu** and the cores you want to update.
2. Extract the ZIP on your computer. Copy the `txu` folder and `hostrecovery.bin` to the root of your drive.
3. Copy the applications from `cores/apps` into the `apps` folder beside your installed cores. Leave the new core files on your computer for now.

## Update the host first

![Host update selected in the File Browser](img/host-browser-txu.png)

*Check the filename and version before you continue.*

1. Press **F3**, open `txu`, select the update and press **U**.
2. If flash protection is on, check the prompt below.
3. Review the changes. Cancel if the file or version is wrong.
4. Keep the power on until the board confirms the write and verification. If it does not restart automatically, switch it off and on.

## If flash protection is on

- **Deactivate once and update?** Press **RETURN** to allow this update. The host continues immediately.
- **Deactivate and reboot?** Press **RETURN** to restart the board. Open the update again after the restart.

These prompts also apply to host updates from **F5**. Press **←** to cancel.

> **WARNING** If you see “The flash may not boot”, keep the power on. Press **RETURN** to retry from memory. Leaving this screen may require a JTAG cable.

## Update the cores

**Keep the update file in `/txu`.** The host can load the registry app from it when you open **F5** and the network drive library when you first connect to a share.

Use [F5 Download](06-download.md) or copy the new `.cor` files into your existing cores folder. Keep the subfolders with your ROMs, settings and saves.

The first time you start a core after this update, MultiCore copies it to flash again. Later starts skip the copy while that core is still in flash.

# Report a problem

Write down what you selected, what you expected and what happened. Photograph any error message before leaving the screen.

## Save a report

1. Insert an SD card or USB stick.
2. Press **F8** and open the **Host menu** tab.
3. Select **Bug report** and press **RETURN**.
4. Look in `MultiCore/report`, or in `report` on your drive, for the newest text file.

The report includes your settings and the last starts. Passwords, PIN and access key are left out.

If the problem occurs inside a core, check its own **F8** → **System** menu for a bug report option.

## Before sharing

Check the text for personal filenames and network addresses. Include the host version, core version and steps that reproduce the problem. Keep backups and ROM files private.

[How to report a bug](../contribute.html)

# Use a core

A core turns your board into a particular machine. Choose it in [Boot menu](04-boot-menu.md) and press **RETURN**.

## Open the running machine’s menu

Press the board’s **Menu** button. Many cores also accept **F10** on a USB keyboard.

![VIC-20 core menu](img/core-home-vc20.png)

*Once a core starts, the function keys control that machine’s menu.*

## Switch machines

Open the core menu and choose **F8** → **System** → **Return to host menu**. Select another machine and press **RETURN**.

## Load a game

In cores with the common menu, press **F3** for **Library**. Browse to your game and press **RETURN** to see the available actions.

![Core library with files and folders](img/core-library.png)

*Choose a file that matches the machine you started.*

| Machine | Try this |
|---|---|
| C64 | Mount a .d64 disk image |
| VIC-20 | Run a .prg program |
| Amiga | Mount an .adf disk in DF0 |
| NES or SNES | Open a .nes or .sfc game |

For a missing system file, see [ROMs](12-roms.md). The full reference below lists controls and supported formats by machine.

# Add ROM files

Some machines need a copy of their original system software before they can start. The ZIP contains no game files or proprietary ROMs.

## Check what you need

| Machine | Files to supply |
|---|---|
| TRX64U | None. It uses the board’s C64 ROMs. |
| VIC-20, PAL | `basic.bin`, `kernal.bin`, `char.bin` |
| Amiga 500 | A 256 or 512 KB Kickstart file ending in `.rom` |
| NES or SNES | No system ROM. Some SNES games require extra chip firmware. |

[Look up other machines and exact file sizes](installer.html#5-roms-per-core).

All file names of every core in one list: [text](../data/roms.txt), [CSV](../data/roms.csv), [JSON](../data/roms.json). It is made from the core files in the registry.

## Let MultiCore sort them

Put all your ROM files into one folder on your drive. Subfolders are fine.

1. Install the cores you want to use.
2. Press **F8**, open **Cores and ROMs** and press **I**.
3. Open the folder with your ROMs and press **RETURN** on the **..** row or on a file.

![Cores and ROMs page with missing files](img/host-cores-roms.png)

*The page shows which files each core still needs.*

MultiCore recognises the files and copies each one to the cores that need it. Run it again after adding another core. On the [web page](16-network-services.md#open-the-web-page) you can drop ROM files onto the same page.

## Put the files in the right folder yourself

1. Start the core once so it can create its folder.
2. Read the missing filename and path on screen.
3. Copy your ROMs into that core’s `roms` folder and start it again.

Paths below start at the root of your drive. If you use the MultiCore folder, prefix each path with `/MultiCore/`.

For example, the VIC-20 looks for `cores/vc20/roms/basic.bin`. The Amiga 500 uses `cores/amiga/roms/`. Each machine needs its own copy.

# Run other firmware

You can start another firmware for one session while keeping MultiCore installed.

## Try it once

1. Copy your supported `.cfw` or `.ue2` file to USB or SD.
2. Press **F3** and select the file.
3. Press **S**. When asked **Start full firmware?**, press **RETURN** to start or another key to cancel.

![Firmware selected in the File Browser](img/host-browser-cfw.png)

*Use S for a single session. A adds an entry to your boot menu.*

## Return to MultiCore

Switch off and hold **C=** as you power on again.

> **WARNING** An updater launched inside the other firmware can overwrite MultiCore if flash protection is off. For a permanent change, read [Restore the original firmware](14-recovery-and-way-back.md).

# Recovery and restore

First decide whether you want to run the original firmware once, restore it permanently or repair MultiCore.

## Run the original firmware once

Select its backup entry in **F1** and press **RETURN**. To get back to MultiCore, hold **C=** at the next power-on.

## Restore the original firmware permanently

> **WARNING** Restore removes MultiCore from flash. Use a backup from this board. Keep the power on throughout the write and verification.

1. Open **F3** and find the backup `.cor` in `cores`.
2. Select it and press **R**. Check the board and firmware details before confirming.
3. Follow the prompts. Wait for successful verification and restart.

If the screen says **The flash may not boot**, keep the power on and press **RETURN** to retry.

## Repair a damaged host application

If the screen stays dark after a failed update and the board has already restarted, the recovery program may be waiting for a file.

Copy [hostrecovery.bin](https://github.com/Jondalar/TRX64U-MultiCore/releases/latest/download/hostrecovery.bin) to the root of a USB stick or SD card. Insert it and wait for recovery to finish.

This repairs the host application only. For a damaged bitstream or a board that still won’t start, see the cable recovery instructions in the full reference below.

# Troubleshooting

## The screen says “Update FAILED”

Keep the board powered. Photograph the entire message. If the host explicitly offers **RETURN** to retry, use it. Otherwise [record the problem](10-bug-report.md) without restarting.

## The screen is blank

During recovery, follow [Repair a damaged host](14-recovery-and-way-back.md). If the boot menu is running but your screen cannot display it, press **V**, **DOWN**, then **RETURN**. Press a key within eight seconds if the picture appears.

## My old firmware starts

Hold **C=** at power-on. Set the boot behaviour to **Menu** under [System settings](08-settings.md).

## My settings are missing

If the host says it is using defaults, reconnect the SD card or USB stick that holds your settings and restart the board.

## My core is missing

Check that the drive is connected. If the file exists but has no menu entry, open **F3**, select the file and press **A**.

## The machine asks for a ROM

Check the exact filename, size and [ROM folder](12-roms.md). Files for one core do not automatically appear in another core’s folder.

# Connect to your board

> **WARNING** The FTP server has no password, and the web page’s PIN travels unencrypted. Use a trusted private network.

## Find the address

Connect an Ethernet cable or open **F8** → **Network** → **WiFi** to configure wireless access. Look for the address next to LAN or WiFi at the top of the menu.

![Network page with connection information](img/host-network.png)

*Use the address shown on your own board.*

## Add a network drive

Share a folder on your NAS or PC. For SMB, give a user access to the share. For NFS, allow the board’s IP address.

1. Open **F8 → Network drives** (tab **5**) and press **A**.
2. Name the drive, for example `Games`. Choose **SMB share** (SMB 2 or 3) or **NFS export** (NFS 3 over TCP).
3. Enter the server name or IP address. Enter the folder separately.
4. For SMB, enter the share name, for example `Games/roms`, then your username and password. For NFS, enter the export path, for example `/volume1/roms`.
5. Leave **Read only** selected for browsing. To copy files back, choose **Read and write** and allow writes on the server.
6. Choose whether to connect at startup. Select the saved drive and press **T** to test it.

Open **F3** and select the drive beside SD and USB. You can also open it from the core’s Library.

**Library missing?** After an update, leave the original `.txu` in `/txu` on your card or stick for the first connection.

**Offline?** Press **T** and check the message below the list. Press **RETURN** to edit the drive. **DEL** followed by **RETURN** removes the connection and leaves the server files intact.

## Open the web page

Enter `http://` followed by the board’s address in the browser of a computer, tablet or phone on the same network. On the first visit you choose a **PIN** of four digits. Every other browser asks for it once.

![Web page with the boot menu](img/web-boot-menu.png)

*Start machines, install cores, sort the menu and change settings. The screen of the board follows.*

**Forgot the PIN?** Look at **F8** → **Network** → **Web PIN** on the board.

Some actions ask for confirmation.

Scripts use the **Access key** from the same tab. One key works for the host and for cores built for 0.4.0.

## Copy files over the network

Use an FTP client on port **21**. Copy your core file to the drive’s `cores` folder. On the board, open **F3**, select the file and press **A**.

# Glossary

## What runs on the board?

**Host** — MultiCore’s startup software. It shows the boot menu and starts the machine you choose.

**Core** — A machine you can load, such as a VIC-20 or an Amiga.

**ROM** — System software a machine needs to start. A game or disk image supplies different content.

**MultiCore folder** — One folder on your drive for everything: cores, ROMs, saves, settings, patches, reports and updates.

**Cores folder** — `cores` inside the MultiCore folder, or `/cores` on older installations. It holds the core files and their folders for settings, ROMs and saves.

## Which file do I need?

| Extension | Use |
|---|---|
| .cor | A machine or packaged firmware |
| .ue2 or .cfw | An installer or firmware image. Check the filename and instructions. |
| .txu | An update for an installed MultiCore host, one file per FPGA |
| .txp | A patch for the Commodore or Gideon firmware |
| .u2a | An application used by the host or a core |

## Where do downloads come from?

The **registry** lists available cores and versions. Open it with **F5** on the board or [choose cores on the website](../download.html).
