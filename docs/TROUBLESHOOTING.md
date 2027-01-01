# Troubleshooting

### 1. Browser shows `404 Not Found` at `/cgi-bin/status.sh`
- Your ODU's `lighttpd` / web server config must map `/cgi-bin/` to the directory where `jmanager.cgi` was installed (for `JODU52040`, `/data/lighttpd/lighttpd_RTL030x.conf` maps `/cgi-bin/(tel|status)\.sh` to `/data/lighttpd/cgi-bin/`).
- Make sure the installed file has execute permission (`chmod 0755`) and matches the owner expected by `lighttpd` (UID `1000` / `system` on `JODU52040`).

### 2. HTTPS certificate warning on `https://192.168.225.1`
- Embedded ODUs ship with a self-signed certificate for local management. Click **Advanced -> Proceed** in your browser once.
- Speedtest downloads/uploads connect externally to valid TLS-certified public servers (`*.prod.hosts.ooklaserver.net:8080` or `locate.measurementlab.net`), so those external probes still validate normally.

### 3. Speedtest says "No local Ookla server enabled browser CORS here"
- Many ISP-hosted Ookla servers restrict browser cross-origin (`CORS`) headers.
- JManager automatically switches or lets you select **M-Lab NDT7 (10s WebSocket)**, which runs natively over `wss://` in every modern desktop and mobile browser without CORS blocks or any binary on the ODU.

### 4. Browser speedtest shows different speeds than ODU's Live Throughput card
- On Qualcomm `SDXPrairie` (`JODU52040`) firmware, Jio's native `/restful/lte/throughput` counter reports ~**2.0–2.3×** actual wire bytes (summing internal IPA/modem counters), and hardware offload traffic bypasses Linux `/proc/net/dev` counters.
- Because of that, JManager measures **Speedtest** throughput directly from actual browser socket/XHR byte counters (and uses `ethtool`/browser timing), NOT `/restful/lte/throughput`.

### 5. Locked PCI caused loss of internet connection
- Locking a PCI prevents automatic failover if that tower/sector goes down for maintenance.
- Open the **Band & PCI Locking** tab and click **Unlock (Auto Cell Selection)**, or run over Telnet/ADB:
  ```sh
  uci_restful -r /restful/lte/nr5g_cell_lock PUT '{"enable":"0","pci":"0","earfcn":"0","band":"78"}'
  ```

### 6. Switched to EoGRE or Bridge Mode and lost `192.168.225.1`
- In **EoGRE** mode, IPv4 LAN management stops and the ODU is typically reachable over IPv6 (e.g., `[fd53:7cb8:383::1]`) or via USB ADB.
- You can restore **Router Mode (`1`)** via USB ADB:
  ```sh
  adb shell "uci_restful -r /restful/CoreM/opmode PUT '{\"mode\":\"1\",\"bridge_type\":\"1\",\"mac\":\"\"}'"
  ```
