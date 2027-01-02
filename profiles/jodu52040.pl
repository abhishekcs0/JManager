# ==============================================================================
# Device Profile: JIO JODU52040 (Askey RTL030x / Qualcomm SDXPrairie)
# ==============================================================================
# Copy this file to profiles/<your_device>.pl to port JManager to another ODU.
# See docs/PORTING.md for detailed instructions.

our %PROFILE = (
    id                => 'jodu52040',
    name              => 'JODU52040',
    vendor            => 'Jio',
    soc               => 'Qualcomm SDXPrairie',
    title             => 'JManager — ODU Console',
    stock_ui_url      => '/',
    boot_restore_path => '/data/data_persist/boot_restore.sh',
    persist_paths     => ['/data/data_persist/jmanager.sh'],
    ookla_cli_path    => '/data/data_persist/bin/speedtest',
    cli_home          => '/tmp/jm_cli_home',
    srv_cache         => '/tmp/jm_st_servers.json',
    iface_regex       => qr/^(?:rmnet_data\d+|rmnet_ipa\d+|eth\d+|bridge\d+|wwan\d+|usb\d+)$/,
    arfcn_presets     => [ '634080', '632064' ],
    lte_bands         => [ '3', '5', '40' ],
    plain_temp_zones  => [
        [ 'temp_cpu',      '/sys/class/thermal/thermal_zone37/temp' ],
        [ 'temp_pmic',     '/sys/class/thermal/thermal_zone50/temp' ],
        [ 'temp_modem_q6', '/sys/class/thermal/thermal_zone35/temp' ],
    ],
    at_dev            => '/dev/smd7',
    ims_api           => 'http://127.0.0.1:8781',
    access_hint_ip    => '192.168.225.1',
);

our %FEATURES = (
    pci_lock         => 1,
    band_lock        => 0,   # Disabled by default for device safety (prevents unsafe NV/band lock writes)
    cell_scanner     => 1,
    sms              => 1,
    vowifi           => 1,
    lan_settings     => 1,
    lan_restart      => 1,
    scheduled_reboot => 1,
    reboot           => 1,
    speedtest        => 1,
    thermals         => 1,
    diagnostics      => 1,
    guard_status     => 1,
    boot_restore     => 1,
    uninstall        => 1,
);

# Human-readable labels for /sys/class/thermal/thermal_zone*/type
our %THERMAL_META = (
    'cpu0-0-usr'         => [ 'CPU',       'core',  'Application processor core cluster' ],
    'pmxprairie_tz'      => [ 'PMIC',      'power', 'PMIC power management IC' ],
    'modem-skin-usr'     => [ 'Skin',      'case',  'Chassis / PCB surface thermal proxy' ],
    'mdm-q6-usr'         => [ 'Modem Q6',  'modem', 'Hexagon Q6 DSP modem processor' ],
    'ipa-usr'            => [ 'IPA NPU',   'core',  'Hardware packet accelerator' ],
    'aoss0-usr'          => [ 'AOSS',      'power', 'Always-on subsystem power manager' ],
    'modem-lte-sub6-pa1' => [ 'Sub6 PA1',  'rf',    '5G/LTE Sub-6 RF power amplifier 1' ],
    'modem-lte-sub6-pa2' => [ 'Sub6 PA2',  'rf',    '5G/LTE Sub-6 RF power amplifier 2' ],
    'modem-0-usr'        => [ 'Modem 0',   'modem', 'Baseband transceiver 0' ],
    'modem-1-usr'        => [ 'Modem 1',   'modem', 'Baseband transceiver 1' ],
    'modem-ambient-usr'  => [ 'Ambient',   'case',  'Internal enclosure ambient' ],
    'modem-wifi-usr'     => [ 'RF Aux',    'rf',    'Auxiliary RF thermal zone' ],
    'mdm-core-0-usr'     => [ 'MDM Core0', 'modem', 'Modem CPU core 0' ],
    'mdm-core-1-usr'     => [ 'MDM Core1', 'modem', 'Modem CPU core 1' ],
    'mdm-core-2-usr'     => [ 'MDM Core2', 'modem', 'Modem CPU core 2' ],
);

our %SAFE_DIAG_POST = (
    'ping'        => '/restful/diagnostic/ping',
    'ping6'       => '/restful/diagnostic/ping6',
    'nslookup'    => '/restful/diagnostic/nslookup',
    'traceroute'  => '/restful/diagnostic/traceroute',
    'traceroute6' => '/restful/diagnostic/traceroute6',
);

our %SAFE_DIAG_GET = (
    'ping_result'        => '/restful/diagnostic/ping_result',
    'ping6_result'       => '/restful/diagnostic/ping6_result',
    'nslookup_result'    => '/restful/diagnostic/nslookup_result',
    'traceroute_result'  => '/restful/diagnostic/traceroute_result',
    'traceroute6_result' => '/restful/diagnostic/traceroute6_result',
    'router_v4'          => '/restful/lan/router_table_v4',
    'router_v6'          => '/restful/lan/router_table_v6',
);

