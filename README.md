# 2b2tpeTools

**Recon and position-tracking toolkit for `2b2tpe.org` / Infinite Games Network.**
Single file, terminal native, probe-based. Nothing is simulated; anything that cannot be obtained for real is labelled as such.

`v1.5` · Python `3.10+` · Linux / macOS / Termux · MIT-ish, see *Credits*

---

## What it is

2b2tpeTools is an interactive shell for looking at one specific Bedrock server network from the outside: two known nodes, their aliases, the infrastructure around them, and the players on them.

It does four things:

- **Bedrock recon** — raw RakNet pings, MOTD with Cyrillic homoglyph normalization, `server_id` extraction, dynamic-slot detection, alias-to-node resolution.
- **Infrastructure recon** — DNS, RDAP, Certificate Transparency, TLS, whois, IP geolocation, InternetDB, TCP scanning, banner grabs, HTTP, Wayback.
- **Session + coordlog** — a persistent Bedrock session, `PlayerList` tracking, and a position database fed from live packets, a staff inventory viewer, or cache.
- **Local tooling** — a virtual filesystem over the network map, JSON/base64/hash/UUID helpers, macros, and an append-only JSONL position DB.

Everything runs from one prompt. There is no config file to edit and no daemon.

---

## Features

| Area | What you get |
|---|---|
| RakNet | MOTD, protocol, version, `server_id`, online/max, world, RTT |
| Anomaly detection | Cyrillic homoglyphs, `max == online + 1` dynamic slots, `server_id` changes across restarts |
| Aliases | 12 known aliases mapped to two nodes, grouped by `server_id` |
| Java bridge | SLP against `:25565` that flags the fake responder (empty `version.name`, empty sample) |
| Session | Persistent connection, `PlayerList` with XUID + entity id, `MovePlayer` position tracking |
| Coordlog | `LIVE` → `VIEWER` → `CACHE` chain with explicit confidence per record |
| Intel | DNS incl. DNSSEC/SPF/DMARC verdicts, RDAP, crt.sh, TLS SANs, InternetDB, geo, whois |
| Virtual FS | `/net`, `/data`, `/cache`, `/logs`, `/meta` with list / show / json |
| Utilities | `json`, `b64`, `hex`, `hash`, `uuid`, `ts`, `macro`, `repeat`, `export` |
| Storage | JSONL position DB with `compact` and `reset`, size-capped, all local |

---

## Requirements

- Python **3.10 or newer** (3.10+ is a hard requirement of the session backend)
- `colorama`, `dnspython`, `bedrockpy`
- `websockets` **below 12** — `bedrockpy` 1.0.1 pins `>=11.0.2,<12.0.0`
- A terminal that does UTF-8 and ANSI colour

`whois` and `dig` are used if present, but the tool has fallbacks for both.

---

## Install

### Recommended: `setup.sh`

```bash
chmod +x setup.sh
./setup.sh
```

The script installs only the four real dependencies, verifies each one with an actual import, logs every command to `~/.2b2tpeTools/logs/setup.log`, and only prints success if every check passes. It exits `1` on any failure.

Handles PEP 668 (`--break-system-packages`), read-only system Pythons (`--user`), missing pip (`ensurepip`) and Termux (`pkg`).

### Manual

```bash
python3 -m pip install colorama dnspython bedrockpy 'websockets<12'
```

Do **not** install the PyPI package named `bedrock`. It is a different, unmaintained project that pins `matplotlib==2.2.2`, cannot build on Python 3.12+, and collides with the `bedrock` module that `bedrockpy` ships.

### Custom data location

```bash
export 2B2TPETOOLS_HOME=/some/where
```

Defaults to `~/.2b2tpeTools`. `setup.sh` also accepts `B2TPETOOLS_HOME`, because a shell cannot expand a variable whose name starts with a digit.

### Termux

```bash
pkg install python
termux-fix-shebang 2b2tpeTools.py
python 2b2tpeTools.py
```

---

## Quick start

```text
python3 2b2tpeTools.py
2b2tpe > help
2b2tpe > status
2b2tpe > serverid
2b2tpe > dns 2b2tpe.org
2b2tpe > login --offline MyNick
2b2tpe > list
2b2tpe > coordlog SomePlayer
```

`status` pings both nodes and gives a verdict on whether the aliases are one process or two. `bpcheck` tells you what the session backend actually exposes before you rely on `login`.

---

## Commands

### Bedrock recon

| Command | Description |
|---|---|
| `ping [ip\|alias]` | Raw RakNet ping: MOTD, protocol, version, `server_id`, counters, RTT |
| `status` | Both instances, `server_id` diff, alias-unification verdict |
| `motd` | Raw MOTD plus homoglyph-normalized form and glyph count |
| `serverid` | Persistent `server_id` per node; a change means restart or redeploy |
| `version` | Announced protocol and version, flags client mismatch |
| `players` | Online/max plus dynamic-slot test |
| `alias` | Every alias resolved and grouped by `server_id` |
| `aliascheck <alias>` | Which node an alias points at |

### Network and infra

| Command | Description |
|---|---|
| `dns <domain>` | A, AAAA, NS, MX, TXT, CAA, SOA, DNSSEC, SPF, DMARC |
| `rdap <domain\|ip>` | RDAP registration record, events, status, nameservers |
| `crt <domain>` | Certificate Transparency names and issuers |
| `tls <host[:port]>` | Handshake, SANs, issuer, validity window |
| `whois <domain\|ip>` | Raw whois via IANA referral |
| `geo <ip>` | Geolocation and ASN |
| `shodan <ip>` | InternetDB: ports, hostnames, CPEs, CVEs |
| `ports [ip]` | Concurrent TCP connect scan over the known port set |
| `banner <ip> <port>` | Banner grab plus hex dump |
| `http <url>` | GET with headers, status and redirect chain |
| `java [ip:port]` | Java SLP, flags the bridge responder |
| `trackers` | Presence on public server lists |
| `minetrack` | `status.ign.gg` API: online, peak, record |
| `wayback <domain>` | Archive.org availability |

