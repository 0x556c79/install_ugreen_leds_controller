# Ugreen LED Controller Installer

Small, single-file Bash installer for the [ugreen_leds_controller](https://github.com/miskcoo/ugreen_leds_controller) project. It installs the kernel module, the upstream helper scripts and their systemd units, and enables the services.

## Quick install

**Always validate what the script does before running**</br>

Run the following command to install:</br>

```bash
curl -sf https://raw.githubusercontent.com/0x556c79/install_ugreen_leds_controller/main/install_ugreen_leds_controller.sh -o install_ugreen_leds_controller.sh ; sudo bash install_ugreen_leds_controller.sh
```

The installer asks where to store its files. That folder must be under `/mnt/`, see [Storage Location Requirements](#important-storage-location-requirements).

## Compatibility

> [!NOTE]
> This checklist combines the [upstream project's compatibility status](https://github.com/miskcoo/ugreen_leds_controller) with TrueNAS SCALE reports from this installer repository.
>
> - [x] **means upstream lists the model as tested and working.**
> - [ ] **means upstream has not confirmed the model as tested and working. It does not necessarily mean the model is incompatible; installer-only reports are identified explicitly.**
> ---
> - [x] UGREEN DX4600 Pro
> - [ ] UGREEN DX4600+ — Reported working with TrueNAS SCALE 25.04.2.6 in [this repository's #20](https://github.com/0x556c79/install_ugreen_leds_controller/issues/20).
> - [x] UGREEN DX4700+
> - [x] UGREEN DXP2800 ([upstream #19](https://github.com/miskcoo/ugreen_leds_controller/issues/19); [installer PR #12](https://github.com/0x556c79/install_ugreen_leds_controller/pull/12))
> - [ ] UGREEN DXP2800 GT
> - [ ] UGREEN DXP3800 Plus — Reported working with TrueNAS SCALE 25.10.3 in [this repository's #18](https://github.com/0x556c79/install_ugreen_leds_controller/issues/18).
> - [ ] UGREEN DXP4700 — Reported working with TrueNAS SCALE 25.10.4 in [this repository's PR #25](https://github.com/0x556c79/install_ugreen_leds_controller/pull/25).
> - [x] UGREEN DXP4800 ([upstream #41](https://github.com/miskcoo/ugreen_leds_controller/issues/41); [installer report #6](https://github.com/0x556c79/install_ugreen_leds_controller/issues/6))
> - [x] UGREEN DXP4800 Plus ([upstream Gist](https://gist.github.com/Kerryliu/c380bb6b3b69be5671105fc23e19b7e8))
> - [ ] UGREEN DXP4800 Pro — Reported working in [this repository's #24](https://github.com/0x556c79/install_ugreen_leds_controller/issues/24) and with TrueNAS SCALE 25.10.4 in [#29](https://github.com/0x556c79/install_ugreen_leds_controller/issues/29), but not tested or confirmed upstream; [#27](https://github.com/0x556c79/install_ugreen_leds_controller/issues/27) reports it not working on TrueNAS SCALE 25.10.4.
> - [ ] UGREEN DXP4800 GT (**Experimental upstream only**, available in [v0.4-beta](https://github.com/miskcoo/ugreen_leds_controller/releases/tag/v0.4-beta), [upstream PR #100](https://github.com/miskcoo/ugreen_leds_controller/pull/100)). This installer has no dedicated or automatically selected DXP4800 GT profile yet.
> - [x] UGREEN DXP6800 Pro ([upstream #7](https://github.com/miskcoo/ugreen_leds_controller/issues/7); [installer report #17](https://github.com/0x556c79/install_ugreen_leds_controller/issues/17))
> - [x] UGREEN DXP8800 Plus ([upstream #1](https://github.com/miskcoo/ugreen_leds_controller/issues/1), [supporting repository](https://github.com/meyergru/ugreen_dxp8800_leds_controller)); developed and tested with this installer on this model.
> - [ ] UGREEN DXP480T Plus ([upstream #6 comment](https://github.com/miskcoo/ugreen_leds_controller/issues/6#issuecomment-2156807225))
> - [ ] UGREEN iDX6011 Pro (**Experimental upstream beta**, automatically selects upstream [v0.4-beta](https://github.com/miskcoo/ugreen_leds_controller/releases/tag/v0.4-beta)). Tested working with this installer on TrueNAS SCALE 25.10.8, including LED positions, disk and network activity and a reboot, in [#23](https://github.com/0x556c79/install_ugreen_leds_controller/issues/23).
> - [ ] UGREEN iDX6011 (**Manual beta test candidate** via `--controller-source idx6011`; the report in [#23](https://github.com/0x556c79/install_ugreen_leds_controller/issues/23#issuecomment-5848438206) tested the old fork, not this beta).

If upstream confirms another model as working and you have tested this installer on it, feel free to open an issue or pull request here!

### Installing a module you built

When upstream has no binary for your release, build the driver for the kernel
printed by `uname -r` using the [upstream TrueNAS build instructions](https://github.com/miskcoo/ugreen_leds_controller/blob/dd4847b55ca72f07f0a5fb1c8fb6861bcd90f564/build-scripts/truenas/README.md).
Use the controller source for your hardware (`v0.4-beta` for the iDX beta profile).
Import the resulting trusted file once:

```bash
sudo bash install_ugreen_leds_controller.sh --module-file "/path/to/led-ugreen.ko"
```

The installer validates the driver name, kernel release, and required beta parameters.
A first installation still needs the controller scripts. After a successful load,
the Init Script uses the persistent copy on subsequent boots with the same kernel
and controller profile. You can remove the original file. If the kernel or profile
changes, the installer looks for a prebuilt module again. To replace an import,
run the same command with the new file. Use `--dry-run` to validate and preview.

### TrueNAS 27

TrueNAS 27 uses annual version numbers (`27.0`, `27.0.0`) and publishes its
modules under `TrueNAS-27/<version>/` in the stable
[`gh-actions` build tree](https://github.com/miskcoo/ugreen_leds_controller/tree/gh-actions/build-scripts/truenas/build)
instead of a codename directory. The installer resolves that layout
automatically and treats `27.0` and `27.0.0` as the same release.
No 27 hardware reports exist yet; the model checklist above is unchanged.

Details, verification and troubleshooting: [docs/truenas-27.md](docs/truenas-27.md).

### iDX6011 / iDX6011 Pro upstream beta test

The `idx6011` profile uses official upstream `v0.4-beta`, pinned to
`c830a2293cf5c67c58e5a98ca339b089b2b13fc3`. For a new install, `auto` selects it
**only for exact DMI `iDX6011 Pro`**. An `iDX6011` test must explicitly use
`--controller-source idx6011`, including in the TrueNAS Post Init command.
An `iDX6011` or `iDX6012` install already on this profile stays on it, because
the stable module cannot drive that hardware. Other models retain their existing stable-profile selection.

| Exact DMI | Upstream beta probe arguments | Automatic beta selection |
| --- | --- | --- |
| `iDX6011` | `write_protocol=smbus-block`; LED counts left unspecified | Only when already on this profile |
| `iDX6011 Pro` | `write_protocol=smbus-block num_netdev_leds=2 num_disk_leds=6` | Yes |

Unspecified count parameters may read `-1` in sysfs. They select the driver's
current default layout; they do **not** establish the device's physical LED
mapping. Treat the two models separately until hardware evidence establishes
otherwise. Upstream also recognizes `iDX6012` internally, but this project has
no evidence of a shipping/tested device under that name and does not claim
hardware support for it.

The module comes from upstream's [tagged artifact tree](https://github.com/miskcoo/ugreen_leds_controller/tree/f7f3766146637858e557b1c5c8dbd1e6e0f7d9b7/build-scripts/truenas/build/tags/v0.4-beta),
pinned to artifact commit `f7f3766146637858e557b1c5c8dbd1e6e0f7d9b7`. That tree
supports exact versions 25.04.0-25.04.2.6 (there is no 25.04.2.2 artifact) and
25.10.0-25.10.8. Additional releases require a compatible local import or
an updated upstream artifact pin.
This profile requires an exact TrueNAS-version artifact and matching running
kernel; it never falls back to an older version, stable module, or old fork.
The 25.10.5 beta artifact has been checked against kernel
`6.12.95-production+truenas` and the upstream tagged build log.

On TrueNAS 27 the installer retains the selected controller profile. The pinned
27.0.0 beta build is documented in [TrueNAS 27](docs/truenas-27.md).

For exact `iDX6011` only, the installed beta disk monitor uses the reported
bay order `ata3 ata4 ata5 ata6 ata1 ata2`. This changes the ATA table only.
It does not rename LEDs, change HCTL/serial mappings, or apply the non-Pro
ordering to Pro hardware. The old `network_stat2` disk-bay workaround must
be removed from the beta test's Post Init command.

Use the [two-stage tester guide](docs/idx6011-hardware-test.md):

1. `--idx-test collect` writes a hardware report without changing the LED installation.
2. `--idx-test install` backs up installer-owned files and configuration, installs
   a fresh beta, checks the module and services, and writes a feedback report.

The test mode discovers the existing persistent directory from the installed
service. Use `--persist-dir` if it cannot locate the installation. Collection
also works before installation and saves its report under `/tmp` in that case.
The installation stage is limited to exact DMI `iDX6011` and `iDX6011 Pro`.

During the installation test, legacy network LED/interface overrides are cleared
from the backed-up test configuration; unrelated options are preserved. The
non-Pro test uses ATA mapping. Both script and module sources are refreshed.
The test explicitly loads the cached beta image before checking its parameters
and services, so a cache marker alone cannot produce a success result.

The console prints success or failure, the `feedback.md` path, and a recovery
command. The tester adds the commercial model and observed power, disk and LAN
LED behavior to the report and posts it in issue #23. Physical LED mapping is
not verified automatically. The automatic recovery script restores the saved
files, module and service states without rerunning the old installer.

> [!WARNING]
> This is a current-boot hardware test. It does not reboot or edit TrueNAS
> Init/Shutdown entries; an existing entry can reapply an older profile or
> workaround at the next boot. Reboot acceptance is a separate check.

## TrueNAS Scale Read-Only Filesystem Support

**NEW**: The installer now supports TrueNAS Scale systems with read-only root filesystems (common when Nvidia drivers are installed).

### Key Features

- ✅ **Persistent Storage**: Stores kernel module and scripts on a writable ZFS pool location
- ✅ **Version Tracking**: Only downloads kernel modules when the TrueNAS version or controller source changes
- ✅ **Smart Reuse**: Reuses existing files on subsequent boots (no re-download)
- ✅ **Auto-Recovery**: Survives TrueNAS updates when configured as Init Script
- ✅ **Config Preservation**: Your settings survive reboots and updates in the persistent `ugreen-leds.conf`; only `--force` resets them

### Installation Options

#### Important: Storage Location Requirements

⚠️ **The persistent directory MUST be under `/mnt/`** (on a ZFS pool) to survive reboots and TrueNAS updates. The script itself may run from anywhere; it refuses any other storage location before changing anything.

Spaces and non-ASCII characters are fine in this path. Quotes, backslashes, control characters and `&`, `|`, `%`, `$` or a backtick are refused.

#### Automatic Detection

`--persist-dir` and `--pool-path` always win. Otherwise the script detects the persistent directory location, and this detection takes priority over `--use-current-dir`:

1. **Script in `leds_controller/` directory**: If the script is already located in a folder named `leds_controller`, this folder is used as the persistent directory.

   ```bash
   # Example: Script is at /mnt/tank/apps/leds_controller/install_ugreen_leds_controller.sh
   cd /mnt/tank/apps/leds_controller
   sudo bash install_ugreen_leds_controller.sh --yes
   ```

2. **Existing `leds_controller/` at same level**: If a `leds_controller` directory exists at the same level as the script, it will be reused.

   ```bash
   # Example: Script is at /mnt/tank/apps/install_ugreen_leds_controller.sh
   # and /mnt/tank/apps/leds_controller/ already exists
   cd /mnt/tank/apps
   sudo bash install_ugreen_leds_controller.sh --yes
   ```

3. **New installation**: If neither condition above is met, the script asks where to create `leds_controller/`. With `--yes` it uses the script's own folder, which must then be under `/mnt/`.

#### Manual Installation Options

#### Option 1: Interactive (Recommended for first-time setup)

```bash
cd /mnt/<POOL>/<DATASET>/<FOLDER>
sudo bash install_ugreen_leds_controller.sh
```

The installer will prompt you to choose a persistent storage location.

#### Option 2: Use Current Directory

```bash
cd /mnt/<POOL>/<DATASET>/<FOLDER>
sudo bash install_ugreen_leds_controller.sh --use-current-dir
```

Creates `leds_controller/` in your current directory.

#### Option 3: Specify Pool Path

```bash
sudo bash install_ugreen_leds_controller.sh --pool-path <POOL>/<DATASET>/<FOLDER>
```

Example: `--pool-path tank/apps/ugreen`

#### Option 4: Explicit Persistent Directory

```bash
sudo bash install_ugreen_leds_controller.sh --persist-dir /mnt/<POOL>/<PATH>/leds_controller
```

### TrueNAS UI Integration (Automatic Startup)

To ensure LED controller starts after every reboot:

1. **Copy the installer to the persistent directory** (if not already there):

   ```bash
   cp install_ugreen_leds_controller.sh /mnt/<POOL>/<PATH>/leds_controller/
   ```

2. Navigate to **System Settings → Advanced → Init/Shutdown Scripts**
3. Click **Add**
4. Configure:
   - **Description**: `UGREEN LED Controller`
   - **Type**: `Command`
   - **Command**: `/bin/bash /mnt/<POOL>/<PATH>/leds_controller/install_ugreen_leds_controller.sh --yes` (quote the path if it contains spaces). A storage folder with another name also needs `--persist-dir`, and an install pinned with `-v` keeps that pin until you remove it after a TrueNAS update; the installer prints the exact command to use
   - **When**: `Post Init`
   - **Enabled**: ✓ (checked)
   - **Timeout**: `60` seconds (normal boots are quick and need no network, but the first boot after a TrueNAS update downloads a driver and refreshes the upstream scripts)
5. Click **Save**

**Why this works:**

- The script detects it's running from inside the `leds_controller/` directory
- It uses that directory as the persistent storage location
- The `--yes` flag enables non-interactive mode for automated execution
- Version tracking ensures fast subsequent boots (~3-5 seconds, no network needed)

### Persistent Directory Structure

The installer creates the following structure:

```
/mnt/<POOL>/<PATH>/leds_controller/
├── .installer-source                           # Helper-script source marker
├── .module-source                              # Kernel-module source marker
├── .version                                    # TrueNAS version tracker
├── led-ugreen.ko                               # Kernel module
├── led-ugreen.ko.previous                      # Old module, only while a replacement is being loaded
├── install_ugreen_leds_controller.sh          # Installer copy for reuse
├── ugreen-leds.conf                            # Persistent configuration
├── ugreen_leds_controller/                     # Kept upstream clone, so boots work offline
└── scripts/                                    # Installed scripts
    ├── ugreen-diskiomon
    ├── ugreen-netdevmon
    ├── ugreen-netdevmon-multi
    ├── ugreen-probe-leds
    └── ugreen-power-led

/etc/ugreen-leds.conf                          # Working copy, replaced from ugreen-leds.conf on each run
```

### Configuration Priority

The installer automatically handles configuration in the following priority order:

1. **Existing persistent config**: Uses `${PERSIST_DIR}/ugreen-leds.conf` if it exists
2. **Existing system config**: Migrates `/etc/ugreen-leds.conf` to persistent directory (preserves your settings)
3. **Template config**: Uses repository template for new installations

`--force` skips the first two and resets both copies to the template.

**Migration Note**: If you have an existing `/etc/ugreen-leds.conf` from a standard installation, it will be automatically detected and copied to your persistent directory on first run, preserving all your custom settings.

### Command-Line Options

```
Options:
  -h, --help            Print help message
  -v <version>          Use specific TrueNAS version (e.g., 25.10.8 or 27.0.0)
                        TrueNAS 27+ is annual: 27.0 and 27.0.0 are equivalent

  --module-file <path>  Import a trusted kernel module for this kernel and profile
  --persist-dir <path>  Specify custom persistent storage directory (must be under /mnt/)
  --use-current-dir     Use current working directory for leds_controller/ folder (must be under /mnt/)
  --pool-path <path>    Specify ZFS pool path under /mnt/
  --http-proxy <url>    Reach GitHub through an HTTP(S) proxy
                        (http://host:port, or host:port for http://)
  --socks5-proxy <url>  Reach GitHub through a SOCKS5 proxy
                        (socks5h://host:port recommended; a bare host:port
                        becomes socks5h:// so the proxy resolves DNS)
  --controller-source <auto|upstream|idx6011>
                        Select controller source profile (default: auto)
                        auto: stable gh-actions modules, except exact
                        iDX6011 Pro and existing iDX beta installs
                        upstream: force stable upstream gh-actions modules
                        idx6011: force experimental upstream v0.4-beta

  --idx-test <collect|install>
                        Collect hardware feedback or run a backed-up beta test
                        Combines only with --persist-dir, --http-proxy,
                        --socks5-proxy, --dry-run and --yes
  --uninstall           Fully uninstall: stop services, unload modules, remove installer files
                        Other files in the storage folder stay
  --dry-run             Show actions without making changes
  --yes                 Non-interactive mode (skip all prompts)
  --force               Re-clone the upstream scripts and replace the LED configuration with the template
```

### Proxy Support

On a network where GitHub is only reachable through a proxy, pass it on the
command line:

```bash
sudo bash install_ugreen_leds_controller.sh --http-proxy 127.0.0.1:7890
sudo bash install_ugreen_leds_controller.sh --socks5-proxy 127.0.0.1:1080
```

Both flags apply to every GitHub request and to `git clone`, accept optional
credentials, and stop before any network access when malformed or mixed. A bare
`host:port` becomes `http://` or `socks5h://` (remote DNS). The printed Post Init
command includes only credential-free proxy URLs. `--idx-test install` passes
the configured proxy to its child. Without a flag, curl/git still honor
`https_proxy`/`ALL_PROXY` unless `sudo` drops them.

Details, security notes, verification and troubleshooting: [docs/proxy.md](docs/proxy.md).

### Uninstalling

To preview the uninstall (no changes made):

```bash
sudo bash install_ugreen_leds_controller.sh --uninstall --dry-run
```

To fully uninstall:

```bash
sudo bash install_ugreen_leds_controller.sh --uninstall
```

For non-interactive uninstall (skips confirmation prompts):

```bash
sudo bash install_ugreen_leds_controller.sh --uninstall --yes
```

The uninstaller reverses all installation steps: stops services, removes service files, unloads kernel modules, and removes configs and scripts. No internet access is required.

In the persistent directory it deletes only the files the installer created. Anything else stays, and the folder itself is removed only if nothing else is in it. A folder with no `.installer-source` or `.module-source` marker, no `.version` beside `led-ugreen.ko` (v2.0.x) and no installed service pointing at it is left alone, and an install refuses to replace an `ugreen_leds_controller` folder there unless you pass `--force`. If such a folder is named while the installed service points at another one, `--uninstall` stops before removing anything and names the right folder. It finds the folder from the installed service; if it reports that no folder was found, rerun with `--persist-dir <path>`. If a file cannot be removed, the uninstaller finishes the remaining cleanup and lists what was left.

### How It Works

1. **First Run**: Downloads kernel module, clones the upstream scripts, installs them, copies installer
2. **Subsequent Runs**: Checks version tracker, reuses existing files if version matches; a normal boot makes no network calls
3. **Version Change**: Automatically downloads new kernel module and refreshes the upstream scripts when TrueNAS updates (on 27 from `TrueNAS-27/<version>/`)
4. **Read-Only Detection**: Automatically adapts to read-only `/usr` filesystem and restores it when finished

GitHub is needed whenever the module is re-downloaded, plus on a source change, `--force` or a missing clone, not at every boot. A failed clone only warns when no module re-download or `--force` needs it and the helper scripts and the `ugreen-diskiomon` unit are installed; otherwise the run stops. If the driver cannot be loaded, the run puts the previous module and services back and fails with a non-zero exit code instead of reporting success.

### Troubleshooting

**Check service status:**

```bash
systemctl status ugreen-diskiomon.service
systemctl status ugreen-probe-leds.service
systemctl status ugreen-netdevmon-multi.service
```

**View installer logs:**

```bash
ls -lh /mnt/<POOL>/<PATH>/leds_controller/
cat /mnt/<POOL>/<PATH>/leds_controller/.version
cat /mnt/<POOL>/<PATH>/leds_controller/.module-source
cat /mnt/<POOL>/<PATH>/leds_controller/.installer-source
```

**Kernel mismatch after a TrueNAS update**

If the exact stable build is missing, the installer tries an earlier release
in the same series. It checks the kernel release in the downloaded module's
`vermagic` against `uname -r` before replacing the cached driver. If they differ,
rerun the usual Init Script command once upstream publishes the matching build.
You can also import a trusted build for the running kernel with `--module-file`.
There is no need to delete `.version` after a rejected download.

**Force module re-download:**

```bash
rm /mnt/<POOL>/<PATH>/leds_controller/.version
/mnt/<POOL>/<PATH>/leds_controller/install_ugreen_leds_controller.sh --yes
```

**Downloads fail behind a proxy:** the error names the proxy in use; test it
with `curl -x <proxy> -I <module URL>` and rerun with the flag.
See [docs/proxy.md](docs/proxy.md#troubleshooting).

**Verify module is loaded:**

```bash
lsmod | grep led_ugreen
cat /sys/module/led_ugreen/parameters/write_protocol
cat /sys/module/led_ugreen/parameters/num_netdev_leds
cat /sys/module/led_ugreen/parameters/num_disk_leds
```

**Check persistent directory paths in services:**

```bash
grep ExecStart /etc/systemd/system/ugreen-*.service
```

### Migration from Standard Installation

If you have existing installation in system directories:

1. Run the adapted installer with your preferred persistent directory option
2. The script will automatically migrate your `/etc/ugreen-leds.conf` to the persistent directory
3. Service files are updated to reference the new persistent directory paths
4. The installer no longer writes to `/usr/bin`. Copies from an older install stay there unused until `--uninstall` removes them

**Your configuration is preserved**: The installer detects existing `/etc/ugreen-leds.conf` and copies it to the persistent directory automatically.

## Additional Notes

- Full usage, configuration details, and troubleshooting: [project Wiki](https://github.com/0x556c79/install_ugreen_leds_controller/wiki)
- Use `--dry-run` to preview actions without changing the system
- Make configuration changes in the persistent `ugreen-leds.conf`: each run copies it over `/etc/ugreen-leds.conf`

## Disclaimer

Use at your own risk. The author is not responsible for any damage caused by running this script.

## Star History

<a href="https://star-history.dera.page/0x556c79/install_ugreen_leds_controller">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://star-history.dera.page/svg?repos=0x556c79/install_ugreen_leds_controller&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://star-history.dera.page/svg?repos=0x556c79/install_ugreen_leds_controller&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://star-history.dera.page/svg?repos=0x556c79/install_ugreen_leds_controller&type=date&legend=top-left" />
 </picture>
</a>

## License

AGPL-3.0-or-later -- see [LICENSE](LICENSE)
