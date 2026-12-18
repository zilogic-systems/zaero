# Zaero

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Platform: Linux](https://img.shields.io/badge/platform-linux-lightgrey.svg)

Zaero is a Python-based test automation framework (TAF) for networking
devices such as access points, routers, Wi-Fi mesh nodes and wireless
clients. It manages the testbed — device connections, client control,
packet capture and power control — so that test cases only have to
describe what to test.

Zaero is developed by [Zilogic Systems](https://zilogic.com).

## Motivation

Testing a Wi-Fi standalone ap and mesh manually means configuring a controller and several
extenders, connecting Linux and Android clients, capturing frames and
checking the results across many devices, repeatedly. Zaero
automates this.

Most test frameworks treat the device under test as a black box. Zaero is
built for **grey-box testing**: it knows the platform it is testing and
picks the right middleware and system commands for it, so a test can verify
behaviour at the stack level, not only at the user interface.

Zaero is split into three layers. The Infra layer sits between the test
cases and the platform plugin, so testbed handling stays independent of any
one platform:

<p align="center">
  <img src="docs/images/zaero_architecture.png" alt="Zaero software architecture: Test Case layer, Infra layer, Platform layer, Test-Bed" width="420">
</p>

| Layer | What it provides | Where it lives |
|---|---|---|
| Infra | Testbed management, reused as-is on every platform | This repository |
| Platform | Feature-wise Python modules for one platform (OS) | A ZaP plugin repository (`<Name>-ZaP`) |
| Test Case | Functional and protocol test cases for that platform | Next to the Platform layer |

The Infra layer is loosely coupled to the other two through a plugin
architecture, so one Zaero installation can drive several platforms. When
two platforms use the same data elements and commands, they can share the
same Platform and Test Case layers.

### Evolution: From Pitstop to Zaero

Zilogic first built this framework as **Pitstop**. Pitstop had three
layers:

- **Mapper** — the API used by test cases (database, connection,
  interface, radio, client, traffic generator).
- **Bridge** — modules that route each call to the right core component
  (database, connection and platform modules).
- **Core** — the testbed database and config, the SSH/ADB/serial
  connection drivers, and the feature modules for every supported platform
  (interface, radio, traffic).

<p align="center">
  <img src="docs/images/pitstop_architecture.jpg" alt="Pitstop architecture: Mapper, Bridge and Core layers" width="650">
</p>

In Pitstop, the code for every platform lived inside the framework core,
so adding or changing a platform meant changing the framework itself.
Zaero keeps the same Mapper/Bridge/Core design (`zaero/map`,
`zaero/bridge`, `zaero/utils`) but moves the platform-specific code out
into **ZaP plugins**. A plugin is a separate Python package that is
loaded at runtime with `configure_platform()`, so new platforms can be
added without touching Zaero.

### Testbed

Zaero drives the testbed from a test server over the control path: the
devices under test (DUT) and test clients through a switch, Android clients
over ADB through a USB hub, power through a PDU, and a sniffer for packet
capture.

<p align="center">
  <img src="docs/images/automation_setup.jpg" alt="Automation setup" width="750">
</p>

### Standalone AP

<p align="center">
  <img src="docs/images/standalone_ap.jpg" alt="Zaero for a standalone AP" width="750">
</p>

### Mesh network

<p align="center">
  <img src="docs/images/mesh_network.jpg" alt="Zaero for a mesh network" width="750">
</p>

## Features

- One `zaero` library with a flat, device-agnostic API — the same call works
  on a mesh node, a Linux client or an Android client.
- Test-framework agnostic: use it from pytest, Robot Framework (every method
  is also a Robot keyword), unittest or a plain Python script.
- Connections over SSH (with SSH tunnelling through another device), ADB
  and serial, selected per device from the testbed config.
- Client control: Wi-Fi connect and disconnect, IP address, radio and
  interface state, SSID and BSSID visibility, channel and bandwidth.
- Packet capture with `tcpdump` with download of the capture files.
- iperf3 traffic generation.
- PDU (power) control: the built-in Zilogic PDU, or any PDU through a plugin.
- Web GUI automation with Playwright.
- Runtime-pluggable platforms: a ZaP plugin is installed as a normal Python
  package and loaded with `configure_platform()`.
- YAML testbed description, merged from several files, e.g. Zaero's
  `infra.yaml` and the plugin's `platform.yaml`.
- Standalone AP and mesh network testbeds.

## Installation

Zaero needs Python 3.10+ and pip, on Linux.

```bash
git clone https://github.com/zilogic-systems/zaero.git
cd zaero
python3 -m pip install build
python3 -m build
python3 -m pip install dist/zaero-*-py3-none-any.whl
```

For the web GUI keywords, install the Playwright browsers:

```bash
playwright install --with-deps
```

### Plugin

Platform support comes from ZaP plugins (`<Name>-ZaP`, Python package
`<plugin>`), installed the same way as Zaero:

```bash
git clone <ZaP plugin repository URL>
cd <Name>-ZaP
python3 -m build
python3 -m pip install dist/<plugin>-*-py3-none-any.whl
```

## Usage

Copy the testbed template into your config directory and fill in your
devices (IP addresses, credentials, connection type, …):

```bash
mkdir -p config && cd config
python3 -m zaero init_config        # creates infra.yaml
```

Then drive the testbed from Python or pytest:

```python
from zaero import zaero

z = zaero()
z.initialize_database("./config")                     # loads every .yaml/.json in the directory
z.configure_platform("linux", external=False)         # built-in platform
z.configure_platform("<plugin>")                      # ZaP plugin
for device in z.get_testbed_devices():
    z.connect_with_device(device)

ip = z.get_client_ipv4("controller_lan_client_1")
z.ping_ipv4("controller_lan_client_1", "8.8.8.8", 4)
```

or from Robot Framework:

```robotframework
*** Settings ***
Library    zaero

*** Test Cases ***
Client Gets An IP Address
    Initialize Database    ./config
    Configure Platform     linux    external=False
    Connect With Device    controller_lan_client_1
    ${ip}=    Get Client Ipv4    controller_lan_client_1
```

## Documentation

The documentation covers the architecture of Zaero, how to install and
configure it, how to write tests with any framework, how to add a new
platform or ZaP plugin, and the full API reference.

## Table of Contents

- [Overview](docs/index.md)
- [Architecture](docs/architecture.md)
- [Getting Started](docs/getting_started.md)
  - Choosing a test framework
  - Robot Framework, pytest and plain Python
- [Development](docs/development.md)
  - Adding a platform
  - Writing a keyword module
  - Using Zaero from a new test framework
- [Keyword Reference](docs/reference/keywords.md)
- [Python API Reference (PDF)](docs/zaero-python-api.pdf)
- [ZaP Plugin Integration](docs/integration/zap_plugin_integration.md)

## License

Distributed under the terms of the Apache License 2.0, Zaero is free and
open source software.
