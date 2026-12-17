![OVERCLOCK by STAR Labs — Engineered for Performance.](website/public/brand.svg)

# OVERCLOCK™ for FiveM

**0.3.0 · Development preview** &nbsp; / &nbsp; Windows x64 &nbsp; / &nbsp; Server-side only

OVERCLOCK is a STAR Labs research project exploring how much CPU time FiveM servers spend on routine work. It tests changes to FXServer’s C++ event dispatch, Lua callback handling and numeric configuration reads. Players use their existing FiveM client.

[Explore the measurements](#what-we-measured) · [Run the website](#run-the-website) · [Architecture](docs/ARCHITECTURE.md) · [Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md)

> **First preview.** This repository contains developer tools, the website and selected measurement data. It does not ship a ready-to-install server, restricted patches or third-party game assets. Production use and commercial redistribution have not been cleared.

## What we measured

The clearest result came from a narrow question. How long does it take to read the numeric setting `00000123` 130,000 times? The experimental parser took **20.54% less time** across four paired starts. The 95% interval for the reduction was **16.94–24.14%**. Each pair compared two builds of the same scripting component.

<p align="center"><img src="website/public/signal.svg" width="510" alt="Median times for reference G and parser H in milliseconds. 62.5 versus 48.5, 61 versus 49.5, 62 versus 48, 60 versus 49."></p>

[Per-process medians](website/public/data/matrix-20261217-131335/summary.csv) · [Statistical method](benchmarks/analyse.py) · [All 46 metrics as JSON](website/public/data/results.json)

| Scenario | Reference | Candidate | Evidence |
| --- | ---: | ---: | --- |
| [Lua scheduler · 10,000 events](website/public/data/matrix-20261217-100724/summary.csv) | 55.5 ms | 43 ms | B → C · one clean pair |
| [C++ dispatch · 10,000 events](website/public/data/matrix-20261217-100724/summary.csv) | 55.5 ms | 52 ms | B → D · one clean pair |
| [FXServer CPU · 1,200 ESX steps](website/public/data/rp-20261217-102422/process.csv) | 8.42 s | 7.47 s | A → E · 11.3% lower |
| [FXServer CPU · 3,600 ESX steps](website/public/data/rp-20261217-125354/process.csv) | 29.03 s | 22.64 s | A → E · 22.0% lower |
| [Database P99 · 3,600 steps](website/public/data/rp-20261217-125354/latency.csv) | 14 ms | 16 ms | A → E · slower |
| [Hitch warnings · 3,600 steps](website/public/data/rp-20261217-125354/process.csv) | 0 | 0 | No difference |

**How to read the table.** A is stock FXServer. B is a reference rebuild. C and D isolate one change each. E combines the original Lua and dispatch changes. The G/H parser experiment is separate. The effects cannot be added together.

Measurements date from **0.2.0-dev**, 17 December 2026, FXServer 38435, Windows 11 x64, Ryzen 5 7600 and RTX 3060. The ESX tests used MariaDB and 128 simulated records on one computer. They do not establish multiplayer capacity, better tick times or fewer hitches.

### What happened on the client?

One [1920 × 1080 capture pair](website/public/data/client-results.csv) averaged 95.14 versus 109.19 FPS with a fixed camera and 118.05 versus 128.65 FPS in motion. FiveM changed builds before A and crashed on the first reconnect to E. A restart succeeded. Cache state and background work differed. **No causal FPS improvement is established.**

[Full lab report (DE)](docs/PHASE2.md) · [Client procedure (DE)](docs/CLIENT.md) · [Known issues (DE)](docs/KNOWN_ISSUES.md)

## Run the website

With Node.js 24 or newer and npm installed, run these commands from the repository root.

```sh
npm ci --prefix website
npm run build --prefix website
npm run preview --prefix website -- --host 127.0.0.1 --port 4173
```

Open [the local preview](http://127.0.0.1:4173/). The single-page site follows your browser language (German or English). Use the language switcher to override it. Select **Benchmarks**, choose a workload and switch metrics. Each view links to the CSV behind it. The site builds from the included snapshot without a FiveM installation. See [website maintenance](docs/WEBSITE.md).

## Build and test the tools

Use Windows x64, a Rust toolchain supporting edition 2024, Python 3.14 and PowerShell.

```powershell
cargo build --release --locked
python -m pip install -r benchmarks/requirements.txt
python -m unittest discover -s tests
python benchmarks/inspect_resources.py benchmarks/scenarios/probe
```

The scanner reads local resources. Live trials require a separately licensed lab and the matching local components. See [setup](docs/INSTALLATION.md) and [native build notes](docs/BUILD.md) before running server commands.

| Location | Purpose |
| --- | --- |
| [src](src/) | Rust scheduler builder, hash checks and restore logic |
| [native](native/) | C++ microbenchmarks and internal build recipes |
| [benchmarks](benchmarks/) | Test controller, analysis, exporter and [Lua scenarios](benchmarks/scenarios/) |
| [tests](tests/) · [scripts](scripts/) | Offline checks and Windows lab setup |
| [website](website/) · [docs](docs/) | Static product site, evidence and engineering notes |

## Project boundaries

FiveCore publishes [vendor measurements](https://fivecore.net/) for a different build and workload. STAR Labs has not conducted a controlled head-to-head comparison. See [research notes](docs/RESEARCH.md).

OVERCLOCK is an independent STAR Labs project with no affiliation to Rockstar Games, Cfx.re or FiveM. No general reuse license has been granted. Review the [rights and third-party notices](LICENSE.md) before redistribution.

[Report an issue](https://github.com/Eministar/overclock/issues) · [Release history](https://github.com/Eministar/overclock/releases)
