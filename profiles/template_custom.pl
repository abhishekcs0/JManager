# ==============================================================================
# Device Profile Template: Generic Linux / OpenWrt / QMI / AT Cellular ODU
# ==============================================================================
# Copy this file to profiles/<your_device>.pl and customize:
#   1) %PROFILE   - Device branding, LAN IP hint, interface regex, band presets
#   2) %FEATURES  - Enable/disable UI tabs and actions (0 disables safely)
#   3) %THERMAL_META - Sensor zone names under /sys/class/thermal/
#   4) adapter_get() / adapter_set() - Connect to uqmi, mmcli, ubus, AT, etc.
#
# Build with: python3 scripts/build.py --profile template_custom

our %PROFILE = (
    id                => 'custom-odu',
    name              => 'Generic 5G ODU',
    vendor            => 'Community Port',
    soc               => 'Linux ARM/MIPS',
    title             => 'JManager — ODU Console',
    stock_ui_url      => '/',
    boot_restore_path => '',
    persist_paths     => [],
    ookla_cli_path    => '/usr/bin/speedtest',
    cli_home          => '/tmp/jm_cli_home',
    srv_cache         => '/tmp/jm_st_servers.json',
    iface_regex       => qr/^(?:rmnet_data\d+|rmnet_ipa\d+|wwan\d+|usb\d+|eth\d+|br-lan|bridge\d+)$/,
    arfcn_presets     => [ '634080', '632064' ],
    lte_bands         => [ '1', '3', '5', '7', '20', '28', '40', '41' ],
    plain_temp_zones  => [
        [ 'temp_zone0', '/sys/class/thermal/thermal_zone0/temp' ],
    ],
    at_dev            => '',                 # optional AT device path for SMS (e.g. '/dev/smd7' or '/dev/ttyUSB2')
    ims_api           => '',                 # optional local jodu-ims HTTP API (e.g. 'http://127.0.0.1:8781')
    access_hint_ip    => '192.168.1.1',
);

# Disable unsupported features here; the JManager UI hides disabled tabs cleanly.
our %FEATURES = (
    pci_lock         => 0,
    band_lock        => 0,
    cell_scanner     => 1,
    sms              => 0,
    vowifi           => 0,
    lan_settings     => 0,
    lan_restart      => 0,
    scheduled_reboot => 0,
    reboot           => 1,
    speedtest        => 1,
    thermals         => 1,
    diagnostics      => 1,
    guard_status     => 0,
    boot_restore     => 0,
    uninstall        => 1,
);

# Map /sys/class/thermal/thermal_zone*/type strings to friendly names
our %THERMAL_META = (
    'cpu-thermal' => [ 'CPU',   'core',  'Application processor thermal zone' ],
    'soc-thermal' => [ 'SoC',   'core',  'System-on-Chip main sensor' ],
    'mdm-thermal' => [ 'Modem', 'modem', 'Baseband modem thermal zone' ],
);

our %SAFE_DIAG_POST = (
    'ping'   => 'ping',
    'ping6'  => 'ping6',
);

our %SAFE_DIAG_GET = (
    'ping_result'  => 'ping_result',
    'ping6_result' => 'ping6_result',
    'router_v4'    => 'router_v4',
    'router_v6'    => 'router_v6',
);

my $_LAST_DIAG = '';

# Read adapter: return JSON formatted as {"Status":"ok","Result":{...}}
# Tip: return '{"Status":"unsupported","Result":{}}' for metrics your modem does not expose.
sub adapter_get {
    my ($key) = @_;

    # Example generic system fallbacks using standard Linux proc/sys files:
    if ( $key eq 'hostname' ) {
        my $hn = read_trimmed('/proc/sys/kernel/hostname') || 'odu';
        return '{"Status":"ok","Result":{"name":' . json_str($hn) . '}}';
    }
    if ( $key eq 'uptime_api' ) {
        my $up = read_trimmed('/proc/uptime');
        my ($s) = $up =~ /^(\d+)/;
        return '{"Status":"ok","Result":{"up_time":"' . ($s || 0) . '"}}';
    }
    if ( $key eq 'ping_result' || $key eq 'ping6_result' ) {
        my $last = read_file_str('/tmp/jm_diag_last.txt');
        return '{"Status":"ok","Result":{"result":' . json_str( $last || 'Run a ping check first.' ) . '}}';
    }
    if ( $key eq 'router_v4' ) {
        my $rt = run_cmd( 'ip', '-4', 'route', 'show' );
        return '{"Status":"ok","Result":{"route_table":' . json_str($rt) . '}}';
    }
    if ( $key eq 'router_v6' ) {
        my $rt = run_cmd( 'ip', '-6', 'route', 'show' );
        return '{"Status":"ok","Result":{"route_table":' . json_str($rt) . '}}';
    }

    # TODO: Add your modem backend here (e.g., uqmi -d /dev/cdc-wdm0 --get-signal-info,
    # mmcli -m 0 -J, gl_modem AT+QENG="servingcell", etc.) and map keys like:
    # 'sa', 'status', 'cell_lock', 'neighbors', 'wan4', 'wan6', 'lan_cfg', 'clients', ...
    return '{"Status":"unsupported","Result":{}}';
}

# Write adapter: return '{"Status":"ok","Result":"command success"}' on success
sub adapter_set {
    my ( $key, $json_payload ) = @_;

    if ( $key eq 'ping' || $key eq 'ping6' ) {
        my ($host) = $json_payload =~ /"hostname"\s*:\s*"([^"]+)"/;
        return '{"Status":"fail","Result":"missing host"}' unless defined $host && $host ne '';
        my @cmd = ( $key eq 'ping6' ) ? ( 'ping6', '-c', '4', '-W', '2', $host ) : ( 'ping', '-c', '4', '-W', '2', $host );
        my $out = run_cmd(@cmd);
        if ( open( my $df, '>', '/tmp/jm_diag_last.txt' ) ) {
            print $df $out;
            close($df);
        }
        return '{"Status":"ok","Result":"ping complete"}';
    }
    if ( $key eq 'sys_reboot' ) {
        # Uncomment on target firmware if CGI user has permission to reboot:
        # run_cmd('reboot');
        return '{"Status":"fail","Result":"Implement reboot hook in your custom profile"}';
    }

    return '{"Status":"fail","Result":"not implemented in template_custom"}';
}

sub get_guard_json {
    return sprintf(
        '{"cgi_uid":%d,"boot_restore_done":false,"boot_guard_alive":false,"shadow_mounted":false,"tr69c_nullbound":false}',
        $<
    );
}
