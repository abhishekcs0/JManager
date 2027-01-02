> [!CAUTION]
> **HARDWARE COMPATIBILITY & BRICK RISK WARNING**
>
> JManager has **ONLY** been tested live on:
> - **Device:** **Jio JODU52040** (Askey `RTL030x` / Qualcomm `SDXPrairie`)
> - **Hardware Revision:** **`HW_V1.3`**
> - **Firmware Version:** **`JODU52040_REL_07_27_00_S`**
>
> Do **not** blindly run unmodified profiles on other Jio ODU/IDU models, other hardware revisions, or different firmware builds. While JManager runs as an add-on CGI script and does not overwrite the OEM web UI (`/`), modifying cellular locks, LAN operating modes (Bridge / EoGRE), or reboot settings can disconnect LAN access or break WAN connectivity until recovered via USB ADB or factory reset. **You are solely responsible for anything you run on your hardware.**

> [!WARNING]
> **AI-ASSISTED ("VIBECODED") PROJECT NOTICE**
>
> This project was built iteratively with AI coding assistance and live hardware testing. Review the code (`profiles/`, `src/`, `scripts/`) before deploying it to your own unit, keep a backup/ADB recovery path ready, and assume no warranty of any kind.

# JManager — Portable 5G Cellular ODU Web Console

**JManager** is a fast, mobile-friendly, single-file CGI management console for rooted Linux/Qualcomm cellular Outdoor Units (ODUs). It runs cleanly alongside your router's OEM web interface (without modifying `/` or stock web server routes) and uses a **profile-based adapter architecture** so developers can port it cleanly to other ODU models.

---

## Video Demonstration

