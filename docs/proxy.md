# Using an HTTP or SOCKS5 proxy

The installer reaches GitHub for three things: version discovery, module
resolution/download, and the first clone of the upstream scripts. On a network
where that is only possible through a proxy, pass it on the command line.

## Quick start

```bash
# HTTP/HTTPS proxy (Clash, sing-box, v2ray, ...)
sudo bash install_ugreen_leds_controller.sh --http-proxy 127.0.0.1:7890

# SOCKS5 proxy; a bare host:port means socks5h:// (DNS resolved by the proxy)
sudo bash install_ugreen_leds_controller.sh --socks5-proxy 127.0.0.1:1080

# With authentication
sudo bash install_ugreen_leds_controller.sh --http-proxy http://user:pass@proxy.lan:3128
```

## Accepted URL forms

| Flag | Accepted | Bare `host:port` becomes |
| ---- | -------- | ------------------------ |
| `--http-proxy` | `http://`, `https://` | `http://host:port` |
| `--socks5-proxy` | `socks5://`, `socks5h://` | `socks5h://host:port` |

`socks5h://` resolves hostnames at the proxy, which is what a censored or
split-DNS network usually needs to reach `github.com`. Use `socks5://` only
when the NAS must resolve names itself.

Only one flag may be given, and a malformed or conflicting value stops the run
before any network access.

## What goes through the proxy

- the GitHub API listing of build directories,
- the codename/version probe,
- the `led-ugreen.ko` availability probe and its download,
- `git clone` of the upstream scripts, via
  `git -c http.proxy=… -c https.proxy=…` (git's global config is not changed).

Local steps (remounting, `insmod`, service management) are unaffected. A normal
boot that reuses a cached module and clone makes no network calls, so it needs
no proxy.

## Environment variables

Without a flag, `curl` and `git` keep honoring `https_proxy`/`ALL_PROXY`.
`sudo` normally drops those variables, so the flags are the reliable way from
an interactive shell. The installer does not read or rewrite the environment.

## Persistence and Post Init

The installer uses the supplied proxy for the current run. When the URL has
no credentials, the generated Post Init command also includes it.

```bash
/bin/bash "/mnt/tank/apps/leds_controller/install_ugreen_leds_controller.sh" --yes --socks5-proxy socks5h://127.0.0.1:1080
```

That is the run that downloads a new module after a TrueNAS update. If the
proxy address changes, update the Post Init entry.

`--idx-test install` passes the same proxy to the child installer it starts, so
the beta download follows the same route.

## Security

The installer omits authenticated proxy URLs from logs, feedback reports, and
the printed Post Init command. To use an authenticated proxy at boot, have
your Post Init script set `https_proxy` or `ALL_PROXY` from a file readable only
by root before calling the installer. Passing credentials on the command line
can expose them in shell history and process listings.

## Verify

```bash
# Does the proxy itself reach the module?
curl -x socks5h://127.0.0.1:1080 -I \
  https://raw.githubusercontent.com/miskcoo/ugreen_leds_controller/gh-actions/build-scripts/truenas/build/TrueNAS-27/27.0.0/led-ugreen.ko

# Does the installer use it? (preview, no changes)
sudo bash install_ugreen_leds_controller.sh -v 27.0.0 --dry-run --yes \
  --persist-dir /mnt/<pool>/<path>/leds_controller \
  --socks5-proxy 127.0.0.1:1080
```

The preview identifies the proxy type and prints the resolved
`Module URL:` line, which proves the network path works.

## Troubleshooting

**`Use either --http-proxy or --socks5-proxy, not both.`** — pick one. A chain
of two proxies is not supported.

**`Invalid HTTP proxy …` / `Invalid SOCKS5 proxy …`** — the scheme does not
match the flag. `--http-proxy socks5://…` is rejected on purpose; use
`--socks5-proxy` for SOCKS.

**`Network error while checking <url>` followed by `HTTP proxy in use` or
`SOCKS5 proxy in use`** — the
proxy did not answer or could not reach GitHub. Check it with the `curl -x`
command above, then rerun. A 404 is reported separately as a missing artifact,
so this message always means connectivity.

**`Kernel module download failed.`** — same cause during the download; the
message repeats the proxy hint. The previously cached module is left untouched.

**Proxy works for `curl` but not for the installer** — make sure the flag is on
the same command (including the Post Init entry) and that `sudo` is not hiding
it behind an alias.
