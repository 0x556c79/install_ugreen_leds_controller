# TrueNAS 27 support

TrueNAS 27 changed how releases are named and where upstream publishes the
prebuilt kernel module. The installer handles the new layout; this page explains
what it does and how to check it before changing a working system.

## What changed in TrueNAS 27

- Releases follow an annual scheme instead of fish-themed codenames: `27.0`
  and `27.0.0` replace names like `25.10 Goldeye`.
- Upstream publishes the module under a matching directory,
  `build-scripts/truenas/build/TrueNAS-27/<version>/led-ugreen.ko`, in the
  stable [`gh-actions` build tree](https://github.com/miskcoo/ugreen_leds_controller/tree/gh-actions/build-scripts/truenas/build).
- The 27.0.0 artifact is built against the 6.18 kernel line, so it only works
  with a matching running kernel.

The build tree therefore mixes two naming styles:

```
build-scripts/truenas/build/
├── TrueNAS-27/27.0.0/led-ugreen.ko          # annual scheme (27+)
├── TrueNAS-SCALE-Goldeye/25.10.8/...        # fish codenames (<= 25.10)
└── TrueNAS-SCALE-Fangtooth/25.04.2.6/...
```

## How the installer resolves the module

1. The TrueNAS version comes from `/etc/version`, or from `-v` when given.
2. The GitHub API lists the build directory, and the installer accepts both
   `TrueNAS-SCALE-<Codename>` and `TrueNAS-<major>` names.
3. It probes `<directory>/<version>/led-ugreen.ko`. For `27.0.0` that is
   `TrueNAS-27/27.0.0/led-ugreen.ko`.
4. `27.0` and `27.0.0` are the same annual release. If `-v 27.0` (or
   `/etc/version`) gives the short form, the installer also tries `27.0.0`,
   and does not print a fallback warning for it.
5. For the stable profile, a missing point release within the `27.0` train falls back to an earlier
   one (for example `27.0.1` → `27.0.0`) only if its kernel release matches. It never
   crosses into `25.10` or another train.
6. If the GitHub API cannot be reached at all, the hardcoded table maps any
   `27.x` version to `TrueNAS-27`, so a cached module still boots offline.

## The beta profile on 27

`auto` selects `v0.4-beta` for exact `iDX6011 Pro` DMI and retains it on
`iDX6011` or `iDX6012` installations already using that profile. The stable
driver lacks the parameters these models need.

The pinned [TrueNAS 27 beta artifact tree](https://github.com/miskcoo/ugreen_leds_controller/tree/c8dfc90b57c335f440dca4384c8b94050cee8390/build-scripts/truenas/build/tags/v0.4-beta/TrueNAS-27) contains `27.0.0`. The beta profile always
requires an exact artifact. If a later release has no prebuilt module, use
`--module-file` with a trusted beta module built for the running kernel.

See [README](../README.md#idx6011--idx6011-pro-upstream-beta-test) for the beta
profile itself.

## Verify before installing

```bash
# 1. The artifact must exist (expect HTTP 200)
curl -I https://raw.githubusercontent.com/miskcoo/ugreen_leds_controller/gh-actions/build-scripts/truenas/build/TrueNAS-27/27.0.0/led-ugreen.ko

# 2. Preview the install (allowed as a normal user)
sudo bash install_ugreen_leds_controller.sh -v 27.0.0 --dry-run --yes \
  --persist-dir /mnt/<pool>/<path>/leds_controller
```

The preview prints the resolved URL:

```
Module URL: https://raw.githubusercontent.com/.../TrueNAS-27/27.0.0/led-ugreen.ko
```

On a real run the markers in the storage folder record the result:
`.version` holds the TrueNAS version and `.module-source` the profile.

## Troubleshooting

**`Unsupported TrueNAS SCALE version: 27.0.0`** — the installer predates this
support and does not know the `TrueNAS-27` directory. Update it.

**`Kernel module not found for TrueNAS 27.0.x`** — the build tree has no
artifact for that exact release (or the API is reachable but the probe
returned 404). Check the
[build tree](https://github.com/miskcoo/ugreen_leds_controller/tree/gh-actions/build-scripts/truenas/build/TrueNAS-27)
for your running release. If its artifact is missing, use `--module-file`
to import a driver built for your running kernel.

**`Network error while checking …`** — a proxy or DNS problem, not a missing
artifact. Behind a proxy, see [Using a proxy](proxy.md).

**`WARNING: Using fallback kernel module`** — the exact version is missing and
the installer checks an earlier build in the same train. If its kernel release
differs from `uname -r`, the installer stops before replacing the cached driver.
Retry when the matching build is available or use `--module-file` with a trusted build.

**Module loads but LEDs do not** — there are no TrueNAS 27 hardware reports
yet. The model checklist in the [README](../README.md#compatibility) is
unchanged, and physical LED mapping still needs a report.

## Post Init

After a successful run the installer prints the command for
**System Settings → Advanced → Init/Shutdown Scripts**, including `-v` when the
run was pinned. A pinned `-v 27.0.0` keeps
that version until you remove it after a TrueNAS update.
