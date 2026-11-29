# Library Data Download

A small Python web application for Raspberry Pi / Podman. Open
**http://library:4826** or **http://<pi-ip>:4826** to choose content for the
mounted Library USB drive. The Library homepage has a **Downloads** tab after
Meshtastic and before Shutdown, linking to **http://10.1.1.1:4826**. Podman
forwards host port **4826** to the app listening on **0.0.0.0:4286** inside the
container. The interface uses
the Library website's dark purple, green, and blue palette, with local assets
and no frontend dependencies.

## Documentation

- [Development guide](docs/DEVELOPMENT.md): Python programs, startup/connectivity,
  threads, discovery, storage, downloads, extraction, and persistent files.
- [HTTP API reference](docs/API.md): endpoints, state/catalog/job fields, request
  tokens, action bodies, and errors.
- [Testing guide](docs/TESTING.md): test coverage, local/container commands, and
  Raspberry Pi acceptance checks.
- [Routing data sources](docs/ROUTING.md): where to download regional OSM data
  for GraphHopper; download, select, and activate a region after restart.

The Python modules also include function and class docstrings for IDE help.

## Startup and sources

On startup it first checks the Pi's internet connection. While offline, the
main page displays **"No Internet, its really hard to go on like this"** and
the container retries every **30 seconds**. Once connected, it automatically
discovers all five sources independently in the background. Drive capacity is
reported even while offline, and local uploads remain available. It downloads content only when you
select files and press **Download selected**.

Connectivity checks use small HTTPS HEAD requests to the source sites, falling
back to another host if one is unreachable. Checks continue every 30 seconds
while running, so the message reappears if connectivity is lost and the catalog
refreshes automatically on reconnection. Download/refresh controls are disabled
while offline; the local webpage and **Upload files** remain accessible.