# Logical key -> native uci_restful path
our %API_EP = (
    'sa'              => '/restful/lte/cellular_info_nr5g_sa',
    'sa_ex'           => '/restful/lte/cellular_info_nr5g_sa_ex',
    'rrc'             => '/restful/lte/cellular_rrc_state',
    'throughput'      => '/restful/lte/throughput',
    'traffic'         => '/restful/traffic/currently',
    'status'          => '/restful/lte/status_info',
    'cell_lock'       => '/restful/lte/nr5g_cell_lock',
    'neighbors'       => '/restful/lte/nb_cellular_info_nr5g_sa',
    'cell'            => '/restful/lte/cellular_info',
    'ca'              => '/restful/lte/cellular_info_ca',
    'band_5g'         => '/restful/lte/network_band_pref_5G',
    'band_4g'         => '/restful/lte/network_band_pref',
    'band_fail'       => '/restful/lte/band_switch_fail_reason',
    'band_cap'        => '/restful/lte/band_capability',
    'net_mode'        => '/restful/lte/network_mode',
    'reg_stats'       => '/restful/lte/nr_registration_stats',
    'rrc_rel'         => '/restful/lte/rrc_release_count',
    'pdu'             => '/restful/lte/pdu_session_details',
    'dev'             => '/restful/lte/device_info',
    'fw'              => '/restful/fwup/fw_version',
    'hw'              => '/restful/fwup/hw_version',
    'serial'          => '/restful/sysadm/serial_number',
    'uptime_api'      => '/restful/sysadm/up_time',
    'hostname'        => '/restful/sysadm/host_name',
    'sntp'            => '/restful/sntp/sntp_time_ex',
    'apn'             => '/restful/lte/apn',
    'profile'         => '/restful/lte/profile',
    'attach_apn'      => '/restful/lte/attach_apn',
    'opmode'          => '/restful/CoreM/opmode',
    'wan4'            => '/restful/qcmap/v4_internet_info',
    'wan6'            => '/restful/qcmap/v6_internet_info',
    'traffic_daily'   => '/restful/traffic/daily',
    'traffic_monthly' => '/restful/traffic/monthly',
    'lan_cfg'         => '/restful/lan/config',
    'lan_dhcp'        => '/restful/lan/dhcp',
    'lan_dns'         => '/restful/lan/dns',
    'lan6_cfg'        => '/restful/lan6/dhcp6',
    'lan6_radvd'      => '/restful/lan6/radvd',
    'eth'             => '/restful/lan/eth_status',
    'lan_mac'         => '/restful/lan/macaddr',
    'clients'         => '/restful/clientlist/list',
    'leases'          => '/restful/lan/leases',
    'cpu_api'         => '/restful/DEVS/cpu_usage',
    'mem_api'         => '/restful/DEVS/memory_usage',
    'tm_reboot'       => '/restful/sysadm/tm_reboot',
    'health_mon'      => '/restful/sysadm/nw_health_monitor',
    'refresh_time'    => '/restful/sysadm/screen_refresh_time',
    'tr069_en'        => '/restful/tr069/enable',
    'fota_en'         => '/restful/fotaClient/enable',
    'telnet_en'       => '/restful/engtool/telnet_enb',
    'ssh_en'          => '/restful/engtool/ssh_enb',
    'lan_restart'     => '/restful/lan/restart',
    'sys_reboot'      => '/restful/sysadm/reboot',
);

sub run_uci {
    my ( $method, $ep, $payload ) = @_;
    my @cmd = ( 'uci_restful', '-r', $ep, $method );
    push @cmd, $payload if defined $payload;
    my $raw = run_cmd(@cmd);
    $raw =~ s/^\s+|\s+$//g;
    return $raw;
}

sub uci_json_raw {
    my ($ep) = @_;
    my $r = run_uci( 'GET', $ep );
    return $r if $r =~ /^\s*\{.*\}\s*$/s;
    return '{"Status":"error","Result":{}}';
}

sub adapter_get {
    my ($key) = @_;
    my $ep = $API_EP{$key} // $key;
    return '{"Status":"unsupported","Result":{}}' unless defined $ep && $ep ne '';
    return uci_json_raw($ep);
}

sub adapter_set {
    my ( $key, $json_payload ) = @_;
    my $ep = $API_EP{$key} // $key;
    return '{"Status":"fail","Result":"unsupported endpoint"}' unless defined $ep && $ep ne '';
    return run_uci( 'PUT', $ep, $json_payload );
}

sub get_guard_json {
    my $gpid   = read_trimmed('/tmp/boot_guard.pid');
    my $galive = 'false';
    if ( $gpid =~ /^\d+$/ && -r "/proc/$gpid/cmdline" ) {
        my $cmd = read_file_str("/proc/$gpid/cmdline");
        $cmd =~ tr/\0/ /;
        $galive = 'true' if $cmd =~ /boot_guard/;
    }
    my $brestore = ( -f '/tmp/boot_restore_done' ) ? 'true' : 'false';
    my $mounts   = read_file_str('/proc/mounts');
    my $shadow   = ( $mounts =~ m{ /etc/shadow } ) ? 'true' : 'false';
    my $trnull   = ( $mounts =~ m{ /usr/(?:s?bin)/tr69c } ) ? 'true' : 'false';
    my $adbd     = read_trimmed('/userdb/data/adbd');
    my $comp     = read_trimmed('/systemrw/boot_hsusb_comp');
    my $ims_alive = 'false';
    if ( opendir( my $pdh, '/proc' ) ) {
        while ( my $e = readdir($pdh) ) {
            next unless $e =~ /^\d+$/;
            if ( read_trimmed("/proc/$e/comm") eq 'jodu-ims' ) {
                $ims_alive = 'true';
                last;
            }
        }
        closedir($pdh);
    }

    return sprintf(
        '{"cgi_uid":%d,"adbd_flag":%s,"usb_comp":%s,"boot_restore_done":%s,"boot_guard_alive":%s,"shadow_mounted":%s,"tr69c_nullbound":%s,"jodu_ims_alive":%s,"tr069":%s,"fota":%s,"telnet_enb":%s,"ssh_enb":%s}',
        $<,
        json_str($adbd),
        json_str($comp),
        $brestore,
        $galive,
        $shadow,
        $trnull,
        $ims_alive,
        adapter_get('tr069_en'),
        adapter_get('fota_en'),
        adapter_get('telnet_en'),
        adapter_get('ssh_en')
    );
}
