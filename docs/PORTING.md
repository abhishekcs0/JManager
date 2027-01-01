# Porting JManager to Other Cellular ODU Devices

JManager separates the **UI & core CGI router** (`src/core.pl` + `src/frontend.html`) from **hardware-specific telemetry/control commands** (`profiles/<device>.pl`). You do **not** need to rewrite HTML, CSS, or JavaScript to port JManager to another Linux-based ODU or CPE.

---

## Architecture Overview

```
profiles/<your_device>.pl   ──┐
src/core.pl                 ──┼──▶ python3 scripts/build.py --profile <your_device> ──▶ dist/jmanager.cgi
src/frontend.html           ──┘
```

1. **`%PROFILE`**: Device branding (`name`, `vendor`, `soc`), optional `/data/data_persist/boot_restore.sh` path, optional Ookla CLI path (used only for `-L -f json` server discovery — M-Lab NDT7 requires no binary), optional `at_dev` AT character device path for SMS (e.g. `'/dev/smd7'` or `'/dev/ttyUSB2'`), `iface_regex`, and regional band/ARFCN quick presets.
2. **`%FEATURES`**: Capability flags (`0` or `1`, including `sms`, `pci_lock`, `band_lock`, `lan_settings`, etc.). Setting any flag to `0` disables the corresponding CGI endpoint **and** automatically hides that tab/card/button in the browser UI.
3. **`%THERMAL_META`**: Friendly names for `/sys/class/thermal/thermal_zone*/type` strings (`c <= -200°C` dummy zones are filtered out automatically).
4. **`adapter_get($key)` & `adapter_set($key, $json_payload)`**: Maps JManager's logical keys to your hardware's native CLI/daemon (`uci_restful`, OpenWrt `ubus`/`uqmi`, ModemManager `mmcli`, AT commands via `socat`, etc.).

---

## Step-by-Step Porting Guide

### 1. Copy the template profile
```bash
cp profiles/template_custom.pl profiles/my_odu.pl
```

### 2. Probe your hardware on-device
Log into your target ODU via SSH/Telnet/ADB and inspect:
- **Thermal zones:**
  ```sh
  grep -H . /sys/class/thermal/thermal_zone*/type /sys/class/thermal/thermal_zone*/temp
  ```
- **Network interfaces:**
  ```sh
  cat /proc/net/dev
  ```
  Update `iface_regex` in `%PROFILE` (e.g., `rmnet_data\d+|wwan\d+|eth\d+|br-lan`).
- **Web server CGI directory & Perl version:**
  ```sh
  perl -v
  cat /etc/lighttpd/*.conf /etc/config/uhttpd 2>/dev/null
  ```
  *(Note: `src/core.pl` uses only Perl 5 built-in functions — no CPAN modules required.)*

### 3. Implement `adapter_get($key)`
Your `adapter_get($key)` function must return a JSON string formatted as:
```json
{"Status":"ok","Result":{ ... }}
```
(or `{"Status":"unsupported","Result":{}}` for fields your modem does not expose — the UI renders `—` cleanly).

Key logical endpoints consumed by the UI:

| Logical `$key` | Used For | Key fields in `"Result"` |
| --- | --- | --- |
| `sa` | 5G SA serving RF | `type`, `pci`, `band`, `bandwidth`, `dl_arfcn`, `ul_arfcn`, `rsrp`, `rsrq`, `sinr`, `signal_strength`, `cell_id`, `tac`, `pusch_tx_power` |
| `sa_ex` | 5G L1/MAC details | `mimo_dl`, `mimo_ul`, `modulation_dl`, `mcs`, `cqi`, `rank`, `bler_dl`, `resource_block`, `beam_id` |
| `rrc` | RRC state | `nr_rrc_state` (`"1"` = connected) |
| `status` | SIM & registration | `attach_status` (`"1"` = online), `sim_status` (`"1"` = ready), `network_name`, `plmn_name`, `tech_status` |
| `neighbors` | Visible towers | `data`: `[{"serving_status":"1","pci":"...","arfcn":"...","rsrp":"...","rsrq":"...","signal_strength":"Good"}]` |
| `throughput` | Byte counters | `rx`, `tx` (cumulative bytes; if omitted, UI falls back to `/proc/net/dev`) |
| `wan4` / `wan6` | WAN IP/DNS/uptime | `ifname`, `ip`, `netmask`, `gateway`, `primary_dns`, `secondary_dns`, `connect_time` |
| `lan_cfg` / `lan_dhcp` | LAN/DHCP config | `ipaddr`, `netmask`, `mtu` / `enable`, `startip`, `endip`, `lease` |
| `clients` | LAN clients table | `data`: `[{"name":"...","ip":"...","v6ip":"...","mac":"...","rx":0,"tx":0,"isblocked":"0"}]` |

#### Example: Wrapping OpenWrt `uqmi` or `mmcli`
Inside `adapter_get($key)`:
```perl
if ( $key eq 'sa' ) {
    my $sig = run_cmd( 'uqmi', '-d', '/dev/cdc-wdm0', '--get-signal-info' );
    my ($rsrp) = $sig =~ /"rsrp"\s*:\s*(-?\d+)/;
    my ($snr)  = $sig =~ /"snr"\s*:\s*(-?\d+(?:\.\d+)?)/;
    return sprintf(
        '{"Status":"ok","Result":{"type":"5G_SA","rsrp":"%s","sinr":"%s"}}',
        $rsrp // '0', $snr // '0'
    );
}
```

### 4. Disable unsupported features in `%FEATURES`
Any capability set to `0` hides its navigation tab, dashboard shortcuts, and blocks its POST endpoint safely.

### 5. Build, test, and deploy
```bash
python3 scripts/build.py --profile my_odu
python3 scripts/install_telnet.py --host 192.168.1.1 --profile my_odu --target-cgi /www/cgi-bin/jmanager.cgi --cgi-uid -1
```

If you port JManager to a new device, please consider opening a Pull Request under `profiles/`!
