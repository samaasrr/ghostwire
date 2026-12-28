
# GHOSTWIRE

[![Continuous Integration](https://github.com/samaasrr/ghostwire/actions/workflows/ci.yml/badge.svg)](https://github.com/samaasrr/ghostwire/actions/workflows/ci.yml)

A desktop network intelligence and security analysis workstation
built with Python, PySide6, and Scapy. Also able to be used aby many others.

GHOSTWIRE aims to provide a unified environment for packet inspection,
passive network discovery, traffic analysis, and evidence-driven
security investigations.

## Development status

GHOSTWIRE is currently in early development.

The desktop application foundation is implemented. Live packet
capture, protocol analysis, and threat detection are under development.

## Current functionality (with more to come hopefully)

- Native desktop application
- Resizable packet inspection workspace
- Modular application architecture
- Application configuration and rotating logs
- Automated regression tests
- Cross-platform continuous integration

## Roadmap

- [x] Application foundation
- [x] Desktop workstation
- [x] Automated testing and CI
- [ ] Network interface enumeration
- [ ] Live packet capture
- [ ] Protocol decoding
- [ ] Packet filtering
- [ ] Passive device discovery
- [ ] Network topology visualization
- [ ] Traffic analysis
- [ ] Rule-based threat detection
- [ ] Anomaly detection
- [ ] Security event investigation
- [ ] Local data persistence
- [ ] PCAP import and export
- [ ] Release packaging

## Technology stack

- Python 3.11+
- PySide6
- Scapy
- PyQtGraph
- pytest
- Ruff
- GitHub Actions

## Installation

Clone the repository:

```bash
git clone https://github.com/samaasrr/ghostwire.git
cd ghostwire
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux:

```bash
source .venv/bin/activate
```

Install the project:

```bash
python -m pip install -e ".[dev]"
```

Launch the application:

```bash
python -m ghostwire
```

## Development

Run the test suite:

```bash
python -m pytest -v
```

Check code quality:

```bash
python -m ruff check .
python -m ruff format --check .
```

## Platform support

The current application foundation is tested through GitHub Actions
on Windows and Ubuntu using Python 3.11 and 3.12.

Live capture compatibility and Kali Linux support have not yet
been validated but will be happening really soon.

## Responsible use

GHOSTWIRE is intended for defensive security research, network
troubleshooting, education, and authorized network monitoring.

Only inspect networks and traffic that you own or have explicit
permission to monitor. DO NOT TEST ON NETWEORKS THAT YOU ARE NOT ALLOWED TO TEST ON.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Distributed under the MIT License.
See [LICENSE](LICENSE) for details.
