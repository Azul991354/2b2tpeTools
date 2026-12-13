#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2b2tpeTools v1.0
The best 2b2tpe hacking tools for developers.

Target: 2b2tpe.org / Infinite Games Network (Bedrock, NukkitX, OVH US).
Single-file build: logo and help panel are embedded, no side files.
Anything that cannot be obtained for real is labeled as such.
"""

from __future__ import annotations

import asyncio
import base64
import concurrent.futures as cf
import copy
import datetime as dt
import hashlib
import inspect
import json
import os
import random
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import uuid
import colorama
from colorama import Fore, Style, init
import dns.resolver
import bedrock

# ────────────────────────────────────────────────────────────────────
# CONFIG
# ────────────────────────────────────────────────────────────────────

VERSION = "1.5"

# Live values. Seeded from meta/*.json on start, defaults below.
DEFAULT_NODE_A = "15.204.153.72"
DEFAULT_NODE_B = "15.204.153.73"

NODE_A = DEFAULT_NODE_A
NODE_B = DEFAULT_NODE_B
PORT_BEDROCK = 19132
PORT_JAVA = 25565
PORT_HTTP = 7878

DEFAULT_ALIASES = {
    "2b2tpe.org": DEFAULT_NODE_A, "2b2e.org": DEFAULT_NODE_A,
    "2b2tmcpe.org": DEFAULT_NODE_A, "cpe.ign.gg": DEFAULT_NODE_A,
    "mc.ign.gg": DEFAULT_NODE_A, "pvp.ign.gg": DEFAULT_NODE_A,
    "play.skyblockpe.com": DEFAULT_NODE_A,
    "2b2tbe.org": DEFAULT_NODE_B, "2b2t.be": DEFAULT_NODE_B,
    "play.2b2t.be": DEFAULT_NODE_B, "cpe2.ign.gg": DEFAULT_NODE_B,
}

DEFAULT_PANELS = [
    "status.ign.gg", "uptime.ign.gg", "hysteria-viewer.ign.gg",
    "store.ign.gg", "graf.ign.gg", "59502.ign.gg", "test-viewer.ign.gg",
    "jdcn2.ign.gg",
]

DEFAULT_PORTS = [19132, 25565, 7878, 80, 443, 22, 21, 3306, 6379, 8080, 8443, 3000]

DEFAULT_NETWORK = {
    "node_a": {"ip": DEFAULT_NODE_A, "bedrock": PORT_BEDROCK,
               "java": PORT_JAVA, "http": PORT_HTTP},
    "node_b": {"ip": DEFAULT_NODE_B, "bedrock": PORT_BEDROCK,
               "java": PORT_JAVA, "http": PORT_HTTP},
}

ALIASES = dict(DEFAULT_ALIASES)
PANELS = list(DEFAULT_PANELS)
PROBE_PORTS = list(DEFAULT_PORTS)

# meta file -> (expected type, default payload)
META_SCHEMA = {
    "aliases.json": ("dict", DEFAULT_ALIASES),
    "panels.json": ("list", DEFAULT_PANELS),
    "ports.json": ("list", DEFAULT_PORTS),
    "network.json": ("dict", DEFAULT_NETWORK),
}

HOME = os.environ.get("2B2TPETOOLS_HOME") or os.path.expanduser("~/.2b2tpeTools")
DIR_DATA = os.path.join(HOME, "data")
DIR_CACHE = os.path.join(HOME, "cache")
DIR_LOGS = os.path.join(HOME, "logs")
DIR_META = os.path.join(HOME, "meta")
DB_COORDS = os.path.join(DIR_DATA, "coords.jsonl")
DB_CONFIG = os.path.join(DIR_DATA, "config.json")
DB_MAX_BYTES = 8 * 1024 * 1024

UA = "2b2tpeTools/1.5 (+terminal)"

# ────────────────────────────────────────────────────────────────────
# LOGO
# ────────────────────────────────────────────────────────────────────

LOGO = r"""
                                         ／＼
╭━━━┳╮ ╭━━━╮╭╮     ╭━━━━╮    ╭╮        ／ ^  ＼
┃╭━╮┃┃ ┃╭━╮┣╯╰╮    ┃╭╮╭╮┃    ┃┃      ／ ^  ^ ^ ＼
╰╯╭╯┃╰━╋╯╭╯┣╮╭╋━━┳━┻┫┃┃┣┻━┳━━┫┃╭━━╮ |＼^  ^   ^／|
╭━╯╭┫╭╮┣━╯╭╯┃┃┃╭╮┃┃━┫┃┃┃╭╮┃╭╮┃┃┃ ━┫ |\ ＼^  ^／ /|
┃ ╰━┫╰╯┃ ╰━╮┃╰┫╰╯┃┃━┫┃┃┃╰╯┃╰╯┃╰╋━ ┃ |  \ ＼／ /  |
╰━━━┻━━┻━━━╯╰━┫╭━┻━━╯╰╯╰━━┻━━┻━┻━━╯  ＼  \ ▏/  ／
              ┃┃                       ＼  ▏ ／
              ╰╯                         ＼／

           The best 2b2tpe hacking tools
                 for developers.

                   TYPE 'help'
"""

# ────────────────────────────────────────────────────────────────────
# HELP PANEL (embedded)
# ────────────────────────────────────────────────────────────────────

HELP_PANEL = """
Help panel
═══════════════════════════════════════════════════════════════════
2b2tpeTools v1.5 · target: 2b2tpe.org / Infinite Games Network
'help <cmd>' = detail   ·   'help all' = everything   ·   'exit' = quit
═══════════════════════════════════════════════════════════════════

help [cmd|all] ━╮
                \\/
Show this panel or per-command detail.

exit / quit ━╮
             \\/
Quit. Flushes the DB before closing.

── BEDROCK RECON ──────────────────────────────────────────────────

ping [ip|alias] ━╮
                 \\/
Raw RakNet ping. Returns MOTD, protocol, version, server_id,
online/max, gamemode, world name and RTT.

status ━╮
        \\/
Ping both instances, diff server_id, verdict on alias unification.

motd ━╮
      \\/
Raw MOTD with Cyrillic homoglyph map to normalized Latin.

serverid ━╮
          \\/
Extract persistent server_id per instance and compare.
server_id change = process restart or redeploy.

version ━╮
         \\/
Announced protocol and version. Flags client mismatch.

players ━╮
         \\/
Online/max per instance plus dynamic slot test (max == online+1).

alias ━╮
       \\/
Resolve every known alias to an IP and group by server_id.

aliascheck ━╮
            \\/
Check whether a new alias points at node A or B.

── NETWORK / INFRA RECON ──────────────────────────────────────────

dns <domain> ━╮
              \\/
A, AAAA, NS, MX, TXT, CAA, SOA + DNSSEC + SPF + DMARC.

rdap <domain|ip> ━╮
                  \\/
RDAP record: registrar, dates, status, transfer lock.

crt <domain> ━╮
              \\/
Certificate Transparency. Subdomains and historical issuers.

tls <host[:port]> ━╮
                   \\/
TLS handshake, SANs, issuer, validity, days remaining.

whois <domain|ip> ━╮
                   \\/
Raw whois via IANA referral.

geo <ip> ━╮
          \\/
Geolocation and ASN.

shodan <ip> ━╮
             \\/
InternetDB: ports, hostnames, CPEs, indexed CVEs.

ports [ip] ━╮
            \\/
TCP connect scan over the known port set.

banner <ip> <port> ━╮
                    \\/
Raw banner grab with hex dump.

http <url> ━╮
            \\/
GET with full headers, status code, redirect chain.

java [ip:port] ━╮
                \\/
Java Server List Ping. Detects the fake bridge responder: empty
version, protocol echo, empty sample.

trackers ━╮
           \\/
Presence on public server lists plus listing dates.

minetrack ━╮
            \\/
status.ign.gg API: online, 72h peak, record.

wayback <domain> ━╮
                  \\/
Historical snapshots and archived redirects.

── SESSION ────────────────────────────────────────────────────────

login [--offline <nick> | --device | --token <jwt>] ━╮
                                                    \\/
Open a persistent Bedrock session. Device code for a real account,
offline for a nick without Xbox. Keeps PlayerList and MovePlayer.

logout ━╮
        \\/
Close the session and flush the log.

session ━╮
         \\/
Session state: connected, RTT, packets, tracked players.

list ━╮
      \\/
Players in the live session PlayerList (XUID, entity id, nick).

join <ip|alias> ━╮
                 \\/
Move the session to the given node.

bpcheck ━╮
         \\/
Diagnose the bedrockpy import, version and client API surface.

── COORDLOG ───────────────────────────────────────────────────────

coordlog <player> ━╮
                   \\/
Full chain: isconnected → hysteria viewer → live session →
cache → position. Stores source, confidence and dimension.

isconnected <player> ━╮
                      \\/
Tri-state: online / offline / unknown. Never assumes.

current <player> ━╮
                  \\/
Live position. Requires an own session and player in PlayerList.

lastpos <player> ━╮
                  \\/
Last known position with age and source.

coordwatch <player> [sec] ━╮
                           \\/
Background watch. Auto coordlog when the player shows up.

coords [--player x] [--n 50] ━╮
                              \\/
Query the position DB.

dim <player> ━╮
              \\/
Dimension of the last known position.

export <csv|json> <path> ━╮
                          \\/
Dump the coordinate DB.

── SERVERFILES ────────────────────────────────────────────────────

serverfiles / ━╮
               \\/
Virtual FS mounts plus resolved infrastructure map.

serverfiles <path> ━╮
                    \\/
List the path contents.

serverfiles <path> show ━╮
                         \\/
Dump raw content. On /net paths it probes live.

serverfiles <path> json ━╮
                         \\/
Same as show, parsed and reindented JSON.