[![Watch JManager 1080p Video Showcase on YouTube](docs/demo_thumb.png)](https://youtu.be/4R2J-PA2xiI)

**▶ Watch Full 1080p Showcase (74s with Ambient BGM):** [**YouTube (`1080p`)**](https://youtu.be/4R2J-PA2xiI) · [**Google Drive Mirror**](https://drive.google.com/file/d/1XloE2MtYzodDKVabF5_gxj9edZYBtm9s/view?usp=sharing)

*Showcases mobile-first Light Mode default, Privacy Mask & Dark Mode comparison, outdoor Cell Scanner + PCI Locking, hardware-offloaded Ookla Speedtest, native on-device VoWiFi Calling & SMS (`jodu-ims`), SoC thermals, LAN modes, dual-column desktop UI, and safe 1-click WebUI uninstall.*

---

## Features

- **Matte Responsive Dashboard (Desktop & Mobile Ready):**
  - **Light Mode by default** with one-click **Light / Dark theme** toggle (persisted per browser) and **PII privacy mask** (`IMEI`, `IMSI`, `ICCID`, `MSISDN`, `Serial`, `WAN IPv6`).
  - Clean two-column desktop view (`Home` telemetry + `Device Information`) that adapts smoothly to mobile phone screens at `100%` zoom without horizontal overflow.
- **5G Radio, Cell Scanner & Antenna Alignment:**
  - Live `RSRP`, `RSRQ`, `SINR`, `MIMO`, `MCS`, `CQI`, `BLER`, `NR-ARFCN`, `PCI`, and `CA` status.
  - Peak-hold alignment tracker with optional **Web Audio pitch tone** (`Beep`) for aiming outdoor CPEs.
  - Neighbor cell table with one-click prefill into **PCI Cell Locking** (`5G NR` PCI/ARFCN lock; Band Locking is disabled by default via `band_lock => 0` in [`jodu52040.pl`](profiles/jodu52040.pl) for safety against modem bricking).
- **Hardware-Offloaded Speedtest (No ODU CPU Bottleneck):**
  - **Ookla Pass-Through:** Automatically probes nearby `*.prod.hosts.ooklaserver.net:8080` HTTPS/CORS servers from your browser for a sustained **12s Download (6-stream)** + **12s Upload (4-stream HTTP/1.1)** test through the ODU's hardware NAT offload (avoiding the ~125 Mbps single-core ODU CPU ceiling).
  - **M-Lab NDT7 Fallback:** Built-in 10s `wss://` WebSocket download + upload test requiring **zero** binaries on the ODU.
- **LAN Settings & Operating Modes:**
  - Switch between **Router (`NAT + DHCP`)**, **Bridge (`Auto` or `Manual MAC`)**, and **EoGRE** with safety confirmation prompts.
  - Edit LAN IPv4/Netmask/MTU, DHCP pool/lease/domain, custom DNS, restart LAN stack, and view read-only DHCPv6/RADVD state.
- **VoWiFi Calling & SMS Inbox (`jodu-ims` + AT PDU Fallback):**
  - Integrates with the native on-device [`jodu-ims`](https://github.com/abhishekcs0/jodu-ims) Go daemon (`127.0.0.1:8781`) for 24/7 VoWiFi SMS send/receive and displays live IMS registration + LAN SIP credentials (`192.168.225.1:5060` UDP) for Zoiper / Linphone with zero PC dependency.
  - Falls back cleanly to AT 3GPP PDU SMS (`ME` + `SM`, GSM-7 / UCS-2 multipart, and `AT+CGSMS` domain switching) when `ims_api` is absent or offline, gated cleanly by `$FEATURES{'sms'}` and `$FEATURES{'vowifi'}`.
- **Thermals, Diagnostics & User Management:**
  - Live SoC thermal zones (automatically filtering dummy `-273°C` sensors), CPU/RAM usage, connected LAN clients, and Session/Today/Monthly data usage.
  - Built-in `ping`, `ping6`, `nslookup`, `traceroute`, `traceroute6`, routing tables, **Scheduled Auto Reboot** (`Never` / `Everyday` / `Weekly` / `Monthly`), Network Health Monitor toggle, and confirmed manual reboot.

---

## Beginner-Friendly Installation Guide (`JODU52040`)

> [!NOTE]
> **Start with [`JODU52040-toolkit`](https://github.com/abhishekcs0/JODU52040-toolkit) first:** JManager assumes you have already unlocked Telnet/ADB, disabled ACS/FOTA, and enabled `/cgi-bin/` routing using our initial setup toolkit.
>
> **One-Command Install (Includes VoWiFi Calling & SMS + Zero Forced Locks):** Running Option A/B/C below automatically builds JManager, downloads and starts [`jodu-ims`](https://github.com/abhishekcs0/jodu-ims) (`v1.0.0`) on your ODU with reboot persistence (no separate script needed), and leaves your existing PCI/band lock state untouched (automatic unless already locked).

### Prerequisites

1. **Initial Setup Toolkit Completed ([`JODU52040-toolkit`](https://github.com/abhishekcs0/JODU52040-toolkit)):**
   - Exposes Telnet (`:23`), persistent ADB, ACS/FOTA guards, and `/cgi-bin/` routes without modifying stock `/`.
2. **Python 3** on your PC:
   - **Windows:** [python.org/downloads](https://www.python.org/downloads/) (check **"Add python.exe to PATH"**).
   - **Linux:** `sudo apt install python3`
   - **macOS:** `brew install python3`
   *(Pure Python standard library — no `pip install` needed. PC needs temporary internet access on first run to fetch the `jodu-ims` release binary, or pass `--skip-ims` for WebUI only.)*

### Step 1 — Download JManager
```bash
git clone https://github.com/abhishekcs0/JManager.git
cd JManager
```
*(Or click **Code -> Download ZIP** and extract it.)*

### Step 2 — Install onto the ODU

Choose **one** of these methods:

#### Option A: Install over LAN Telnet (Recommended)
Make sure your PC is connected to the ODU's LAN (`192.168.225.1` default):
```bash
python3 scripts/install_telnet.py --host 192.168.225.1
```
*(Enter your configured Telnet `root` password when prompted. Automatically builds `dist/jmanager.cgi`, verifies SHA-256 and `perl -c` on the ODU, backs up any existing non-JManager file at `/data/lighttpd/cgi-bin/status.sh`, installs atomically, installs + starts + persists `jodu-ims` for VoWiFi Calling & SMS — while also upgrading older toolkit `boot_restore.sh` / `boot_guard.sh` hooks with systemd Telnet/SSH supervision and post-powercut IPv4/CLAT auto-heal — and checks HTTPS connectivity.)*

#### Option B: Install over USB ADB
With USB ADB connected (`adb devices` shows your device):
```bash
python3 scripts/install_adb.py
```
*(Installs both JManager WebUI and `jodu-ims` VoWiFi/SMS daemon over ADB.)*

#### Option C: Windows Interactive Launcher
Double-click **`run_install.bat`** and choose **Telnet (`1`)** or **USB ADB (`2`)**.

#### Option D: Standalone Linux / OpenWrt ODU (`scp`)
```bash
python3 scripts/build.py --profile jodu52040   # or your custom profile
scp dist/jmanager.cgi scripts/install_local.sh root@<ODU_IP>:/tmp/
ssh root@<ODU_IP> "cd /tmp && sh install_local.sh /www/cgi-bin/jmanager.cgi ./jmanager.cgi"
```

### Step 3 — Open JManager
Open in any desktop or mobile browser:
```text
https://192.168.225.1/cgi-bin/status.sh
```
*(Accept the router's self-signed HTTPS certificate prompt on first visit.)*

*(Optional)* For **Ookla** CORS server discovery in `?json=st_servers`, place the official ARMv7 static Ookla `speedtest` CLI at `/data/data_persist/bin/speedtest` on your ODU (never bundled in this repo for licensing reasons). Without it, JManager automatically uses **M-Lab NDT7**.

### Uninstall / Rollback
**Option 1 — Directly from the JManager WebUI (Recommended):**
- Open **User Mgmt & Reboot** -> click **Uninstall JManager…** -> type `UNINSTALL` to confirm.
- Restores your `.bak` file if one existed (or cleanly deletes JManager's CGI script, persistent copies, and `/tmp/jm_*` cache) while leaving your toolkit setup intact: stock OEM WebUI (`/`), ACS/FOTA guards, persistent Telnet/ADB, network/5G settings, and `/data/data_persist/ims/` stay untouched.

**Option 2 — From CLI (via `adb shell` / `telnet` / `ssh`):**
```sh
sh scripts/uninstall.sh /data/lighttpd/cgi-bin/status.sh
```
*(Optional: to also remove the standalone VoWiFi/SMS daemon + stored SMS history, run `systemctl stop jodu-ims 2>/dev/null; rm -rf /data/data_persist/ims` on the ODU.)*

---

## Porting to Other ODU Models

Want to run JManager on another OpenWrt / Qualcomm / Fibocom / Quectel ODU?
All device-specific code lives cleanly inside **`profiles/<device>.pl`** and feature capability flags (`%FEATURES`):
- Read **[`docs/PORTING.md`](docs/PORTING.md)** to build your own profile from [`profiles/template_custom.pl`](profiles/template_custom.pl) in minutes.
- Run offline build & dual-profile verification anytime:
  ```bash
  python3 tests/verify_repo.py
  ```

---

## Trademarks, Third-Party Services & Legal Notice

- **JManager** is an independent, clean-room community management UI. All HTML, CSS, JavaScript, SVG icons, Perl core logic, and install tooling in this repository were written specifically for this project. No OEM firmware blobs, copyrighted web bundles, or third-party proprietary binaries are distributed here.
- Any references to **Jio / JODU52040**, **Qualcomm**, **Ookla**, or **M-Lab** are strictly factual compatibility/integration descriptions. Those trademarks belong to their respective owners and imply no affiliation or endorsement.

## License

Copyright (C) 2026 `abhishekcs0`.

Licensed under the **GNU General Public License v3.0** — see [`LICENSE`](LICENSE) for full terms:
- You may fork, study, modify, and contribute back freely.
- Redistributions and derivative works **must preserve copyright/attribution notices**, **document modifications**, and remain licensed under **GPL-3.0** with source available.
