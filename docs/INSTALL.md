# Installation Guide

This guide is for people who want to build a **Library** device - a self-contained,
offline "library in a box" that runs on a Raspberry Pi and serves Wikipedia, music,
e-books, and offline maps over its own WiFi hotspot. No internet connection is needed
by the people who use it.

If you are a developer wanting to understand or modify how the system is built, read
[DEVELOPERS.md](DEVELOPERS.md) instead. Once your device is running, see
[USAGE.md](USAGE.md) for how to use it.

For a video demonstration, watch <a href="https://librarydepository.com/watch-install.html" target="_blank" rel="noopener noreferrer">Install to Raspberry Pi</a>.
The complete [walkthrough video index](WALKTHROUGHS.md) also covers content and
apps. Bootstrap copies the videos to `/Library/library/_walkthrough_videos`
during First Boot so they are available offline from the Library home page.

Installing on an x86 PC? Watch <a href="https://librarydepository.com/watch-install-x86.html" target="_blank" rel="noopener noreferrer">Library - Install on x86</a>
and follow the separate [Debian installer](https://github.com/holly-the-dude/debian_bootstrap)
and [Library-Creator_x86](https://github.com/holly-the-dude/Library-Creator_x86)
guides. This installation guide covers Raspberry Pi hardware.

---

## What you are building

When installation finishes, the Raspberry Pi will:

- Broadcast an **open WiFi network named `library`**.
- Serve a web home page at **`http://library`** (or `http://10.1.1.1`) to anyone who connects.
- Offer Wikipedia, a music player, an e-book reader, and offline maps with turn-by-turn
  driving directions - all offline.
- Show status messages on an attached TFT screen (or HDMI monitor) while it boots.
- Offer **Meshtastic Communications** at `http://library:8086`: the radio client when a USB radio answers,
  or the firmware setup terminal when no Meshtastic radio answers.

---

## Requirements

### Hardware

| Item | Notes |
|------|-------|
| Raspberry Pi | Pi 3 (dont expect speed), Pi 4, or Pi 5 (2gb works) |
| microSD card | 32 GB or larger, for Raspberry Pi OS and install files|
| USB drive | Holds the library content (Wikipedia, music, books, maps). Larger is better - content can ginormous |
| Display | A 3.5" TFT, 2.4" TFT, or an HDMI monitor. The display is optional but recommended for seeing boot status |
| Power supply | The official supply for your Pi model |
| Meshtastic radio (optional) | USB radio, matching antenna and data cable; ESP32 required for the bundled firmware flasher |
| GPS receiver (optional) | USB NMEA receiver for maps; this is a separate device from the Meshtastic radio |

### Software

- **Raspberry Pi OS** (64-bit, Debian-based). Bullseye, Bookworm, and Trixie are all supported - the installer detects Trixie and applies compatibility fixes automatically.
- Dont skimp select the "Raspberry Pi Desktop, cause you can hook up a monitor mouse,keyboard an still use this thing
- Network access **during installation only** (WiFi or Ethernet) so the Pi can download packages and container base images. The finished device does not need internet.
- Root access on the Pi.

---

## Step 1 - Flash Raspberry Pi OS

1. Use [Raspberry Pi Imager](https://www.raspberrypi.com/software/) to flash Raspberry Pi OS (64-bit) to your microSD card.
2. In the Imager settings, enable SSH and DO NOT configure wifi.
1. insert the microsd card
2. plug in your usb drive
3. install the tft display or hdmi video
4. connect the pi's ethernet port to an active port on your router
3. Boot the Pi and log in as `root` (or use `sudo bash` to become root).

## Step 2 - Get the installer onto the Pi

Clone this repository into root's home directory:

```bash
cd /root
git clone https://github.com/holly-the-dude/Library-Creator.git
```

That's all you need to do. You'll run the installer directly from the cloned repository in
Step 4 - during First Boot it copies itself to `/root/bootstrap` automatically so the
auto-resume cron job (`/root/bootstrap`) can pick it up after each reboot. You do
not need to copy or `chmod` anything by hand.

## Step 3 - Attach the USB drive

Plug in the USB drive that will hold your library content.

> ⚠️ **Warning:** During a fresh install, any inserted USB drive that is **not** already
> labeled `Library_USB` will be **reformatted** (as exFAT). The installer gives you a
> 30-second countdown to remove it if you plugged in the wrong drive. Make sure the drive
> holds nothing you want to keep.

If your drive is already set up as `Library_USB` from a previous install, it will be left
alone.

## Step 4 - Run the installer

Run it straight from the cloned repository:

```bash
cd /root/Library-Creator
./bootstrap
```

You will see the main menu:

```
╔══════════════════════════════════════════════════╗
║       Library Bootstrap Installer                ║
║       Raspberry Pi Edition                       ║
╚══════════════════════════════════════════════════╝

  Main Menu
──────────────────────────────────────────────────
  1) Fresh Install          - Full installation from scratch
  2) Reinstall / Upgrade    - Git pull, then reinstall cleanup
  3) Restart Install        - Clear boot flags and install from scratch
  4) System Status          - Check installation progress
  q) Quit
──────────────────────────────────────────────────
```

Choose **`1) Fresh Install`**. You will be asked:

1. **Display type** - pick what is attached:
   - `1)` TFT 3.5" (480×320)
   - `2)` TFT 2.4" (320×240)
   - `3)` HDMI, auto-scaled status messages
   - `4)` HDMI desktop (Pi desktop + kiosk browser)
2. **HDMI resolution** (HDMI modes only) - `Auto-scale` is recommended; the Pi reads the monitor's native resolution automatically.
3. **Confirmation** - review the summary and confirm to begin.

## Step 5 - Let it run (three boot stages)

Installation runs in **three stages, each separated by an automatic reboot**. The
installer sets up a cron job that resumes the next stage automatically after each reboot,
so you can leave it alone.
Once it starts running its borring lots of updates and installs, and time. If you have chosen a fast microsd card then it will be faster.
you can always get a cup of coffee!

| Stage | What happens |
|-------|--------------|
| **First Boot** | Formats the USB, downloads content, installs packages (Python, Ansible, Podman), configures the display, builds the containers, sets WiFi country, then reboots |
| **Second Boot** | Shows a "configuring" splash, runs the Ansible playbook that installs and wires up all services, then reboots |
| **Third Boot** | Removes the resume cron job, shows the "ready" splash, cleans up temporary network config, and reboots into production mode |

The TFT/HDMI display shows progress messages throughout. Total time depends on your Pi,
network speed, and how much content is downloaded - expect anywhere from 30 minutes to a
couple of hours.

## Step 6 - Verify it worked

When the final boot finishes:

1. On another device (phone, laptop), look for an **open WiFi network named `library`** and connect to it.
2. Open a browser to **`http://library`** (or `http://10.1.1.1`).
3. You should see the Library home page with links to whatever content you installed.
4. Open **Music** to choose **Music library (LMS)** or **iPod-style player**, and
   **Maps** to choose **OpenStreetMap** or **StreetZim**. A choice labelled
   **Not running** did not pass its service check. StreetZim and the iPod-style
   player can open with empty content folders when their images are installed.

You can also check status directly on the Pi:

```bash
./bootstrap
# choose 4) System Status
```

The status screen reports stage flags as `COMPLETE`. These flags alone do not
prove every task succeeded; check the installation logs if services are missing.

---

## Set up the Meshtastic radio

For messaging after setup, follow [Meshtastic Communications](USAGE.md#meshtastic-communications).
Prepare a second reachable radio for an exchange of test messages. Set the LoRa
region for the installation location and match your group's radio/channel settings.
The bridge preserves an already-configured region; for an unset radio it applies
`LORA_REGION` (default `US`). Configure that default before first provisioning an
appliance elsewhere; see the [radio defaults](../setup_library/files/containers/meshtastic/README.md#hardware-and-firmware).

Both radio images and their launchers use port 8086. When updating an existing
installation, rebuild the image, deploy the updated playbook and recreate the
container; see [flasher upgrades](../setup_library/files/containers/meshflash/README.md#port-configuration-and-upgrades).

1. Plug the radio into the **Pi** with a data-capable USB cable and attach its antenna.
2. Open `http://library:8086` (or `http://10.1.1.1:8086`). A radio already running
   Meshtastic opens the web client; choose an **HTTP** connection to `library:8086`.
3. If the setup terminal appears, select the radio's serial port, exact board model,
   firmware version, and operation. Erase & install removes the radio's settings and keys.
4. Wait for completion and let the radio reboot. Reboot the Pi, or run as root over SSH:

   ```sh
   ansible-playbook /root/start_library.yml --tags mesh
   ```

The check stops both radio containers, probes again, and starts the selected service.
Do not run it while a flash is in progress. Selection happens at startup or on this
command, not continuously while the browser is open. No responding radio also offers
setup when no radio is attached; the firmware menu cannot flash until one is connected.

The device menu can include a GPS receiver. Check `ls -l /dev/serial/by-id/` on the Pi;
port numbers can change. With multiple responding radios, select one explicitly using
`-e meshtastic_device=/dev/serial/by-id/your-radio` on the startup command.

Both `localhost/meshtastic:latest` and `localhost/meshflash:latest` must be built or
loaded locally. The installer calls `build_pods.sh`, which requires both build folders.
The flasher bundles firmware while online; no internet is needed for bundled releases.
See the [Meshtastic README](../setup_library/files/containers/meshtastic/README.md) and
[meshflash README](../setup_library/files/containers/meshflash/README.md) for device
mappings, supported firmware, SSH access, and upgrades from older images.

## Adding map content (tiles + routing)

The **Maps → OpenStreetMap** viewer has two independent kinds of data, both stored on the USB under
`/Library/maps`:

| Data | Path on the USB | Purpose |
|------|-----------------|---------|
| **PMTiles** | `/Library/maps/pmtiles/<state>_2025-12.pmtiles` | The map you see and pan/zoom |
| **OSM extract** | `/Library/maps/osm/region.osm.pbf` | Routing data for driving directions |

The viewer auto-discovers any `.pmtiles` files. Driving directions only work when a
routing extract named `region.osm.pbf` is present, and routes only within the area that
extract covers.

The easiest way to load both is the helper script in the `library_maps` container folder,
which downloads a state's tiles **and** its routing extract and activates it for routing:

```bash
cd /root/install/setup_library/files/containers/library_maps
# download Georgia's map tiles + routing data, and make it the active route region:
./scripts/get-state.sh georgia
```

You can load several states' tiles for viewing and choose which one routes:

```bash
./scripts/get-state.sh georgia florida        # tiles + pbf for both
./scripts/get-state.sh --route georgia         # pick georgia as the routing region
```

After changing the routing extract, restart the routing engine so it rebuilds its graph
(the startup playbook also does this automatically on the next boot):

```bash
podman restart graphhopper
```

> ⚠️ **Raspberry Pi memory limit.** Building the routing graph is memory-intensive. On a
> **2 GB Pi, use single-state extracts only** - a multi-state or regional `.pbf` (over
> ~1.5 GB) will run out of memory while importing and routing will never come up. Map
> **viewing** (PMTiles) is unaffected and works at any size. `get-state.sh` warns you if
> an extract looks too large.

---

## Checking progress and logs

- **Status screen:** `./bootstrap` → `4) System Status`
- **Auto-install log:** `/root/install.log`
- **Ansible playbook log:** `/root/installplay.log`

View a log with:

```bash
less /root/installplay.log
```

---

## Reinstalling or upgrading

Run `/root/Library-Creator/bootstrap` and choose **`2) Reinstall / Upgrade`**.
After you confirm, this:

- Runs `git -C /root/Library-Creator pull --ff-only` to update the current branch
  from its configured upstream
- Clears the boot-stage flags (`.0boot`, `.firstboot`, `.secondboot`, `.thirdboot`)
- Removes `/root/install`, `/root/display`, and `/root/start_library`
- Stops all Podman containers
- Removes all Podman container images

The Git update needs internet. If the checkout is missing or the pull fails,
cleanup does not start. Resolve the reported Git or connection error and retry;
the installer does not discard local changes or force a merge.

After cleanup finishes, the installer exits. Run
`/root/Library-Creator/bootstrap` again and choose **`1) Fresh Install`** to use
the updated installer and rebuild the installation. Reinstall cleanup does not
delete USB content; the normal Fresh Install formatting rules still apply to
drives without the `Library_USB` label.

To restart an interrupted install, choose **`3) Restart Install`**. Select the
display and confirm: the installer clears `.0boot`, `.firstboot`, `.secondboot`
and `.thirdboot`, then runs a fresh installation from First Boot. The same USB
formatting rules apply as for **`1) Fresh Install`**.

---

## Troubleshooting

### Startup: the main QR-code page does not appear

If the Library's main QR-code page does not appear after startup, connect to the
Pi over SSH using your account and the Pi's IP address, then become root:

```bash
ssh your-user@your-pi-ip
sudo -i
```

Replace `your-user` and `your-pi-ip` with your SSH username and the Pi's IP address.
View the Library startup service logs to find where startup stopped or failed:

```bash
journalctl -u start_library
```

If the boot process is still running, follow the logs as new messages arrive:

```bash
journalctl -u start_library -f
```

Press **q** to leave the log viewer, or **Ctrl+C** to stop following live logs.
This only closes the log view; it does not stop the Library startup process.

### Other installation issues

**The installer didn't resume after a reboot.**
Check that the resume cron entry exists:

```bash
cat /var/spool/cron/crontabs/root
```

It should contain a line calling `/root/bootstrap --auto`. If the system has been up
longer than 5 minutes, auto-resume won't fire. Run `./bootstrap` and pick
`3) Restart Install` to install again from scratch.

**The Ansible stage failed.**
Read `less /root/installplay.log` to find the failing task. Then use
`3) Restart Install` after fixing the underlying problem.

**Port 8086 shows firmware setup even though a radio is connected.**
The radio did not complete a Meshtastic handshake. Check its USB cable, firmware,
and whether another serial client has the port open. A recognized ESP chip or USB
adapter is not proof that Meshtastic is running. The bridge never installs firmware
automatically. See the radio READMEs linked above.

**The USB storage wasn't detected.**
The device must be labeled `Library_USB` and formatted exFAT. A fresh install handles
this for you; if you're mounting an existing drive, confirm the label with
`lsblk -o NAME,FSTYPE,LABEL`.

**The display shows nothing / wrong colors.**
Confirm you picked the correct display type during install. To change it, choose
`3) Restart Install` and select the correct display. Serial consoles may not render the
color status messages properly - use SSH or a real terminal.

**I can't see the `library` WiFi network.**
The hotspot needs full control of `wlan0`. If something else (like NetworkManager)
is holding the interface, the hotspot container can't start. See the hotspot notes in
[DEVELOPERS.md](DEVELOPERS.md).

For a deeper reference on every menu option, boot stage, and file location, see
[`bootstrap.md`](../bootstrap.md) in the repository root.

## Add offline collections after installation

For music, use **Downloads → Upload files → Music files**. Both players read
`/Library/music`. Open **Music → Music library (LMS)** and run its scanner, or
**Music → iPod-style player** and press **Rescan music folder**. The iPod-style
player uses port 2001 and needs no LMS database. See the
[music player guide](../setup_library/files/containers/music_player/README.md)
for adding it to an existing appliance, and the [Usage Guide](USAGE.md#using-the-music-player)
for playback controls.

Open **Downloads → ZIM Library** to browse Kiwix collections with readable
titles, descriptions, sizes, and language filters. English is selected by
default. Choose **Maps (ZIM)** in the Collection filter for offline map archives,
or browse Wikipedia, books, travel guides, and other available collections.
Download selected files, then restart the Library to make them available in
its **Wikipedia / Kiwix** reader.

For regional StreetZim archives, choose **Downloads → StreetZim maps**. Completed
files save to the same `/Library/wiki` folder on the USB. Restart StreetZim or
the Library, then choose **Maps → StreetZim** on the homepage. The Maps menu
also offers **OpenStreetMap**, which uses PMTiles from **Downloads → OpenStreetMap
tiles** and GraphHopper data from **Downloads → Routing**.

With the updated images and startup playbook, StreetZim owns the auto-detected
USB GPS and both map viewers share its position. OpenStreetMap can be stopped
without interrupting StreetZim's GPS. See the
[StreetZim integration instructions](../setup_library/files/containers/street_zim/README.md#install-the-integrated-maps-menu-and-startup)
for upgrading an existing appliance.

See the [downloader guide](../setup_library/files/containers/data_download/README.md#browse-the-zim-library)
for browsing and updating the downloader on an existing installation.

## Optional browser office apps

Fresh Install and Restart Install ask whether to enable **Office** (WordCraft,
DeckCraft, and GridCraft). It requires **a keyboard and a pointing device
(mouse, touchscreen, or trackpad)** on the browser device. The default is No.
The image is built either way: Yes retains `localhost/craft_apps:latest`; No
retains `localhost/craft_apps:dontrun` and removes the `:latest` alias.
`start_library.yml` skips Office when `:dontrun` exists, even if `:latest` also
exists. Disabled Office does not appear in the generated homepage navigation.

Enabled Office opens at **https://library:3001**, using a self-signed certificate.
Only HTTPS is published. Startup creates `/Library/documents` if missing and
mounts it at `/documents`; settings use the `craft-apps-config` volume on native
storage, including when the content drive is exFAT.

For an existing installation, build/load the `craft_apps` image, deploy the
updated startup playbook, and rebuild the webserver image. Use bootstrap →
**6) Configure Office** (or `--configure-office`) to change the choice without
reinstalling, then restart the Library. Save open documents first. See the
[Library Office guide](../setup_library/files/containers/craft_apps/README.md)
for build commands, tag handling, and deployment details.