fetch <url> [name] ━╮
                    \\/
Download into /cache. Readable via serverfiles /cache/<name>.

tree [path] ━╮
             \\/
Recursive tree of the virtual FS.

── DB / UTILITIES ─────────────────────────────────────────────────

db ━╮
    \\/
Paths, sizes and row counts of the local base.

db compact ━╮
            \\/
Deduplicate and compress the coordinate DB.

db reset ━╮
          \\/
Wipe the DB after confirmation.

meta [reload|reset] ━╮
                     \\/
Inspect the meta files. reload re-reads aliases, panels, ports and
network from disk; reset restores the defaults.

history ━╮
         \\/
Commands run in this session.

macro <name> <cmds...> ━╮
                        \\/
Store a command sequence.

run <macro> ━╮
             \\/
Execute a macro.

repeat <n> <cmd> ━╮
                   \\/
Repeat a command.

ts <expr> ━╮
           \\/
Time arithmetic (epoch ↔ ISO ↔ delta).

json <text> ━╮
             \\/
Validate and reindent JSON.

b64 <enc|dec> <text> ━╮
                      \\/
Base64.

hex <text> ━╮
            \\/
Hex dump.

hash <alg> <text> ━╮
                   \\/
md5, sha1, sha256, sha512.

uuid <name> ━╮
             \\/
Bedrock offline UUID derived from the nick.

set <key> <value> ━╮
                   \\/
Persistent config.

config ━╮
        \\/
Current config.

clear ━╮
       \\/
Clear the screen.

about / version ━╮
                 \\/
Build info and target.

═══════════════════════════════════════════════════════════════════
Coordlog confidence levels:
  LIVE      own session, MovePlayer packet
  VIEWER    staff inventory viewer API
  CACHE     previous position, age is reported
  INFERRED  derived from dimension/events, no coordinates
═══════════════════════════════════════════════════════════════════
                        Made by Azul991354
