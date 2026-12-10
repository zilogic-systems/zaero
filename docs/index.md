# Zaero

Zaero is a Python-based test automation framework targeted at testing
networking devices — Access Points, Routers, Mesh/Extender nodes and their
wireless/wired clients (Linux, Android, and beyond).

It is delivered as a single, **test-framework-agnostic** Python library
(`zaero`) that exposes a flat, device-agnostic set of keywords (APIs) —
`Get Client Ipv4` / `get_client_ipv4()`, `Set Ssid` / `set_ssid()`,
`Ping Ipv4` / `ping_ipv4()`, `Pdu On` / `pdu_on()`, and so on — that work
identically whether the target device is an OpenWrt/RDK-B access point, a
Linux WLAN client, or an Android client.

Because every keyword is a plain Python method, zaero is not tied to any one
test runner. The same library can be used from:

| Test framework | How zaero is used |
|---|---|
| [Robot Framework](https://robotframework.org/) | `Library    zaero` — methods appear as keywords (`Get Client Ipv4`) |
| [pytest](https://pytest.org/) | `from zaero import zaero` in a fixture — methods are called directly (`get_client_ipv4()`) |
| `unittest`, Behave, or another Python-based framework | Same as pytest: create one `zaero` object in setup and call its methods |
| Plain Python scripts / IPython | Same as pytest, without a runner — useful for ad-hoc testbed exploration |

## Motivation

Wi-Fi/mesh test-beds are heterogeneous by nature: the same test case
("connect a client to an SSID and check the RSSI") has to run unmodified
against an OpenWrt AP, an RDK-B mesh extender, a Linux laptop and an Android
phone — each with a completely different command set (`nmcli` vs `wpa_cli`
vs `uci`) and a different transport (SSH, ADB, serial).

Zaero addresses this by separating **what a test wants to do** (the keyword)
from **how a specific platform does it** (the platform plugin), and from
**how the framework reaches the device** (the connection driver). See
[Architecture](architecture.md) for how these layers fit together.

## Features

- A single Python library (`zaero`), usable from any test framework, that
  aggregates keywords for client management, connections, radios, ping,
  packet sniffing/capture and PDU (power) control.
- **Template ABCs** (`zaero/base/`) define the stable contract a platform
  must implement (client ops, radio ops, ping, ADB).
- **Platform plugins** (`zaero/linux/`, `zaero/android/`, and any
  out-of-tree package) implement those templates for a concrete OS/device
  family.
- A **connection layer** (`zaero/utils/ssh_interface.py`,
  `adb_interface.py`, `serial_interface.py`) that abstracts SSH (with
  multi-hop tunnelling), ADB and serial transports behind one small API.
- A YAML/JSON-backed **testbed database** (`Initialize Database`) that maps
  device names to platform, connection type, credentials and per-device
  options — read by every keyword via `device` name, never hard-coded.
- **Runtime-pluggable platforms** — `Configure Platform <name>` can load a
  platform class from inside zaero or from any separately installed Python
  package, and hot-patches it into the running `zaero` library (whichever
  framework is driving it).
- **Framework-agnostic** — keywords are plain Python methods, so the same
  library works from Robot Framework, pytest, `unittest`, Behave, plain
  scripts or IPython. The test framework is a choice of the test project,
  not of zaero.

## Installation

```bash
git clone https://github.com/zilogic-systems/zaero.git
cd zaero

python3 -m pip install build
python3 -m build

cd dist/
python3 -m pip install zaero-<version>-py3-none-any.whl

playwright install --with-deps
```

See [Getting Started](getting_started.md) for generating a testbed
configuration and running your first keywords.

## Documentation

- [Getting Started](getting_started.md) — install, generate a testbed
  config, run keywords from the test framework of your choice (Robot
  Framework, pytest, other Python frameworks or plain Python).
- [Architecture](architecture.md) — the base/platform/bridge/map/utils
  layering and the runtime plugin-loading mechanism.
- [Development](development.md) — how to add a new platform, a new
  keyword module, a new connection type, or a new base template.
- [Keyword Reference](reference/keywords.md) — every keyword exposed by
  the `zaero` library, grouped by category.

## Author

Zilogic Systems