### Session

| Command | Description |
|---|---|
| `login [--offline <nick>]` | Open a persistent session |
| `logout` | Close it and flush the log |
| `session` | Connected state, RTT, packets, tracked players |
| `list` | `PlayerList` with XUID and entity id |
| `join <ip\|alias>` | Move the session to another node |
| `bpcheck` | Diagnose the backend import and API surface |

### Coordlog

| Command | Description |
|---|---|
| `coordlog <player>` | Full chain, stores source and confidence |
| `isconnected <player>` | Tri-state online / offline / unknown |
| `current <player>` | Live position, needs an own session |
| `lastpos <player>` | Last known position with age |
| `coordwatch <player> [sec]` | Background watch, auto coordlog on join |
| `coords [--player x] [--n 50]` | Query the position DB |
| `dim <player>` | Dimension of the last record |
| `export <csv\|json> <path>` | Dump the DB |

### Filesystem

| Command | Description |
|---|---|
| `serverfiles /` | Mounts plus resolved infrastructure map |
| `serverfiles <path>` | List a path |
| `serverfiles <path> show` | Raw content; `/net` paths probe live |
| `serverfiles <path> json` | Reindented JSON |
| `fetch <url> [name]` | Download into `/cache` |
| `tree [path]` | Recursive tree |

### DB and utilities

`db`, `db compact`, `db reset`, `history`, `macro`, `run`, `repeat`, `ts`, `json`, `b64`, `hex`, `hash`, `uuid`, `set`, `config`, `clear`, `about`, `help`, `exit`

`help <cmd>` gives per-command detail. `help all` dumps everything.

---

## How coordlog works

Four sources, tried in order, each with a fixed confidence ceiling:

| Source | Confidence | Meaning |
|---|---|---|
| `LIVE` | 0.95 | Own session, real `MovePlayer` packet |
| `VIEWER` | 0.60 | Staff inventory viewer API |
| `CACHE` | as recorded | Previous position, age always printed |
| `INFERRED` | — | Dimension only, no coordinates |

`isconnected` never guesses. It answers `UNKNOWN` when the only evidence is an aggregate counter or a stale cache row, and says which source produced the answer.

Records are appended to `data/coords.jsonl`, one JSON object per line: `player`, `x`, `y`, `z`, `dim`, `source`, `confidence`, `ts`, `iso`, optional `url`.

---

## Data layout

```text
~/.2b2tpeTools/
├── data/          coords.jsonl, config.json
├── cache/         payloads from 'fetch'
├── logs/          session.log, bedrockpy.log, setup.log
└── meta/          aliases, panels, ports, network map
```

`config.json` keys: `default_node` (`A`/`B`), `timeout` (seconds), `watch_interval` (seconds).

---

## Known limitations

- **`login` almost always lands in `raw` mode.** `bedrockpy` on PyPI is a websocket *server* library exposing `Server`, while the loader introspects for a `Client` class. The session falls back to a bare RakNet probe, so `list` and `current` stay empty. `bpcheck` shows exactly what was found.
- **`--device` and `--token` are advertised in `help` but not parsed.** Only `--offline` works today; every session is an offline nick.
- **`bpcheck` suggests `websockets>=13`**, which contradicts `bedrockpy`'s own `<12` pin. Follow the pin.
- **Bedrock pong carries no nicknames.** Any player list has to come from a session or the viewer.
- **The Java port is a bridge**, not a world server: empty version string, empty sample, protocol echoed back.
- **`coordwatch` never exits**; it is a daemon thread and dies with the process.
- **No retries on flaky endpoints.** `crt.sh` in particular times out often.
- **Version string is inconsistent** — the module docstring says `v1.0`, `VERSION` is `1.5`, the user agent says `1.0`.
- **Not affiliated** with Mojang, Microsoft or Infinite Games.

---

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `bad substitution` / `unbound variable` in `setup.sh` | Old shell name starting with a digit. Use `B2TPETOOLS_HOME`. |
| `ModuleNotFoundError: No module named 'bedrockpy'` | Expected. The distribution is `bedrockpy`, the module is `bedrock`. Verify with `python3 -c "import bedrock"`. |
| `AttributeError: module 'configparser' has no attribute 'SafeConfigParser'` | You installed the wrong `bedrock` package. `pip uninstall bedrock`. |
| `bedrockpy requires websockets<12` | `pip install 'websockets<12'`. |
| `error: externally-managed-environment` | `pip install --break-system-packages ...` or use `setup.sh`. |
| `Permission denied` on install | `pip install --user ...`. |
| Garbled logo, no colour | Terminal not UTF-8, or `TERM=dumb`. |
| `login` says `backend failed` | Run `bpcheck`; it prints the import traceback. |

Logs live in `~/.2b2tpeTools/logs/`. `setup.log` has a timestamped line for every command it ran.

---

## Disclaimer

Passive recon plus one optional login with a nick of your choice. No packets are injected beyond a normal client handshake and no world data is modified. Server lists, viewer endpoints and the network map can change at any time; treat every result as a point-in-time observation. Use at your own risk and respect the operators' terms.

---

## Credits

Built by **Azul991354**. Bedrock protocol work stands on `bedrockpy`, DNS on `dnspython`, colour on `colorama`.

---

## License

See the LICENSE file.