═══════════════════════════════════════════════════════════════════
"""

# ────────────────────────────────────────────────────────────────────
# COLOR
# ────────────────────────────────────────────────────────────────────

class C:
    R = "\033[0m"; B = "\033[1m"; D = "\033[2m"
    RED = "\033[31m"; GRN = "\033[32m"; YEL = "\033[33m"
    BLU = "\033[34m"; MAG = "\033[35m"; CYN = "\033[36m"; WHT = "\033[37m"
    BGR = "\033[92m"; BYE = "\033[93m"; BCY = "\033[96m"; BRD = "\033[91m"

if os.name == "nt":
    os.system("")
    try:
        import colorama  # noqa
        colorama.just_fix_windows_console()
    except Exception:
        pass

def c(text, color):
    return f"{color}{text}{C.R}"

# ────────────────────────────────────────────────────────────────────
# UTIL
# ────────────────────────────────────────────────────────────────────

HOMOGLYPHS = {
    "І": "I", "і": "i", "е": "e", "а": "a", "ѕ": "s", "о": "o",
    "р": "p", "с": "c", "х": "x", "у": "y", "А": "A", "В": "B",
    "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P",
    "С": "C", "Т": "T", "Х": "X",
}

def dehomoglyph(s: str) -> str:
    return "".join(HOMOGLYPHS.get(ch, ch) for ch in s)

def strip_mc(s: str) -> str:
    return re.sub(r"§.", "", s)

def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def age_human(ts: float) -> str:
    d = max(0, time.time() - ts)
    for unit, div in (("d", 86400), ("h", 3600), ("m", 60)):
        if d >= div:
            return f"{int(d // div)}{unit}"
    return f"{int(d)}s"

def hr(ch="─", n=68):
    return ch * n

def rule(label="", color=C.D):
    if not label:
        print(color + hr() + C.R)
    else:
        print(color + f"── {label} " + "─" * max(0, 66 - len(label)) + C.R)

def ok(m):   print(f"  {c('+', C.BGR)} {m}")
def bad(m):  print(f"  {c('-', C.BRD)} {m}")
def warn(m): print(f"  {c('!', C.BYE)} {m}")
def info(m): print(f"  {c('·', C.D)} {m}")

def kv(k, v, pad=20):
    print(f"  {c(k.ljust(pad) + ':', C.D)} {v}")

def banner_art(title, color=C.BCY):
    print(f"\n  {c(title, color)}")
    print(f"  {c('━╮', color)}")
    print(f"  {c(' \\/', color)}")

def ensure_dirs():
    for d in (HOME, DIR_DATA, DIR_CACHE, DIR_LOGS, DIR_META):
        os.makedirs(d, exist_ok=True)

# ────────────────────────────────────────────────────────────────────
# PERSISTENCE
# ────────────────────────────────────────────────────────────────────

_cfg = {}

def cfg_load():
    global _cfg
    try:
        with open(DB_CONFIG, "r", encoding="utf-8") as f:
            _cfg = json.load(f)
    except Exception:
        _cfg = {"default_node": "A", "timeout": 3.0, "watch_interval": 20}
    return _cfg

def cfg_save():
    with open(DB_CONFIG, "w", encoding="utf-8") as f:
        json.dump(_cfg, f, indent=2)

def _meta_write(name: str, data):
    path = os.path.join(DIR_META, name)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)

def _meta_read(name: str, kind: str, default):
    path = os.path.join(DIR_META, name)
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        _meta_write(name, default)
        log_write("meta.log", f"seeded {name}")
        return copy.deepcopy(default)
    except Exception as e:
        warn(f"meta/{name} unreadable ({e}) - defaults in use")
        log_write("meta.log", f"{name}: {type(e).__name__}: {e}")
        return copy.deepcopy(default)

    ok_type = isinstance(data, dict) if kind == "dict" else isinstance(data, list)
    if not ok_type:
        warn(f"meta/{name} must hold a {kind}, got {type(data).__name__} - defaults in use")
        log_write("meta.log", f"{name}: wrong type {type(data).__name__}")
        return copy.deepcopy(default)
    return data

def meta_load():
    global ALIASES, PANELS, PROBE_PORTS, NODE_A, NODE_B

    raw_aliases = _meta_read("aliases.json", "dict", DEFAULT_ALIASES)
    ALIASES = {str(k).strip().lower(): str(v).strip()
               for k, v in raw_aliases.items() if str(k).strip() and str(v).strip()}

    PANELS = [str(x).strip()
              for x in _meta_read("panels.json", "list", DEFAULT_PANELS)
              if str(x).strip()]

    ports = []
    for p in _meta_read("ports.json", "list", DEFAULT_PORTS):
        try:
            n = int(p)
        except (TypeError, ValueError):
            continue
        if 0 < n < 65536:
            ports.append(n)
    PROBE_PORTS = sorted(set(ports)) or list(DEFAULT_PORTS)

    net = _meta_read("network.json", "dict", DEFAULT_NETWORK)
    NODE_A = str(net.get("node_a", {}).get("ip") or DEFAULT_NODE_A)
    NODE_B = str(net.get("node_b", {}).get("ip") or DEFAULT_NODE_B)
    return True

def meta_save():
    _meta_write("aliases.json", ALIASES)
    _meta_write("panels.json", PANELS)
    _meta_write("ports.json", PROBE_PORTS)
    _meta_write("network.json", {
        "node_a": {"ip": NODE_A, "bedrock": PORT_BEDROCK,
                   "java": PORT_JAVA, "http": PORT_HTTP},
        "node_b": {"ip": NODE_B, "bedrock": PORT_BEDROCK,
                   "java": PORT_JAVA, "http": PORT_HTTP},
    })

def meta_reset():
    for name, (_, default) in META_SCHEMA.items():
        _meta_write(name, default)
    meta_load()

def coord_save(rec: dict):
    try:
        if os.path.getsize(DB_COORDS) > DB_MAX_BYTES:
            shutil.move(DB_COORDS, DB_COORDS + ".1")
            log_write("coords.log", "rotated coords.jsonl")
    except FileNotFoundError:
        pass
    with open(DB_COORDS, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def coord_load() -> list:
    out = []
    for path in (DB_COORDS + ".1", DB_COORDS):
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            out.append(json.loads(line))
                        except json.JSONDecodeError:
                            pass
        except FileNotFoundError:
            pass
    return out

def coord_last(player: str):
    p = player.lower()
    for rec in reversed(coord_load()):
        if str(rec.get("player", "")).lower() == p:
            return rec
    return None

def log_write(name: str, text: str):
    with open(os.path.join(DIR_LOGS, name), "a", encoding="utf-8") as f:
        f.write(f"[{now_iso()}] {text}\n")

# ────────────────────────────────────────────────────────────────────
# RAKNET (Bedrock)
# ────────────────────────────────────────────────────────────────────

RAKNET_MAGIC = bytes.fromhex("00ffff00fefefefefdfdfdfd12345678")

def raknet_ping(host: str, port: int = PORT_BEDROCK, timeout: float = None,
                open_connections: bool = False) -> dict:
    timeout = timeout or _cfg.get("timeout", 3.0)
    pkt_id = 0x02 if open_connections else 0x01
    guid = random.getrandbits(63)
    ts = int(time.time() * 1000) & 0xFFFFFFFFFFFFFFFF
    payload = bytes([pkt_id]) + struct.pack(">Q", ts) + RAKNET_MAGIC + struct.pack(">Q", guid)

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    t0 = time.perf_counter()
    try:
        s.sendto(payload, (host, port))
        data, addr = s.recvfrom(4096)
    finally:
        s.close()
    rtt = (time.perf_counter() - t0) * 1000

    if not data or data[0] != 0x1C:
        raise ValueError(f"unexpected RakNet reply (0x{data[0]:02x})" if data else "no reply")

    off = 1 + 8 + 8 + len(RAKNET_MAGIC)
    strlen = struct.unpack(">H", data[off:off + 2])[0]
    raw = data[off + 2:off + 2 + strlen].decode("utf-8", "replace")

    fields = {}
    parts = raw.split(";")
    keys = ["edition", "motd1", "protocol", "version", "online", "max",
            "server_id", "motd2", "gamemode", "gamemode_id"]
    for i, k in enumerate(keys):
        if i < len(parts):
            fields[k] = parts[i]
    if len(parts) > 10:
        fields["world"] = parts[10]

    fields["_raw"] = raw
    fields["_rtt"] = round(rtt, 1)
    fields["_addr"] = f"{addr[0]}:{addr[1]}"
    return fields

def resolve_target(tok: str):
    """alias or ip -> (host, ip)"""
    tok = tok.strip()
    if tok in ALIASES:
        return tok, ALIASES[tok]
    try:
        ip = socket.gethostbyname(tok)
        return tok, ip
    except socket.gaierror:
        return tok, tok

def ping_report(label: str, ip: str, port: int = PORT_BEDROCK):
    try:
        r = raknet_ping(ip, port)
    except Exception as e:
        bad(f"{label} ({ip}:{port}) - {e}")
        return None

    online = int(r.get("online", 0) or 0)
    mx = int(r.get("max", 0) or 0)
    motd = r.get("motd1", "") + r.get("motd2", "")

    ok(f"{label} ({ip}:{port}) - {r['_rtt']} ms")
    kv("edition", r.get("edition", "?"))
    kv("protocol", r.get("protocol", "?"))
    kv("version", r.get("version", "?"))
    kv("gamemode", f"{r.get('gamemode','?')} (id {r.get('gamemode_id','?')})")
    kv("server_id", c(r.get("server_id", "?"), C.BYE))
    kv("world", repr(r.get("world", "")))
    kv("players", f"{online}/{mx}")
    kv("motd", motd)
    kv("motd norm", dehomoglyph(strip_mc(motd)))
    if mx - online == 1:
        warn("dynamic slots confirmed (max = online+1, NukkitX)")
    return r

# ────────────────────────────────────────────────────────────────────
# JAVA SLP
# ────────────────────────────────────────────────────────────────────

def _varint(n: int) -> bytes:
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out

def _mcstr(s: str) -> bytes:
    b = s.encode("utf-8")
    return _varint(len(b)) + b

def _read_varint(sock) -> int:
    n = shift = 0
    while True:
        b = sock.recv(1)
        if not b:
            raise ConnectionError("EOF")
        n |= (b[0] & 0x7F) << shift
        if not b[0] & 0x80:
            return n
        shift += 7
        if shift > 35:
            raise ValueError("oversized varint")

def java_slp(host: str, port: int = PORT_JAVA, proto: int = 47, timeout: float = 5.0) -> dict:
    s = socket.create_connection((host, port), timeout=timeout)
    s.settimeout(timeout)
    try:
        hs = (b"\x00" + _varint(proto) + _mcstr(host)
              + struct.pack(">H", port) + b"\x01")
        s.sendall(_varint(len(hs)) + hs)
        s.sendall(b"\x01\x00")
        _read_varint(s)
        _read_varint(s)
        ln = _read_varint(s)
        buf = b""
        while len(buf) < ln:
            ch = s.recv(ln - len(buf))
            if not ch:
                break
            buf += ch
        return json.loads(buf.decode("utf-8", "replace"))
    finally:
        s.close()

# ────────────────────────────────────────────────────────────────────
# GENERIC NETWORK
# ────────────────────────────────────────────────────────────────────

def tcp_open(ip: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except Exception:
        return False

def banner_grab(ip: str, port: int, timeout: float = 3.0, limit: int = 512) -> bytes:
    try:
        s = socket.create_connection((ip, port), timeout=timeout)
    except Exception as e:
        return b"<connect fail: %s>" % str(e).encode()
    s.settimeout(timeout)
    buf = b""
    try:
        try:
            buf = s.recv(limit)
        except socket.timeout:
            pass
        if not buf:
            s.sendall(b"HEAD / HTTP/1.0\r\nHost: " + ip.encode() + b"\r\n\r\n")
            try:
                buf = s.recv(limit)
            except socket.timeout:
                pass
    finally:
        s.close()
    return buf

def http_get(url: str, timeout: float = 8.0, max_bytes: int = 400_000):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "*/*", "Accept-Language": "en",
    })
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return r.status, dict(r.headers), r.read(max_bytes), r.geturl()

def tls_grab(host: str, port: int = 443, timeout: float = 6.0) -> dict:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with socket.create_connection((host, port), timeout=timeout) as raw:
        with ctx.wrap_socket(raw, server_hostname=host) as s:
            cert = s.getpeercert()
            proto = s.version()
    san = [v for k, v in cert.get("subjectAltName", []) if k == "DNS"]
    return {
        "subject": cert.get("subject"),
        "issuer": dict(x[0] for x in cert.get("issuer", [])),
        "san": san,
        "not_before": cert.get("notBefore"),
        "not_after": cert.get("notAfter"),
        "tls": proto,
    }

def dns_query(domain: str, rtype: str):
    try:
        import dns.resolver
    except ImportError:
        if shutil.which("dig"):
            try:
                out = subprocess.run(["dig", "+short", domain, rtype],
                                     capture_output=True, text=True, timeout=10).stdout
                return [l.strip() for l in out.splitlines() if l.strip()]
            except Exception:
                return []
        return None
    try:
        return [str(r) for r in dns.resolver.resolve(domain, rtype, lifetime=8)]
    except Exception:
        return []

# ────────────────────────────────────────────────────────────────────
# COORD EXTRACTION
# ────────────────────────────────────────────────────────────────────

COORD_KEYS = {"x", "y", "z", "pos", "position", "coords", "coordinates",
              "loc", "location", "px", "py", "pz"}

def parse_coord_value(v):
    try:
        if isinstance(v, dict):
            if {"x", "y", "z"} <= {str(k).lower() for k in v}:
                lo = {str(k).lower(): w for k, w in v.items()}
                return (float(lo["x"]), float(lo["y"]), float(lo["z"]),
                        lo.get("dimension") or lo.get("dim") or lo.get("world"))
        if isinstance(v, (list, tuple)) and len(v) == 3:
            return (float(v[0]), float(v[1]), float(v[2]), None)
        if isinstance(v, str) and v.count(",") == 2:
            a, b, cc = v.split(",")
            return (float(a), float(b), float(cc), None)
    except (TypeError, ValueError):
        return None
    return None

def extract_coords(obj, depth=0):
    out = []
    if depth > 8:
        return out
    if isinstance(obj, dict):
        low = {str(k).lower(): v for k, v in obj.items()}
        if {"x", "y", "z"} <= set(low):
            p = parse_coord_value(low)
            if p:
                out.append(p)
        for k, v in obj.items():
            if str(k).lower() in COORD_KEYS:
                p = parse_coord_value(v)
                if p:
                    out.append(p)
            out += extract_coords(v, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            out += extract_coords(v, depth + 1)
    return out

# ────────────────────────────────────────────────────────────────────
# BEDROCKPY LOADER + INTROSPECTION
# ────────────────────────────────────────────────────────────────────

BP = None
BP_ERR = ""

def _bp_load():
    global BP, BP_ERR
    if BP is not None:
        return BP
    for name in ("bedrock", "bedrockpy"):
        try:
            BP = __import__(name)
            BP_ERR = ""
            return BP
        except Exception as e:
            BP = None
            BP_ERR = f"{name}: {type(e).__name__}: {e}"
            log_write("bedrockpy.log", f"import {name}\n{traceback.format_exc()}")
    return BP

def _bp_trace():
    try:
        with open(os.path.join(DIR_LOGS, "bedrockpy.log"), "r", encoding="utf-8") as f:
            return f.read().strip().splitlines()[-25:]
    except Exception:
        return []

def _bp_public(mod):
    return [n for n in dir(mod) if not n.startswith("_")]

def _bp_client_class(mod):
    for path in ("Client", "BedrockClient", "client.Client", "bedrock.Client",
                 "protocol.Client", "connection.Client"):
        obj = mod
        for part in path.split("."):
            obj = getattr(obj, part, None)
            if obj is None:
                break
        if obj is not None and (inspect.isclass(obj) or callable(obj)):
            return obj
    return None

def _bp_build(factory, ip, port, username, offline):
    variants = [
        {"host": ip, "port": port, "username": username, "offline": offline},
        {"host": ip, "port": port, "username": username},
        {"address": ip, "port": port, "username": username},
        {"host": ip, "port": port, "name": username},
        {"ip": ip, "port": port, "username": username},
        {"host": ip, "port": port},
    ]
    target = factory.__init__ if inspect.isclass(factory) else factory
    try:
        accepted = set(inspect.signature(target).parameters)
    except (TypeError, ValueError):
        accepted = set()
    accepted.discard("self")

    for v in variants:
        try:
            if accepted:
                args = {k: val for k, val in v.items() if k in accepted}
                return factory(**args)
            return factory(**v)
        except TypeError:
            continue
    return factory(ip, port, username)

def _bp_bind(client, event, cb):
    for name in ("on", "add_listener", "register", "listen"):
        fn = getattr(client, name, None)
        if callable(fn):
            for call in (lambda: fn(event, cb), lambda: fn(cb)):
                try:
                    call()
                    return True
                except Exception:
                    continue
    fn = getattr(client, f"on_{event}", None)
    if callable(fn):
        try:
            fn(cb)
            return True
        except Exception:
            pass
    ev = getattr(client, "events", None)
    if isinstance(ev, dict):
        ev.setdefault(event, []).append(cb)
        return True
    return False

def _field(obj, *names):
    for n in names:
        if isinstance(obj, dict) and n in obj:
            return obj[n]
        v = getattr(obj, n, None)
        if v is not None:
            return v
    return None

# ────────────────────────────────────────────────────────────────────
# BEDROCK SESSION
# ────────────────────────────────────────────────────────────────────

class Session:
    """Persistent Bedrock session, async backend with runtime introspection."""

    def __init__(self):
        self.host = None
        self.ip = None
        self.mode = None
        self.started = None
        self.rtt = None
        self.packets = 0
        self.players = {}
        self.lock = threading.Lock()
        self.alive = False
        self.client = None
        self._raw = None
        self._cls = None
        self._args = None
        self.loop = None
        self.thread = None
        self.lib_error = ""

    def status(self):
        return {
            "alive": self.alive, "host": self.host, "ip": self.ip,
            "mode": self.mode,
            "uptime": int(time.time() - self.started) if self.started else 0,
            "rtt": self.rtt, "packets": self.packets, "tracked": len(self.players),
            "lib_error": self.lib_error or "none",
        }

    def track(self, name, **kw):
        with self.lock:
            cur = self.players.setdefault(name.lower(), {"name": name})
            cur.update({k: v for k, v in kw.items() if v is not None})
            cur["ts"] = time.time()

    def start_raw(self, ip, port=PORT_BEDROCK):
        """RakNet connect only. No PlayerList without a login."""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(4)
        guid = random.getrandbits(63)
        ts = int(time.time() * 1000) & 0xFFFFFFFFFFFFFFFF
        pkt = b"\x01" + struct.pack(">Q", ts) + RAKNET_MAGIC + struct.pack(">Q", guid)
        s.sendto(pkt, (ip, port))
        t0 = time.perf_counter()
        s.recvfrom(4096)
        self.rtt = round((time.perf_counter() - t0) * 1000, 1)
        self._raw = s
        self.mode = "raw"
        self.alive = True
        self.started = time.time()

    def start_lib(self, ip, port=PORT_BEDROCK, username="2b2tpeTools", offline=True):
        mod = _bp_load()
        if mod is None:
            self.lib_error = BP_ERR or "import failed"
            self.start_raw(ip, port)
            return False
        cls = _bp_client_class(mod)
        if cls is None:
            self.lib_error = "no Client class in: " + ", ".join(_bp_public(mod)[:25])
            self.start_raw(ip, port)
            return False

        self._cls = cls
        self._args = (ip, port, username, offline)
        self.mode = "lib"
        self.alive = True
        self.started = time.time()
        self.thread = threading.Thread(target=self._runner, daemon=True)
        self.thread.start()
        return True

    def _runner(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_until_complete(self._main())
        except Exception as e:
            self.lib_error = f"{type(e).__name__}: {e}"
            log_write("session.log", traceback.format_exc())
            self.alive = False
        finally:
            try:
                self.loop.close()
            except Exception:
                pass

    async def _main(self):
        ip, port, username, offline = self._args
        client = _bp_build(self._cls, ip, port, username, offline)
        self.client = client
        _bp_bind(client, "player_list", self._ev_player_list)
        _bp_bind(client, "move_player", self._ev_move_player)
        _bp_bind(client, "text", self._ev_text)

        connect = getattr(client, "connect", None) or getattr(client, "start", None)
        if connect is None:
            raise RuntimeError("client exposes neither connect() nor start()")
        out = connect()
        if inspect.isawaitable(out):
            await out
        try:
            await self._stay()
        finally:
            for m in ("disconnect", "close", "stop"):
                fn = getattr(client, m, None)
                if fn:
                    try:
                        r = fn()
                        if inspect.isawaitable(r):
                            await r
                        break
                    except Exception:
                        pass

    async def _stay(self):
        while self.alive:
            await asyncio.sleep(0.4)

    def _ev_text(self, pkt):
        self.packets += 1

    def _ev_player_list(self, pkt):
        self.packets += 1
        recs = _field(pkt, "records", "players", "entries") or []
        if not isinstance(recs, (list, tuple)):
            recs = []
        for rec in recs:
            name = _field(rec, "username", "name")
            if name:
                self.track(name, xuid=_field(rec, "xuid"),
                           eid=_field(rec, "entity_id", "eid", "runtime_entity_id"))

    def _ev_move_player(self, pkt):
        self.packets += 1
        pos = _field(pkt, "position") or pkt
        x = _field(pos, "x")
        y = _field(pos, "y")
        z = _field(pos, "z")
        try:
            x, y, z = float(x), float(y), float(z)
        except (TypeError, ValueError):
            return
        eid = _field(pkt, "runtime_entity_id", "entity_id", "eid")
        dim = _field(pkt, "dimension", "dim")
        for rec in self.players.values():
            if rec.get("eid") == eid:
                self.track(rec["name"], x=x, y=y, z=z, dim=dim)
                break

    def stop(self):
        self.alive = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=3)
        if self._raw:
            try:
                self._raw.close()
            except Exception:
                pass


SESSION = Session()

# ────────────────────────────────────────────────────────────────────
# COORDLOG SOURCES
# ────────────────────────────────────────────────────────────────────

VIEWER_CANDIDATES = [
    "https://hysteria-viewer.ign.gg/api/players",
    "https://hysteria-viewer.ign.gg/api/player/{name}",
    "https://hysteria-viewer.ign.gg/api/v1/players",
    "https://hysteria-viewer.ign.gg/players.json",
    "https://hysteria-viewer.ign.gg/data.json",
    "https://status.ign.gg/api/players",
    "https://status.ign.gg/data.json",
    "https://status.ign.gg/api/status",
]

def viewer_probe(name: str):
    """Try to pull name + coords from the staff viewer."""
    hits = []
    for tpl in VIEWER_CANDIDATES:
        url = tpl.format(name=urllib.parse.quote(name))
        try:
            code, _, body, _ = http_get(url, timeout=6)
        except Exception:
            continue
        if code != 200 or not body:
            continue
        try:
            data = json.loads(body)
        except Exception:
            if name.lower().encode() in body.lower():
                hits.append((url, None, "name present, no JSON"))
            continue
        coords = extract_coords(data)
        present = name.lower() in json.dumps(data, ensure_ascii=False).lower()
        if coords or present:
            hits.append((url, coords, "json"))
    return hits

def player_online(name: str):
    """Tri-state. (state, source, detail)"""
    if SESSION.alive:
        with SESSION.lock:
            if name.lower() in SESSION.players:
                return True, "session", "live session PlayerList"

    hits = viewer_probe(name)
    for url, coords, kind in hits:
        if coords:
            return True, "viewer", f"{url} ({len(coords)} coords)"

    try:
        st = minetrack()
        if st and st.get("online"):
            return None, "minetrack", f"aggregate only: {st['online']} online"
    except Exception:
        pass

    last = coord_last(name)
    if last and time.time() - last.get("ts", 0) < 900:
        return None, "cache", f"seen {age_human(last['ts'])} ago"

    return False, "none", "no trace in any source"

def coordlog(name: str, quiet=False):
    """Full chain. Returns the record or None."""
    steps = []

    connected, src, detail = player_online(name)
    steps.append(("isconnected", connected, f"{src}: {detail}"))
    if connected is False and not quiet:
        banner_art(f"coordlog {name}", C.BYE)
        for s, st, d in steps:
            bad(f"{s} -> {d}")
        info("player not detected online; checking cache anyway")

    if SESSION.alive:
        with SESSION.lock:
            rec = SESSION.players.get(name.lower())
        if rec and rec.get("x") is not None:
            out = {"player": name, "x": rec["x"], "y": rec["y"], "z": rec["z"],
                   "dim": rec.get("dim"), "source": "LIVE", "confidence": 0.95,
                   "ts": time.time(), "iso": now_iso()}
            coord_save(out)
            if not quiet:
                _print_coord(out)
            return out
        steps.append(("session", False, "not in live session PlayerList"))

    for url, coords, kind in viewer_probe(name):
        if not coords:
            continue
        x, y, z, dim = coords[0]
        out = {"player": name, "x": x, "y": y, "z": z, "dim": dim,
               "source": "VIEWER", "confidence": 0.6, "ts": time.time(),
               "iso": now_iso(), "url": url}
        coord_save(out)
        if not quiet:
            banner_art(f"coordlog {name}", C.BYE)
            for s, st, d in steps:
                (ok if st else warn)(f"{s} -> {d}")
            ok(f"viewer -> {url}")
            _print_coord(out)
        return out

    last = coord_last(name)
    if last:
        if not quiet:
            banner_art(f"coordlog {name}", C.BYE)
            warn(f"no live source - cache from {age_human(last['ts'])} ago")
            _print_coord(last, stale=True)
        return last

    if not quiet:
        bad("no coordinates in any source")
        info("open a session with 'login' for LIVE coordlog")
    return None

def _print_coord(rec, stale=False):
    col = C.BYE if stale else C.BGR
    print()
    kv("player", c(rec.get("player", "?"), C.B))
    kv("x", c(f"{rec.get('x')}", col))
    kv("y", c(f"{rec.get('y')}", col))
    kv("z", c(f"{rec.get('z')}", col))
    kv("dim", rec.get("dim") or "unknown")
    kv("source", rec.get("source", "?"))
    kv("confidence", f"{rec.get('confidence', 0):.2f}")
    kv("age", age_human(rec.get("ts", time.time())))
    if rec.get("url"):
        kv("via", rec["url"])
    print()

# ────────────────────────────────────────────────────────────────────
# EXTERNAL INTEL
# ────────────────────────────────────────────────────────────────────

def shodan_idb(ip: str) -> dict:
    code, _, body, _ = http_get(f"https://internetdb.shodan.io/{ip}")
    return json.loads(body) if code == 200 else {"error": code}

def geo(ip: str) -> dict:
    code, _, body, _ = http_get(
        f"http://ip-api.com/json/{ip}?fields=status,country,regionName,city,"
        "isp,org,as,asname,lat,lon,timezone,hosting")
    return json.loads(body) if code == 200 else {"error": code}

def rdap(target: str) -> dict:
    base = ("https://rdap.org/ip/" if re.match(r"^[\d.]+$", target)
            else "https://rdap.org/domain/")
    code, _, body, _ = http_get(base + target, timeout=12)
    if code != 200:
        raise RuntimeError(f"RDAP {code}")
    return json.loads(body)

def crt(domain: str) -> list:
    url = f"https://crt.sh/?q=%25.{urllib.parse.quote(domain)}&output=json"
    code, _, body, _ = http_get(url, timeout=25, max_bytes=4_000_000)
    if code != 200:
        raise RuntimeError(f"crt.sh {code}")
    return json.loads(body)

def minetrack() -> dict:
    for url in ("https://status.ign.gg/api/status", "https://status.ign.gg/data.json"):
        try:
            code, _, body, _ = http_get(url, timeout=8)
            if code == 200:
                return json.loads(body)
        except Exception:
            continue
    raise RuntimeError("minetrack did not answer")

def whois(target: str) -> str:
    if shutil.which("whois"):
        try:
            return subprocess.run(["whois", target], capture_output=True,
                                  text=True, timeout=20).stdout
        except Exception:
            pass
    s = socket.create_connection(("whois.iana.org", 43), timeout=10)
    s.sendall(target.encode() + b"\r\n")
    buf = b""
    while True:
        d = s.recv(4096)
        if not d:
            break
        buf += d
    s.close()
    return buf.decode("utf-8", "replace")

# ────────────────────────────────────────────────────────────────────
# VIRTUAL FS
# ────────────────────────────────────────────────────────────────────

MOUNTS = {
    "net": "Live probes: target hosts, ports, services",
    "data": "Local base: coordinates, config, seen players",
    "cache": "Payloads downloaded with 'fetch'",
    "logs": "Session logs",
    "meta": "Static intel: aliases, endpoints, network map",
}

def fs_normalize(path: str) -> str:
    p = "/" + path.strip().strip("/")
    return "/" if p == "/" else p

def fs_list(path: str):
    p = fs_normalize(path)
    rows = []
    if p == "/":
        for m, desc in MOUNTS.items():
            rows.append((f"/{m}", "dir", desc))
        rows.append(("/net/A", "dir", f"node A {NODE_A}"))
        rows.append(("/net/B", "dir", f"node B {NODE_B}"))
        return rows

    if p == "/net":
        rows.append(("/net/A", "dir", f"{NODE_A} - bedrock + aliases"))
        rows.append(("/net/B", "dir", f"{NODE_B} - bedrock + java + http"))
        for i in PROBE_PORTS:
            rows.append((f"/net/port/{i}", "svc", "direct probe"))
        return rows

    if p in ("/net/A", "/net/B"):
        ip = NODE_A if p.endswith("A") else NODE_B
        rows.append((f"{p}/ip", "str", ip))
        rows.append((f"{p}/bedrock", "svc", f"{ip}:{PORT_BEDROCK} raknet"))
        rows.append((f"{p}/java", "svc", f"{ip}:{PORT_JAVA} tcp"))
        rows.append((f"{p}/http", "svc", f"{ip}:{PORT_HTTP} tcp"))
        for a, ipa in ALIASES.items():
            if ipa == ip:
                rows.append((f"{p}/alias/{a}", "alias", ipa))
        return rows

    if p == "/meta":
        for f in META_SCHEMA:
            rows.append((f"/meta/{f}", "file", "static intel"))
        return rows

    if p == "/data":
        if os.path.isdir(DIR_DATA):
            for f in sorted(os.listdir(DIR_DATA)):
                full = os.path.join(DIR_DATA, f)
                rows.append((f"/data/{f}", "file", f"{os.path.getsize(full)} B"))
        return rows

    if p in ("/cache", "/logs"):
        d = DIR_CACHE if p == "/cache" else DIR_LOGS
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                full = os.path.join(d, f)
                rows.append((f"{p}/{f}", "file", f"{os.path.getsize(full)} B"))
        return rows

    return None

def fs_show(path: str) -> str:
    p = fs_normalize(path)

    if p.startswith(("/data/", "/cache/", "/logs/", "/meta/")):
        full = os.path.join(HOME, p.lstrip("/"))
        if os.path.isfile(full):
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        raise FileNotFoundError(p)

    if p in ("/net/A/ip", "/net/B/ip"):
        return NODE_A if "/A/" in p else NODE_B

    if p.startswith("/net/port/"):
        port = int(p.rsplit("/", 1)[1])
        lines = []
        for label, ip in (("A", NODE_A), ("B", NODE_B)):
            state = "OPEN" if tcp_open(ip, port) else "closed"
            lines.append(f"{label} {ip}:{port} tcp {state}")
            if state == "OPEN":
                b = banner_grab(ip, port)
                if b:
                    body = b[:300].decode("utf-8", "replace").replace("\n", "\n  ")
                    lines.append("  " + body)
        return "\n".join(lines)

    m = re.match(r"^/net/(A|B)/(bedrock|java|http)$", p)
    if m:
        ip = NODE_A if m.group(1) == "A" else NODE_B
        svc = m.group(2)
        out = []
        if svc == "bedrock":
            try:
                r = raknet_ping(ip)
                out.append(json.dumps(
                    {k: v for k, v in r.items() if not k.startswith("_")}, indent=2))
            except Exception as e:
                out.append(f"error: {e}")
        elif svc == "java":
            try:
                out.append(json.dumps(java_slp(ip), indent=2))
            except Exception as e:
                out.append(f"error: {e}")
        else:
            try:
                code, hdrs, body, _ = http_get(f"http://{ip}:{PORT_HTTP}/")
                out.append(f"HTTP {code}")
                out.append(str(hdrs))
                out.append(body[:1000].decode("utf-8", "replace"))
            except Exception as e:
                out.append(f"error: {e}")
        return "\n".join(out)

    m = re.match(r"^/net/(A|B)/alias/(.+)$", p)
    if m:
        a = m.group(2)
        return f"alias {a} -> {ALIASES.get(a, '?')}"

    raise FileNotFoundError(p)

def fs_render(path: str, mode: str):
    p = fs_normalize(path)
    if mode == "list":
        rows = fs_list(p)
        if rows is None:
            raise FileNotFoundError(p)
        if not rows:
            info(f"{p} is empty")
            return
        print()
        for name, kind, desc in rows:
            glyph = {"dir": c("d", C.BCY), "file": c("-", C.WHT),
                     "svc": c("s", C.MAG), "alias": c("a", C.YEL),
                     "str": c("=", C.D)}.get(kind, "?")
            print(f"  {glyph}  {name.ljust(34)} {c(desc, C.D)}")
        print()

    elif mode in ("show", "json"):
        raw = fs_show(p)
        if mode == "json":
            try:
                raw = json.dumps(json.loads(raw), indent=2, ensure_ascii=False)
            except Exception:
                warn("not valid JSON; showing raw")
        print()
        for line in raw.splitlines():
            print("  " + line)
        print()

# ────────────────────────────────────────────────────────────────────
# COMMANDS: RECON
# ────────────────────────────────────────────────────────────────────

def cmd_ping(argv):
    """Raw RakNet ping against an alias or IP."""
    if not argv:
        return cmd_status([])
    host, ip = resolve_target(argv[0])
    port = int(argv[1]) if len(argv) > 1 else PORT_BEDROCK
    banner_art(f"raknet ping {host}", C.BCY)
    ping_report(host, ip, port)

def cmd_status(argv):
    """Ping both instances and diff server_id."""
    banner_art("status - both instances", C.BCY)
    a = ping_report("node A", NODE_A)
    print()
    b = ping_report("node B", NODE_B)
    print()
    rule("verdict")
    if a and b:
        same = a.get("server_id") == b.get("server_id")
        kv("server_id A", a.get("server_id", "?"))
        kv("server_id B", b.get("server_id", "?"))
        if same:
            ok("identical server_id - single process behind every alias")
        else:
            warn("distinct server_id - two independent instances")
        if a.get("motd1") == b.get("motd1"):
            info("identical MOTD across nodes (shared branding)")
    else:
        bad("incomplete data, verdict limited")

def cmd_motd(argv):
    """Dump MOTD with homoglyph normalization."""
    banner_art("motd dump", C.BCY)
    for label, ip in (("A", NODE_A), ("B", NODE_B)):
        try:
            r = raknet_ping(ip)
        except Exception as e:
            bad(f"{label}: {e}")
            continue
        raw = r.get("motd1", "") + r.get("motd2", "")
        kv(f"raw {label}", repr(raw))
        kv(f"norm {label}", dehomoglyph(strip_mc(raw)))
        cyr = [ch for ch in raw if ch in HOMOGLYPHS]
        if cyr:
            warn(f"{label}: {len(cyr)} Cyrillic homoglyphs -> {''.join(cyr)}")

def cmd_serverid(argv):
    """Extract and compare persistent server_id per instance."""
    banner_art("server_id extraction", C.BCY)
    ids = {}
    for label, ip in (("A", NODE_A), ("B", NODE_B)):
        try:
            r = raknet_ping(ip)
            ids[label] = r.get("server_id", "?")
            kv(f"node {label}", c(ids[label], C.BYE))
        except Exception as e:
            bad(f"{label}: {e}")
    if len(set(ids.values())) == 2:
        info("two distinct instances confirmed")
    elif len(set(ids.values())) == 1:
        info("single instance")

def cmd_version(argv):
    """Show announced protocol and version."""
    banner_art("announced version", C.BCY)
    for label, ip in (("A", NODE_A), ("B", NODE_B)):
        try:
            r = raknet_ping(ip)
            kv(f"node {label} protocol", r.get("protocol", "?"))
            kv(f"node {label} version", r.get("version", "?"))
        except Exception as e:
            bad(f"{label}: {e}")

def cmd_players(argv):
    """Player counters and dynamic slot test."""
    banner_art("player counters", C.BCY)
    for label, ip in (("A", NODE_A), ("B", NODE_B)):
        try:
            r = raknet_ping(ip)
            on, mx = int(r.get("online", 0)), int(r.get("max", 0))
            kv(f"node {label}", f"{on}/{mx}")
            kv(f"node {label} slot delta", mx - on)
        except Exception as e:
            bad(f"{label}: {e}")
    info("bedrock pong carries counters only, never nicknames")

def cmd_alias(argv):
    """Resolve every known alias and group by server_id."""
    banner_art("alias resolution", C.BCY)
    groups = {}
    for alias, ip in ALIASES.items():
        try:
            real = socket.gethostbyname(alias)
        except Exception:
            real = "unresolved"
        groups.setdefault(ip, []).append((alias, real))
    for ip, items in groups.items():
        rule(ip)
        sid = "?"
        try:
            sid = raknet_ping(ip).get("server_id", "?")
        except Exception:
            pass
        kv("server_id", c(sid, C.BYE))
        for alias, real in items:
            mark = c("=", C.BGR) if real == ip else c("!", C.BYE)
            print(f"  {mark} {alias.ljust(28)} {real}")

def cmd_aliascheck(argv):
    """Check whether an alias points at node A or B."""
    if not argv:
        return bad("usage: aliascheck <alias>")
    a = argv[0]
    try:
        ip = socket.gethostbyname(a)
    except Exception as e:
        return bad(f"resolve failed: {e}")
    node = "A" if ip == NODE_A else "B" if ip == NODE_B else "unknown"
    kv("alias", a)
    kv("resolves to", ip)
    kv("node", c(node, C.BYE))
    try:
        kv("server_id", raknet_ping(ip).get("server_id", "?"))
    except Exception as e:
        bad(f"ping: {e}")

# ────────────────────────────────────────────────────────────────────
# COMMANDS: NETWORK
# ────────────────────────────────────────────────────────────────────

def cmd_dns(argv):
    """Full DNS record set with DNSSEC, SPF and DMARC checks."""
    if not argv:
        return bad("usage: dns <domain>")
    dom = argv[0]
    banner_art(f"dns {dom}", C.BCY)
    for rt in ("A", "AAAA", "NS", "MX", "TXT", "CAA", "SOA"):
        res = dns_query(dom, rt)
        if res is None:
            warn("dnspython or dig missing, dns limited")
            break
        if res:
            kv(rt, "")
            for r in res:
                print(f"      {r}")
        else:
            info(f"{rt}: none")
    if dns_query(dom, "DNSKEY"):
        ok("DNSSEC: present")
    else:
        warn("DNSSEC: absent")
    txt = dns_query(dom, "TXT") or []
    if any("v=spf1" in t for t in txt):
        ok("SPF: present")
    else:
        warn("SPF: absent - mail spoofing trivial")
    dm = dns_query(f"_dmarc.{dom}", "TXT") or []
    if dm:
        ok("DMARC: present")
    else:
        warn("DMARC: absent")

def cmd_rdap(argv):
    """RDAP registration record."""
    if not argv:
        return bad("usage: rdap <domain|ip>")
    try:
        d = rdap(argv[0])
    except Exception as e:
        return bad(str(e))
    banner_art(f"rdap {argv[0]}", C.BCY)
    for ev in d.get("events", []):
        kv(ev.get("eventAction", "?"), ev.get("eventDate", "?"))
    for ent in d.get("entities", []):
        roles = ",".join(ent.get("roles", []))
        nm = (ent.get("vcardArray") or [None, []])[1]
        label = ""
        for item in nm:
            if item and item[0] == "fn":
                label = item[3]
        kv(roles or "entity", label or ent.get("handle", "?"))
    kv("status", ", ".join(d.get("status", [])) or "none")
    for ns in d.get("nameservers", []):
        kv("ns", ns.get("ldhName", "?"))

def cmd_crt(argv):
    """Certificate Transparency names and issuers."""
    if not argv:
        return bad("usage: crt <domain>")
    try:
        rows = crt(argv[0])
    except Exception as e:
        return bad(str(e))
    names, issuers = set(), {}
    for r in rows:
        for n in (r.get("name_value") or "").splitlines():
            names.add(n.strip())
        iss = r.get("issuer_name", "?")
        issuers[iss] = issuers.get(iss, 0) + 1
    banner_art(f"ct logs {argv[0]} - {len(rows)} certs", C.BCY)
    for n in sorted(names)[:120]:
        print(f"  {n}")
    if len(names) > 120:
        info(f"... {len(names) - 120} more")
    rule("issuers")
    for iss, n in sorted(issuers.items(), key=lambda x: -x[1]):
        kv(str(n), iss[:90])

def cmd_tls(argv):
    """TLS handshake dump with SANs and validity."""
    if not argv:
        return bad("usage: tls <host[:port]>")
    host, _, port = argv[0].partition(":")
    port = int(port or 443)
    try:
        d = tls_grab(host, port)
    except Exception as e:
        return bad(str(e))
    banner_art(f"tls {host}:{port}", C.BCY)
    kv("tls", d["tls"])
    kv("issuer", json.dumps(d["issuer"]))
    kv("not before", d["not_before"])
    kv("not after", d["not_after"])
    for s in d["san"]:
        print(f"  san {s}")

def cmd_whois(argv):
    """Raw whois via IANA referral."""
    if not argv:
        return bad("usage: whois <domain|ip>")
    banner_art(f"whois {argv[0]}", C.BCY)
    for line in whois(argv[0]).splitlines()[:80]:
        if line.strip():
            print("  " + line)

def cmd_geo(argv):
    """Geolocation and ASN."""
    if not argv:
        return bad("usage: geo <ip>")
    try:
        d = geo(argv[0])
    except Exception as e:
        return bad(str(e))
    banner_art(f"geo {argv[0]}", C.BCY)
    for k in ("country", "regionName", "city", "isp", "org", "as", "asname", "hosting"):
        if k in d:
            kv(k, d[k])

def cmd_shodan(argv):
    """InternetDB lookup."""
    if not argv:
        return bad("usage: shodan <ip>")
    try:
        d = shodan_idb(argv[0])
    except Exception as e:
        return bad(str(e))
    banner_art(f"internetdb {argv[0]}", C.BCY)
    for k in ("ports", "hostnames", "cpes", "vulns", "tags"):
        v = d.get(k)
        kv(k, ", ".join(map(str, v)) if v else "none")

def cmd_ports(argv):
    """Concurrent TCP connect scan."""
    ip = argv[0] if argv else NODE_B
    banner_art(f"tcp scan {ip}", C.BCY)

    def one(p):
        return p, tcp_open(ip, p, 1.5)

    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        for p, up in sorted(ex.map(one, PROBE_PORTS)):
            (ok if up else info)(f"{p}/tcp {'OPEN' if up else 'closed'}")

def cmd_banner(argv):
    """Raw banner grab plus hex dump."""
    if len(argv) < 2:
        return bad("usage: banner <ip> <port>")
    data = banner_grab(argv[0], int(argv[1]))
    banner_art(f"banner {argv[0]}:{argv[1]}", C.BCY)
    print()
    print("  " + data.decode("utf-8", "replace").replace("\n", "\n  "))
    print()
    rule("hex")
    for i in range(0, min(len(data), 256), 16):
        chunk = data[i:i + 16]
        hexs = " ".join(f"{b:02x}" for b in chunk)
        txt = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"  {i:04x}  {hexs.ljust(47)}  {txt}")

def cmd_http(argv):
    """GET with headers and redirect chain."""
    if not argv:
        return bad("usage: http <url>")
    try:
        code, hdrs, body, final = http_get(argv[0])
    except Exception as e:
        return bad(str(e))
    banner_art(f"http {argv[0]}", C.BCY)
    kv("status", code)
    kv("final url", final)
    for k, v in hdrs.items():
        print(f"  {k}: {v}")
    rule("body")
    print(body[:3000].decode("utf-8", "replace"))

def cmd_java(argv):
    """Java Server List Ping; flags the fake bridge responder."""
    target = argv[0] if argv else NODE_B
    host, _, port = target.partition(":")
    port = int(port or PORT_JAVA)
    banner_art(f"java slp {host}:{port}", C.BCY)
    try:
        d = java_slp(host, port)
    except Exception as e:
        return bad(str(e))
    kv("motd", json.dumps(d.get("description")))
    kv("version.name", repr(d.get("version", {}).get("name", "")))
    kv("protocol", d.get("version", {}).get("protocol"))
    kv("sample", json.dumps(d.get("players", {}).get("sample", [])))
    kv("players", f"{d.get('players',{}).get('online')}/{d.get('players',{}).get('max')}")
    if not d.get("version", {}).get("name"):
        warn("empty version.name - bridge responder, not a world server")
    if not d.get("players", {}).get("sample"):
        warn("empty sample - nicknames not exposed")

def cmd_trackers(argv):
    """Check public tracker listings."""
    banner_art("public trackers", C.BCY)
    for u in ("https://minecraftpocket-servers.com/server/79685/",
              "https://minecraft-server.net/details/2b2tpe.org/",
              "https://minecraftranking.com/server/9130/"):
        try:
            code, _, _, _ = http_get(u, timeout=10, max_bytes=1000)
            kv(u.split("/")[2], code)
        except Exception as e:
            kv(u.split("/")[2], f"error {e}")

def cmd_minetrack(argv):
    """status.ign.gg API dump."""
    try:
        d = minetrack()
    except Exception as e:
        return bad(str(e))
    banner_art("minetrack", C.BCY)
    print("  " + json.dumps(d, indent=2)[:2500])

def cmd_wayback(argv):
    """Wayback availability lookup."""
    if not argv:
        return bad("usage: wayback <domain>")
    url = ("http://archive.org/wayback/available?url=" + urllib.parse.quote(argv[0]))
    try:
        code, _, body, _ = http_get(url)
        print("  " + body.decode("utf-8", "replace")[:1500])
    except Exception as e:
        bad(str(e))

# ────────────────────────────────────────────────────────────────────
# COMMANDS: SESSION
# ────────────────────────────────────────────────────────────────────

def cmd_login(argv):
    """Open a persistent Bedrock session."""
    offline = "--offline" in argv
    nick = "2b2tpeTools"
    if offline:
        i = argv.index("--offline")
        if i + 1 < len(argv):
            nick = argv[i + 1]
    ip = NODE_B if _cfg.get("default_node") == "B" else NODE_A
    if SESSION.alive:
        SESSION.stop()
    banner_art(f"login -> {ip}", C.BCY)
    used = SESSION.start_lib(ip, PORT_BEDROCK, nick, offline=offline)
    kv("nick", nick)
    kv("mode", SESSION.mode or "?")
    kv("library", "yes" if used else "no (raw probe)")
    kv("rtt", SESSION.rtt)
    if not used:
        warn(f"backend failed: {SESSION.lib_error}")
        for line in _bp_trace():
            print("    " + c(line, C.D))
        info("run 'bpcheck' for the full diagnostic")
    else:
        ok("session thread started")
        time.sleep(2)
        kv("alive after 2s", SESSION.alive)
        if not SESSION.alive:
            warn(f"thread died: {SESSION.lib_error}")

def cmd_bpcheck(argv):
    """Diagnose the bedrockpy import and API surface."""
    banner_art("bedrockpy check", C.BCY)
    mod = _bp_load()
    if mod is None:
        bad("import failed")
        kv("error", BP_ERR)
        print()
        for line in _bp_trace():
            print("  " + c(line, C.D))
        print()
        info("pip install -U bedrockpy")
        info("pip install 'websockets<12'")
        return
    ok("import ok")
    kv("file", getattr(mod, "__file__", "?"))
    kv("version", getattr(mod, "__version__", "?"))
    kv("public", ", ".join(_bp_public(mod)[:40]) or "none")
    cls = _bp_client_class(mod)
    if cls is None:
        warn("no Client class among the candidates")
        return
    ok(f"candidate: {cls!r}")
    try:
        kv("signature", str(inspect.signature(cls.__init__)))
    except Exception as e:
        kv("signature", f"unreadable ({e})")
    kv("members", ", ".join(m for m in dir(cls) if not m.startswith("_"))[:400])

def cmd_logout(argv):
    """Close the active session."""
    if not SESSION.alive:
        return info("no active session")
    SESSION.stop()
    ok("session closed")

def cmd_session(argv):
    """Print session state."""
    st = SESSION.status()
    banner_art("session state", C.BCY)
    for k, v in st.items():
        kv(k, v)

def cmd_list(argv):
    """List players from the live PlayerList."""
    if not SESSION.alive:
        return bad("no active session")
    with SESSION.lock:
        recs = list(SESSION.players.values())
    banner_art(f"playerlist - {len(recs)} tracked", C.BCY)
    for r in recs:
        pos = ""
        if r.get("x") is not None:
            pos = f"{r['x']:.0f} {r['y']:.0f} {r['z']:.0f}"
        kv(r.get("name", "?"), f"eid={r.get('eid')} xuid={r.get('xuid')} {pos}")

def cmd_join(argv):
    """Move the session to another node."""
    if not argv:
        return bad("usage: join <ip|alias>")
    host, ip = resolve_target(argv[0])
    if SESSION.alive:
        SESSION.stop()
    SESSION.start_lib(ip, PORT_BEDROCK, "2b2tpeTools", offline=True)
    ok(f"joined {host} ({ip}) in {SESSION.mode} mode")

# ────────────────────────────────────────────────────────────────────
# COMMANDS: COORDLOG
# ────────────────────────────────────────────────────────────────────

def cmd_coordlog(argv):
    """Full coordlog chain with source and confidence."""
    if not argv:
        return bad("usage: coordlog <player>")
    coordlog(argv[0])

def cmd_isconnected(argv):
    """Tri-state connectivity check."""
    if not argv:
        return bad("usage: isconnected <player>")
    state, src, detail = player_online(argv[0])
    banner_art(f"isconnected {argv[0]}", C.BCY)
    label = {True: c("ONLINE", C.BGR), False: c("OFFLINE", C.BRD),
             None: c("UNKNOWN", C.BYE)}[state]
    kv("state", label)
    kv("source", src)
    kv("detail", detail)

def cmd_current(argv):
    """Live position from the own session."""
    if not argv:
        return bad("usage: current <player>")
    if not SESSION.alive:
        return bad("no live session - run 'login' first")
    with SESSION.lock:
        r = SESSION.players.get(argv[0].lower())
    if not r or r.get("x") is None:
        return bad("player not tracked with coordinates")
    rec = {"player": argv[0], "x": r["x"], "y": r["y"], "z": r["z"],
           "dim": r.get("dim"), "source": "LIVE", "confidence": 0.95,
           "ts": time.time(), "iso": now_iso()}
    coord_save(rec)
    _print_coord(rec)

def cmd_lastpos(argv):
    """Last known position with age."""
    if not argv:
        return bad("usage: lastpos <player>")
    rec = coord_last(argv[0])
    if not rec:
        return bad("no record")
    banner_art(f"lastpos {argv[0]}", C.BCY)
    _print_coord(rec, stale=True)

def cmd_coordwatch(argv):
    """Background watcher with auto coordlog."""
    if not argv:
        return bad("usage: coordwatch <player> [sec]")
    player = argv[0]
    interval = int(argv[1]) if len(argv) > 1 else _cfg.get("watch_interval", 20)

    def loop():
        known = False
        while True:
            state, _, _ = player_online(player)
            if state is True and not known:
                known = True
                coordlog(player)
            elif state is False and known:
                known = False
                warn(f"{player} left")
            time.sleep(interval)

    threading.Thread(target=loop, daemon=True).start()
    ok(f"watching {player} every {interval}s (background)")

def cmd_coords(argv):
    """Query the position DB."""
    player = None
    n = 50
    if "--player" in argv:
        i = argv.index("--player")
        if i + 1 < len(argv):
            player = argv[i + 1]
    if "--n" in argv:
        i = argv.index("--n")
        if i + 1 < len(argv):
            n = int(argv[i + 1])
    rows = coord_load()
    if player:
        rows = [r for r in rows if str(r.get("player", "")).lower() == player.lower()]
    rows = rows[-n:]
    banner_art(f"coords - {len(rows)} rows", C.BCY)
    for r in rows:
        print(f"  {r.get('iso','?')}  {str(r.get('player','?'))[:18].ljust(18)} "
              f"{r.get('x')} {r.get('y')} {r.get('z')}  "
              f"{r.get('source')} {age_human(r.get('ts', 0))}")

def cmd_dim(argv):
    """Dimension of the last known position."""
    if not argv:
        return bad("usage: dim <player>")
    rec = coord_last(argv[0])
    if not rec:
        return bad("no record")
    kv("player", argv[0])
    kv("dim", rec.get("dim") or "unknown")
    kv("age", age_human(rec.get("ts", 0)))

def cmd_export(argv):
    """Export the coordinate DB."""
    if len(argv) < 2:
        return bad("usage: export <csv|json> <path>")
    fmt, path = argv[0], argv[1]
    rows = coord_load()
    if fmt == "json":
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2)
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write("iso,player,x,y,z,dim,source,confidence\n")
            for r in rows:
                f.write(f"{r.get('iso')},{r.get('player')},{r.get('x')},"
                        f"{r.get('y')},{r.get('z')},{r.get('dim')},"
                        f"{r.get('source')},{r.get('confidence')}\n")
    ok(f"{len(rows)} rows -> {path}")

# ────────────────────────────────────────────────────────────────────
# COMMANDS: FILESYSTEM
# ────────────────────────────────────────────────────────────────────

def cmd_serverfiles(argv):
    """Virtual FS browser: list, show or json."""
    if not argv:
        return fs_render("/", "list")
    path = argv[0]
    mode = "show" if "show" in argv else "json" if "json" in argv else "list"
    try:
        fs_render(path, mode)
    except FileNotFoundError:
        bad(f"no such path: {path}")

def cmd_fetch(argv):
    """Download a URL into /cache."""
    if not argv:
        return bad("usage: fetch <url> [name]")
    url = argv[0]
    name = argv[1] if len(argv) > 1 else re.sub(r"\W+", "_", url)[-60:]
    try:
        code, hdrs, body, _ = http_get(url, max_bytes=8_000_000)
    except Exception as e:
        return bad(str(e))
    full = os.path.join(DIR_CACHE, name)
    with open(full, "wb") as f:
        f.write(body)
    ok(f"HTTP {code} - {len(body)} B -> /cache/{name}")

def cmd_tree(argv):
    """Recursive tree of the virtual FS."""
    root = fs_normalize(argv[0] if argv else "/")

    def walk(path, prefix=""):
        rows = fs_list(path) or []
        for i, (name, kind, desc) in enumerate(rows):
            last = i == len(rows) - 1
            print(f"  {prefix}{'└── ' if last else '├── '}{name}")
            if kind == "dir" and name != path:
                walk(name, prefix + ("    " if last else "│   "))

    banner_art(f"tree {root}", C.BCY)
    walk(root)

# ────────────────────────────────────────────────────────────────────
# COMMANDS: DB / UTIL
# ────────────────────────────────────────────────────────────────────

def cmd_db(argv):
    """DB stats, compaction or reset."""
    if argv and argv[0] == "compact":
        rows = coord_load()
        seen, out = set(), []
        for r in rows:
            key = (r.get("player"), round(r.get("x", 0)), round(r.get("z", 0)))
            if key not in seen:
                seen.add(key)
                out.append(r)
        with open(DB_COORDS, "w", encoding="utf-8") as f:
            for r in out:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        if os.path.isfile(DB_COORDS + ".1"):
            os.remove(DB_COORDS + ".1")
        return ok(f"compacted {len(rows)} -> {len(out)}")
    if argv and argv[0] == "reset":
        if input("  wipe coordinate DB? [y/N] ").lower() != "y":
            return info("cancelled")
        open(DB_COORDS, "w").close()
        if os.path.isfile(DB_COORDS + ".1"):
            os.remove(DB_COORDS + ".1")
        return ok("DB wiped")
    banner_art("local base", C.BCY)
    for d in (DIR_DATA, DIR_CACHE, DIR_LOGS, DIR_META):
        n = len(os.listdir(d)) if os.path.isdir(d) else 0
        kv(d, f"{n} entries")
    kv("coords rows", len(coord_load()))
    kv("coords size", f"{os.path.getsize(DB_COORDS)} B"
       if os.path.isfile(DB_COORDS) else "0 B")
    kv("rotated", "yes" if os.path.isfile(DB_COORDS + ".1") else "no")

def cmd_meta(argv):
    """Inspect, reload or reset meta/*.json."""
    if argv and argv[0] == "reload":
        meta_load()
        return ok(f"meta reloaded ({len(ALIASES)} aliases, {len(PROBE_PORTS)} ports)")
    if argv and argv[0] == "reset":
        if input("  rewrite meta defaults? [y/N] ").lower() != "y":
            return info("cancelled")
        meta_reset()
        return ok("meta reset to defaults")
    banner_art("meta files", C.BCY)
    for f in META_SCHEMA:
        full = os.path.join(DIR_META, f)
        kv(f, f"{os.path.getsize(full)} B" if os.path.isfile(full) else "missing")
    kv("aliases loaded", len(ALIASES))
    kv("ports loaded", len(PROBE_PORTS))
    info("edit with any editor, then 'meta reload'")

def cmd_history(argv):
    """Commands run this session."""
    banner_art("history", C.BCY)
    for i, line in enumerate(HISTORY, 1):
        print(f"  {i:03d}  {line}")

def cmd_macro(argv):
    """Store a command sequence."""
    if len(argv) < 2:
        return bad("usage: macro <name> <cmds...>")
    MACROS[argv[0]] = argv[1:]
    ok(f"macro '{argv[0]}' saved ({len(argv) - 1} cmds)")

def cmd_run(argv):
    """Execute a stored macro."""
    if not argv:
        return bad("usage: run <macro>")
    cmds = MACROS.get(argv[0])
    if not cmds:
        return bad("unknown macro")
    for line in cmds:
        print(c(f"  > {line}", C.D))
        dispatch(line)

def cmd_repeat(argv):
    """Repeat a command N times."""
    if len(argv) < 2:
        return bad("usage: repeat <n> <cmd>")
    for _ in range(int(argv[0])):
        dispatch(" ".join(argv[1:]))
        time.sleep(0.2)

def cmd_ts(argv):
    """Time arithmetic."""
    if not argv:
        return bad("usage: ts <epoch|iso>")
    tok = argv[0]
    try:
        if tok.isdigit():
            t = float(tok)
        else:
            t = dt.datetime.fromisoformat(tok.replace("Z", "+00:00")).timestamp()
    except Exception as e:
        return bad(str(e))
    kv("epoch", int(t))
    kv("iso", dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat())
    kv("local", dt.datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S"))
    kv("age", age_human(t))

def cmd_json(argv):
    """Validate and reindent JSON."""
    if not argv:
        return bad("usage: json <text>")
    try:
        print(json.dumps(json.loads(" ".join(argv)), indent=2, ensure_ascii=False))
    except Exception as e:
        bad(str(e))

def cmd_b64(argv):
    """Base64 encode or decode."""
    if len(argv) < 2:
        return bad("usage: b64 <enc|dec> <text>")
    try:
        if argv[0] == "enc":
            print("  " + base64.b64encode(" ".join(argv[1:]).encode()).decode())
        else:
            print("  " + base64.b64decode(" ".join(argv[1:])).decode("utf-8", "replace"))
    except Exception as e:
        bad(str(e))

def cmd_hex(argv):
    """Hex dump."""
    if not argv:
        return bad("usage: hex <text>")
    data = " ".join(argv).encode()
    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        print(f"  {i:04x}  " + " ".join(f"{b:02x}" for b in chunk))

def cmd_hash(argv):
    """Hash a string."""
    if len(argv) < 2:
        return bad("usage: hash <md5|sha1|sha256|sha512> <text>")
    alg = argv[0]
    if alg not in ("md5", "sha1", "sha256", "sha512"):
        return bad("unsupported algorithm")
    print("  " + hashlib.new(alg, " ".join(argv[1:]).encode()).hexdigest())

def cmd_uuid(argv):
    """Bedrock offline UUID from a nick."""
    if not argv:
        return bad("usage: uuid <name>")
    ns = uuid.UUID("00000000-0000-0000-0000-000000000000")
    print("  " + str(uuid.uuid3(ns, "OfflinePlayer:" + argv[0])))

def cmd_set(argv):
    """Persist a config key."""
    if len(argv) < 2:
        return bad("usage: set <key> <value>")
    val = argv[1]
    try:
        val = json.loads(val)
    except Exception:
        pass
    _cfg[argv[0]] = val
    cfg_save()
    ok(f"{argv[0]} = {val!r}")

def cmd_config(argv):
    """Show config."""
    banner_art("config", C.BCY)
    print("  " + json.dumps(_cfg, indent=2))

def cmd_clear(argv):
    """Clear the screen."""
    os.system("cls" if os.name == "nt" else "clear")

def cmd_about(argv):
    """Build info."""
    banner_art("about", C.BCY)
    kv("name", "2b2tpeTools")
    kv("version", VERSION)
    kv("target", "2b2tpe.org / Infinite Games Network")
    kv("nodes", f"{NODE_A} | {NODE_B}")
    kv("home", HOME)
    kv("bedrockpy", "present" if _bp_load() else f"missing ({BP_ERR})")
    kv("python", sys.version.split()[0])
    info("probe-based: nothing here is simulated")

def cmd_help(argv):
    """Show the help panel or per-command detail."""
    if not argv:
        return print(HELP_PANEL)
    if argv[0] == "all":
        return print(HELP_PANEL)
    name = argv[0].lower()
    if name not in COMMANDS:
        return bad(f"no such command: {name}")
    doc = (COMMANDS[name].__doc__ or "").strip()
    banner_art(name, C.BCY)
    print("  " + (doc or "no detail available; see 'help all'"))

# ────────────────────────────────────────────────────────────────────
# DISPATCH
# ────────────────────────────────────────────────────────────────────

HISTORY = []
MACROS = {}

COMMANDS = {
    "help": cmd_help, "ping": cmd_ping, "status": cmd_status, "motd": cmd_motd,
    "serverid": cmd_serverid, "version": cmd_version, "players": cmd_players,
    "alias": cmd_alias, "aliascheck": cmd_aliascheck,
    "dns": cmd_dns, "rdap": cmd_rdap, "crt": cmd_crt, "tls": cmd_tls,
    "whois": cmd_whois, "geo": cmd_geo, "shodan": cmd_shodan,
    "ports": cmd_ports, "banner": cmd_banner, "http": cmd_http,
    "java": cmd_java, "trackers": cmd_trackers, "minetrack": cmd_minetrack,
    "wayback": cmd_wayback,
    "login": cmd_login, "logout": cmd_logout, "session": cmd_session,
    "list": cmd_list, "join": cmd_join, "bpcheck": cmd_bpcheck,
    "coordlog": cmd_coordlog, "isconnected": cmd_isconnected,
    "current": cmd_current, "lastpos": cmd_lastpos, "coordwatch": cmd_coordwatch,
    "coords": cmd_coords, "dim": cmd_dim, "export": cmd_export,
    "serverfiles": cmd_serverfiles, "fetch": cmd_fetch, "tree": cmd_tree,
    "db": cmd_db, "meta": cmd_meta, "history": cmd_history,
    "macro": cmd_macro, "run": cmd_run,
    "repeat": cmd_repeat, "ts": cmd_ts, "json": cmd_json, "b64": cmd_b64,
    "hex": cmd_hex, "hash": cmd_hash, "uuid": cmd_uuid, "set": cmd_set,
    "config": cmd_config, "clear": cmd_clear,
    "about": cmd_about, "exit": None, "quit": None,
}

def dispatch(line: str):
    line = line.strip()
    if not line or line.startswith("#"):
        return
    HISTORY.append(line)
    parts = line.split()
    name, argv = parts[0].lower(), parts[1:]

    if name in ("exit", "quit"):
        return "EXIT"
    fn = COMMANDS.get(name)
    if not fn:
        bad(f"unknown command: {name} (try 'help')")
        return
    try:
        fn(argv)
    except KeyboardInterrupt:
        warn("interrupted")
    except Exception as e:
        bad(f"{type(e).__name__}: {e}")

# ────────────────────────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────────────────────────

def show_logo():
    print(LOGO)

def main():
    ensure_dirs()
    cfg_load()
    show_logo()
    meta_load()

    while True:
        try:
            prompt = c("2b2tpe", C.BCY) + c(" > ", C.D)
            if SESSION.alive:
                prompt = c("* ", C.BGR) + prompt
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if dispatch(line) == "EXIT":
            break

    if SESSION.alive:
        SESSION.stop()
    print(c("  bye", C.D))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