| Source | Files offered | Destination on the USB drive |
| --- | --- | --- |
| [Project N.O.M.A.D. Maps](https://github.com/Pendia/Project-N.O.M.A.D-Maps) | Regional `.pmtiles` files, resolving Git LFS pointers | `/Library/maps/pmtiles/<filename>.pmtiles` |
| [Geofabrik US regions](https://download.geofabrik.de/north-america/us.html) | Current regional `.osm.pbf` routing extracts with exact sizes and MD5 checksums | `/Library/maps/osm/<region>-latest.osm.pbf` |
| [Kiwix ZIM Library](https://library.kiwix.org/) | Offline websites, books, videos, encyclopedias, and maps; readable descriptions, language and collection filters | `/Library/wiki/<filename>.zim` |
| [StreetZim maps](https://streetzim.web.app/) | Regional OpenStreetMap ZIM archives with search/navigation; downloads hosted by Internet Archive | `/Library/wiki/<filename>.zim` |
| [Survivor Library](https://www.survivorlibrary.com/index.php/main-category-index/) | Only category ZIP links, discovered by visiting each section | `/Library/library/<ZIP-name>/<PDF paths from archive>` |

For example, `Accounting.ZIP` extracts its PDFs beneath
`/Library/library/Accounting/`. Other file types inside a ZIP are skipped. The
downloaded ZIP is removed after successful extraction. Existing destination
files or category folders are kept and shown as **Already present**.

## Clone a drive

Select **Clone** to copy the running SD card or the `Library_USB` content drive
to a spare drive plugged into the Pi. **OS clones require an SD
card**; identified USB sticks and other media are blocked. If the adapter cannot
report the media type, a prompt asks you to verify the SD card and OS copy
before the separate erase confirmation.
`Library_USB` content can be cloned to a USB stick. The destination can be smaller than the source: it needs room for the **used data
plus filesystem overhead**. For example, 100 GB of content on a 512 GB source
can fit on a 128 GB stick. The page checks capacity and requires confirmation
before erasing the destination. Current system/content drives are protected.
During copying, progress shows average copy speed and approximate time remaining
for the current stage (USB content, SD root, or SD boot).

After copying, the destination is flushed and safely unmounted. When prompted,
unplug only the destination; the Library then restarts automatically, bringing
its readers back during boot. Leave the original drive and power connected.

Cloning works offline and requires the optional host clone service. See
[Clone setup and usage](docs/CLONE.md) for installation, supported layouts,
progress, and testing. The existing startup cloning code is retained.

## Browse the ZIM Library

Open **ZIM Library** in Downloads to browse the Kiwix catalog used by IIAB.
English is selected initially; choose **All languages** or another language to
see more. Search titles, descriptions, language names, and filenames. Use the
**Collection** selector to narrow the list to Wikipedia, books, travel guides,
video collections, **Maps (ZIM)**, and other available collections. Titles and
descriptions come from Kiwix and retain their original language.

Each entry shows its description, language, collection, edition, date, and
size. A `≈` marks an approximate catalog size; Kiwix may round it to KiB.
Before transferring a selected ZIM, the downloader reads its exact byte size
and SHA-256 from Kiwix's Metalink metadata. Edition labels explain full articles with pictures, articles without
pictures, and short introductory articles. Expand **File details** for the
filename and save path. **Latest editions only** keeps the newest dated file
for each filename variant; pictures/no-pictures editions remain separate.

For map archives, select **Maps (ZIM)** and search for a country or region.
These ZIMs save to `/Library/wiki` and open through the existing **Wikipedia /
Kiwix** reader after restarting the Library. They do not populate the dedicated
Maps app or provide its driving directions. Continue using **OpenStreetMap tiles** for PMTiles
map layers and **Routing** for GraphHopper data. Availability comes from the
live catalog; a region is offered only when Kiwix publishes it.

For StreetZim's regional maps, use the separate **StreetZim maps** tab. Search
by region, read its description and supported features, then choose
**Download selected**. Catalog sizes marked `≈` are estimates; before transfer,
the downloader obtains the exact byte length and MD5 from Internet Archive.
It verifies the ZIM signature, length and MD5 before publishing to
`/Library/wiki`. Resume, cancellation and existing-file protection work as for
the other sources. No map archive is fetched just by browsing the catalog.

After a completed download, restart `street_zim` (`sudo podman restart street_zim`)
or restart the Library, then open **Maps → StreetZim → Open map library**.
StreetZim rebuilds its private archive catalog at startup. Its USB GPS feed is
also shared with **Maps → OpenStreetMap** by the updated boot playbook.

Catalog discovery fetches metadata in bounded pages, never the archives.
If a refresh fails, cached entries remain available with a source error.
Existing downloads are kept. Rebuild the `data_download` image and recreate
its container to install this change, then select **Refresh sources**.

## Source acknowledgments and availability

### Project N.O.M.A.D. Maps and the open mapping community

Thank you to **Pendia**, **Crosstalk Solutions / Project N.O.M.A.D.**,
**Protomaps**, and **OpenStreetMap contributors** for the work that makes these
offline maps possible. Preparing regional files and sharing the tools and map
data makes a practical difference for small offline libraries like this one.

The maps are publicly available through
[Project N.O.M.A.D. Maps on GitHub](https://github.com/Pendia/Project-N.O.M.A.D-Maps).
Their reuse comes from the published licenses, rather than GitHub hosting alone:
the repository specifies MIT unless otherwise noted, identifies its PMTiles as
Open Database License Produced Works, and lists separate font and icon licenses.
See the [upstream license notes](https://github.com/Pendia/Project-N.O.M.A.D-Maps#license)
and [Protomaps attribution guidance](https://docs.protomaps.com/basemaps/downloads).
Keep the applicable notices and OpenStreetMap attribution with the content.

Hosting, download URLs, available files, and terms for future releases can change.
Check the upstream notices for the version you use; this downloader does not
guarantee that these sources will remain available.

### Survivor Library and Rocky

A special thank-you to **Rocky**, who runs
[Survivor Library](https://www.survivorlibrary.com/), for preserving and organizing
so much practical knowledge and making those collections accessible.

From the Library-Creator maintainer: years ago, I gave Rocky an alpha version of
what I was building, and he was okay with the project. I appreciate his support
and the years of work behind Survivor Library. This is the history of our
conversation, rather than a blanket license for every document in the collection.

When a **full Library kit** is purchased, a small portion of the proceeds **may
be donated to Survivor Library** to support that work. This is discretionary;
there is no fixed amount or percentage promised for each purchase.

## Routing data downloads

For driving directions, [Geofabrik](https://download.geofabrik.de/) supplies
regional OpenStreetMap `.osm.pbf` extracts. GraphHopper imports those files to
build a local routing graph; PMTiles supply the displayed map. See
[routing sources and the Library file layout](docs/ROUTING.md), including a
Georgia example.

In **Routing**, download a region, then press **Use after restart** beside the
verified file. This queues a choice without changing the running routing service.
Use **Cancel region change** to withdraw it, or choose another downloaded region.
After downloads finish, shut down and restart the Library. Startup stops
GraphHopper, verifies and copies the chosen extract to `maps/osm/region.osm.pbf`,
and rebuilds the graph. One region is active at a time. A PMTiles layer selection
does not switch routing regions.

Allow room for the named download, a second active copy, and the generated graph.
Large extracts may exceed a small Pi's RAM during import. The UI initially offers
US regional extracts; worldwide manual sources remain listed in the routing guide.

**Deployment:** rebuild/recreate `data_download` and deploy the updated
`start_library.yml` to `/root/start_library.yml` as well. The
`localhost/library_maps-graphhopper:11` image must be installed. The downloader
container alone cannot activate a region; standalone Compose users should follow
the manual routing setup guide. No Podman socket or privileged mode is added.

## Build and run on the Raspberry Pi

Run from this directory. Use the same rootful Podman image store as the other
Library containers. The default base is `localhost/rasbase_master:latest`.

```sh
sudo podman build -t localhost/data_download:latest -f Containerfile .

# Confirm the USB filesystem is mounted BEFORE creating the container.
mountpoint /Library
findmnt /Library

# This guard refuses to start against an ordinary, unmounted host folder.
mountpoint -q /Library && sudo podman run -d \
  --name data_download --restart unless-stopped \
  -p 0.0.0.0:4826:4286 \
  --mount type=bind,src=/Library,dst=/Library \
  localhost/data_download:latest
```

For a standalone build without `rasbase_master`:

```sh
sudo podman build \
  --build-arg BASE_IMAGE=docker.io/library/debian:trixie-slim \
  -t localhost/data_download:latest -f Containerfile .
```

Python and CA certificates are the only installed packages. There are no
architecture-specific downloads; the base determines ARM64, ARMHF, or AMD64.
Pi hardware testing is still required on your target image and USB filesystem.

Alternatively, with a Podman Compose provider installed:

```sh
mountpoint -q /Library && sudo podman compose up -d --build
```

The container requires `/Library` to be a writable mount point. Inside a
container this confirms the bind mount, so checking that the **host** `/Library`
is the USB mount is also necessary. Mount the USB before container startup and
recreate/restart the container after remounting it. No privileged mode, device
access, or Podman socket is needed. On an SELinux host, shared content may need
the shared `:z` volume label; avoid private `:Z` relabeling of content used by
other containers. Normal Raspberry Pi OS does not use SELinux.

The existing `../build_pods.sh` and `../create_tar_pods.sh` automatically discover
this Containerfile and build/export `data_download.tar`. The Library startup
playbook starts the downloader before the webserver when its image is installed,
after checking the USB mount. Installations without the image skip this service.
The homepage probes the local health endpoint, so **Downloads** remains available
while waiting for internet. Standalone startup and Compose are also supported.

For an existing Pi, load `data_download.tar`, deploy the updated
[`start_library.yml`](../../start_library.yml), and rebuild/recreate the webserver
with its updated configuration. Recreate any older downloader container with
`4826:4286` port publication; restarting a container retains its old port mapping.
The commands above show the standalone mapping. On the next Library startup,
the playbook recreates the named downloader with the correct mapping.

## Using the page

The **Library USB drive** capacity panel has a light-blue background. Selected
tabs and upload categories use a gold (`#f3b41e`) background with dark text and
a stronger border. Selected download rows have a brighter purple background
and a gold marker on the left.

1. Give the **Pi** internet access, then open `http://<pi-ip>:4826`.
2. Check the drive capacity and free space. Each source reports its own status;
   Survivor Library takes longer because every category page must be checked.
3. Pick **OpenStreetMap tiles**, **StreetZim maps**, **Routing**, **ZIM Library**,
   or **Survivor Library**. Search and select files (up to 100 per request).
   ZIM Library initially shows English collections and the latest date for each variant;
   uncheck **Latest editions only** to see older snapshots.
4. Press **Download selected**. The queue shows download and extraction progress,
   errors, cancellation, and retry controls. Closing the browser is fine.
5. Use **Refresh sources** to retry unreachable sources or retrieve new listings.
6. For routing files, select **Use after restart** in the Routing tab after the
   download is complete. The choice is saved on the USB drive.
7. After the queue finishes with successful downloads, a popup reminds you to
   **restart the Library** so the new files become available. Choose **Restart
   Library** for a graceful automatic reboot, or **I'll restart later**. Keep power
   connected. Older installations need the [host restart handler](docs/RESTART.md)
   before the button is enabled; otherwise use the Library's Shutdown option,
   wait for shutdown to finish, then start it again.
   The reminder waits until uploads, downloads, and extraction are idle, and
   appears once per completed batch while the page is open. **I'll restart
   later** dismisses the reminder without restarting.

Downloads run one at a time with 1 MiB streaming buffers. Catalog discovery uses
at most four workers per multi-page source. Files are saved on the Pi's mounted
drive, not the browser's computer. The UI has no login; use it on your trusted
Library LAN, as other clients on that LAN can manage this shared queue.

### Upload your own files

Select **Upload files** in the source tabs.
Choose a destination, then select one file, multiple files, or a folder:

| Choice | Destination |
| --- | --- |
| Music files | `/Library/music` |
| Data files | `/Library/library` |
| Ebooks | `/Library/calibre/put_new_books_here` |

Press **Upload selected** and keep the page open until it finishes. Internet
access is not needed. Files upload one at a time with transfer progress and a
saving/extracting status. Folder uploads preserve the selected folder's name
and subfolders; browsers do not include empty folders from the device.

Files ending in `.zip` (case insensitive) are extracted beside where the ZIP
would have been saved, preserving archive paths and all file types, then the
uploaded ZIP is removed. For example, uploading `album.zip` to Music with an
`Artist/song.mp3` member creates `/Library/music/Artist/song.mp3`. EPUB files
remain intact. Archives inside an uploaded ZIP are kept as files, not recursively
extracted. Encrypted archives, unsafe paths, and symlinks are rejected.

Existing files are never intentionally overwritten. A conflict stops the batch;
files completed earlier remain saved. Select the remaining files to retry.
Each upload is staged before publication and cleaned up on normal failures.
Allow free space for the upload, expanded ZIP contents, and an additional copy
of the largest file while publishing, plus the normal reserve. A hard shutdown
can leave partial content or `.data_download/uploads/upload-*` staging folders.
Automatic restart is blocked while an upload is running.

After music uploads, a popup explains how to make the files appear in **Music
library (LMS)**: **Gear icon on the right → Scanner → Scan Now → Albums**, then
refresh the browser. For **Music → iPod-style player**, use **Rescan music folder**.
After data or ebook uploads, the page offers **Restart Library** or
**I'll restart later**, once uploads and downloads have finished. If a batch
stops with an error after saving some files, the reminder still applies to those
saved files; a batch with no successful uploads does not show a reminder.

### Deleting files

The fastest way to delete files is to **power down the Library, insert its USB
stick into another computer, and delete the files there**. Finish active
transfers, use **Shutdown** from the home page, wait for **OK to power off**,
and disconnect power before removing the drive. On the other computer, use its
file manager to delete unwanted content. Safely eject the USB stick, return it
to the powered-off Library, and start the Library again.

On the Pi, the USB drive is mounted at `/Library`; on another computer, open
the drive itself to find `music`, `library`, `calibre`, and the other content
folders. Keep application databases and configuration needed by the content
you retain. Refresh or rescan readers if they still list removed files.

The downloader has no file/folder deletion interface yet. That feature and
satellite imagery downloads are tracked in the repository's [TODO.md](../../../../TODO.md).

### Space and integrity

- Capacity comes from the filesystem mounted at `/Library`, not the image layer.
  By default **256 MiB stays free**. Exact known sizes are checked before download;
  free space is checked continuously while writing. Each queued file is checked
  again when its turn starts. Other programs can consume space in the meantime.
- Survivor ZIP sizes are shown as unknown until the server reports a byte count.
  The **Fits available space** filter hides unknown-size archives. Extraction
  checks the ZIP's expanded PDF sizes against the remaining space, while the
  compressed ZIP is still on disk. If space runs out, no final category is published.
- Routing downloads check the OSM PBF header, byte count, and upstream MD5. A
  local SHA-256 receipt is saved and checked again before startup activation.
  MD5 detects transfer mismatches; it is not a signature or full OSM semantic validation.
- Map downloads check the LFS SHA-256, byte count, and PMTiles header. Kiwix ZIM downloads
  check the exact Metalink byte count, SHA-256, and ZIM header. Legacy ZIM URLs
  outside Kiwix's download hosts retain their size/header checks. PDFs are
  checked against the ZIP CRC while extracting. ZIP paths, symlinks, duplicates,
  and directory traversal are checked before extraction.
- Work files live in `/Library/.data_download/`. Completed files/categories are
  moved into their final location after validation, so consumers do not see
  partially downloaded files or half-extracted categories.
- Interrupted downloads retain their `.part` file. Retry resumes when the server
  supplies an ETag or Last-Modified validator and honors Range/If-Range; otherwise
  it restarts the download. Cancel can take up to the 30-second network timeout.
- The catalog is cached across restarts, loaded after the startup internet check
  succeeds, and retained when individual sources are unavailable.
  The queue/history is held in memory; after restarting the container, select the
  same file again to retry its partial download. Jobs do not resume automatically.
  An abrupt stop during extraction can leave an `extract-*` staging folder; with
  the container stopped, these folders and unneeded `.part`/`.json` pairs may be
  removed from `.data_download/` to reclaim space. Keep `catalog.json` for cached listings.

### Making downloaded content visible

The downloader saves content; existing readers may need their own refresh:

- **Maps → OpenStreetMap:** reload the existing viewer page to rescan its PMTiles directory.
  Current `library_maps` images bundle the standard fonts and sprites and copy
  missing files onto the maps volume at startup; this downloader saves PMTiles
  only. Rebuild/recreate older viewer containers to get
  [automatic asset setup](../library_maps/README.md#automatic-font-and-sprite-setup).
  In particular, fonts and sprites belong inside `/Library/maps/basemaps-assets/`,
  not directly under `/Library/maps/`. A map can appear in the dropdown while
  its required assets return 404. See the
  [blank-map repair instructions](../library_maps/README.md#map-appears-in-the-dropdown-but-the-display-is-blank).
- **Maps → StreetZim:** restart the Library or run `sudo podman restart street_zim`
  to rebuild its private catalog, then choose **Open map library**. This also
  briefly interrupts the shared GPS feed on integrated installations.
- **Wiki:** register new ZIM files using the existing Wiki workflow, for example
  `sudo podman exec wiki kiwix-manage /wiki/wiki.xml add /wiki/<downloaded-file>.zim`,
  then restart `wiki` to reload its index. See [Wiki README](../wiki/README.md).
- **PDF library:** rerun `sudo podman exec webserver python3 /root/library.py`
  (or restart `webserver`) to detect the changed file count and regenerate its
  indexes. See [Webserver README](../webserver/README.md).

## Configuration and troubleshooting

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `LIBRARY_ROOT` | `/Library` | Root used for storage/capacity checks |
| `PORT` | `4286` | Listening port; if changed, also update publication and healthcheck |
| `REQUIRE_MOUNT` | `1` | Refuse downloads unless storage is a mount point |
| `MIN_FREE_BYTES` | `268435456` | Free-space reserve in bytes |

```sh
sudo podman logs -f data_download
sudo podman port data_download
curl http://127.0.0.1:4826/api/health
```

Health checks confirm the web server is running; drive readiness and source
availability appear in the UI and `/api/state`. DNS/TLS failures, GitHub API
rate limits, source layout changes, and unavailable LFS objects are surfaced as
source/job errors. Correct the Pi clock if HTTPS certificate checks fail.

For a local test directory, outside Podman:

```sh
mkdir -p /tmp/library-download-test
LIBRARY_ROOT=/tmp/library-download-test REQUIRE_MOUNT=0 python3 app.py
```

Use the mount-check override only for deliberate development directories.

## Troubleshooting

### If the container runs but the browser gets an empty reply

On the Pi, check `journalctl -u start_library.service -b` for systemd killing
`conmon` after the startup playbook finishes. The old `Type=simple` unit could
tear down the containers' log monitors when Ansible exited, leaving the
downloader's stderr pipe broken. HTTP access logging then aborted responses.

The corrected [`start_library.service`](../../start_library.service) uses
`Type=oneshot`, `RemainAfterExit=yes`, and `TimeoutStartSec=0`. Install it at
`/etc/systemd/system/start_library.service` and run `sudo systemctl daemon-reload`.
Recreate the downloader from the updated image to restore its log monitor. The
Python handler also tolerates failed access-log writes. Reloading the unit alone
does not repair an already damaged container, and restarting the whole startup
service reruns appliance setup; a full setup rerun is unnecessary for this repair.

Confirm recovery with `curl -f http://10.1.1.1:4826/api/health` and the main page.

## Tests

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
node --check static/app.js
```

Tests use temporary directories, small in-memory responses/ZIPs, and a localhost
HTTP server. They require no external network and do not touch `/Library`.
See the [testing guide](docs/TESTING.md) for details and checks on the target Pi.
