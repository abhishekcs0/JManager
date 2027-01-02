#!/usr/bin/perl
use strict;
use warnings;
$| = 1;

# Built by scripts/build.py --profile jodu52040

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

# ==============================================================================
# JManager Core CGI Engine (Perl 5.24+, Pure Built-ins Only)
# ==============================================================================
# Combined with a device profile under profiles/<device>.pl and frontend HTML
# by scripts/build.py to produce a self-contained single-file CGI script.

# Profile globals (%PROFILE, %FEATURES, ...) are declared by the prepended profile.

# ---------------------------------------------------------------------- helpers
sub read_file_str {
    my ($path) = @_;
    open( my $fh, '<', $path ) or return '';
    local $/;
    my $data = <$fh>;
    close($fh);
    return defined($data) ? $data : '';
}

sub read_trimmed {
    my ($path) = @_;
    my $s = read_file_str($path);
    $s =~ s/^\s+|\s+$//g;
    return $s;
}

sub read_fresh_cache {
    my ( $path, $ttl ) = @_;
    return '' unless $ttl > 0;
    my @st = stat($path);
    return '' unless @st && $st[7] > 2 && ( time() - $st[9] ) <= $ttl;
    return read_file_str($path);
}

sub write_file_atomic {
    my ( $path, $data ) = @_;
    my $tmp = "$path.$$";
    if ( open( my $fh, '>', $tmp ) ) {
        print $fh $data;
        close($fh);
        rename( $tmp, $path ) or unlink($tmp);
    }
}

sub clear_json_cache {
    for my $f (qw(/tmp/jm_c_temps.json /tmp/jm_c_fast.json /tmp/jm_c_mid.json /tmp/jm_c_all.json /tmp/jm_c_static.dat)) {
        unlink($f);
    }
}

my $_LOCK_DIR = '';
END { rmdir($_LOCK_DIR) if $_LOCK_DIR ne ''; }

sub try_acquire_dir_lock {
    my ( $lp, $max_wait_s, $on_wait ) = @_;
    my $tries = int( ( $max_wait_s || 10 ) / 0.12 );
    $tries = 1 if $tries < 1;
    for ( my $i = 0 ; $i < $tries ; $i++ ) {
        if ( mkdir( $lp, 0700 ) ) {
            $_LOCK_DIR = $lp;
            return ( 1, '' );
        }
        my @lst = stat($lp);
        if ( @lst && ( time() - $lst[9] ) > 15 ) {
            rmdir($lp);
            next;
        }
        select( undef, undef, undef, 0.12 );
        if ($on_wait) {
            my $early = $on_wait->();
            return ( 0, $early ) if defined($early) && $early ne '';
        }
    }
    return ( 0, '' );
}

sub acquire_cache_lock {
    my ( $mode, $ttl ) = @_;
    my $cp = "/tmp/jm_c_${mode}.json";
    my ( $got, $c ) = try_acquire_dir_lock(
        "/tmp/jm_l_${mode}",
        10,
        sub {
            my $v = read_fresh_cache( $cp, $ttl );
            return ( $v =~ /^\s*\{.*\}\s*$/s ) ? $v : '';
        }
    );
    return $got ? '' : $c;
}

sub release_dir_lock {
    if ( $_LOCK_DIR ne '' ) {
        rmdir($_LOCK_DIR);
        $_LOCK_DIR = '';
    }
}

sub release_cache_lock { release_dir_lock(); }

sub get_static_eps {
    my ($fresh) = @_;
    my @keys = qw(band_cap net_mode dev fw hw serial hostname apn profile attach_apn lan_mac);
    my $sc   = '/tmp/jm_c_static.dat';
    if ( !$fresh ) {
        my $raw = read_fresh_cache( $sc, 300 );
        if ( $raw ne '' ) {
            my @vals = split /\0/, $raw, -1;
            if ( @vals == @keys ) {
                my %m;
                @m{@keys} = @vals;
                return \%m;
            }
        }
    }
    my %m;
    for my $k (@keys) {
        my $v = adapter_get($k);
        $v =~ tr/\0//d;
        $m{$k} = $v;
    }
    write_file_atomic( $sc, join( "\0", map { $m{$_} } @keys ) );
    return \%m;
}

sub json_str {
    my ($s) = @_;
    $s = '' unless defined $s;
    $s =~ s/\\/\\\\/g;
    $s =~ s/"/\\"/g;
    $s =~ s/\r/\\r/g;
    $s =~ s/\n/\\n/g;
    $s =~ s/\t/\\t/g;
    $s =~ s/([\x00-\x1f])/sprintf("\\u%04x", ord($1))/ge;
    return qq{"$s"};
}

sub json_str_array {
    my ($arr) = @_;
    return '[]' unless $arr && ref($arr) eq 'ARRAY';
    return '[' . join( ',', map { json_str($_) } @$arr ) . ']';
}

sub run_cmd {
    my (@args) = @_;
    my $pid = open( my $fh, '-|' );
    return '' unless defined $pid;
    if ( $pid == 0 ) {
        open( STDERR, '>&', \*STDOUT );
        exec(@args);
        exit 127;
    }
    local $/;
    my $out = <$fh>;
    close($fh);
    return defined($out) ? $out : '';
}

sub parse_query {
    my $qs = $ENV{'QUERY_STRING'} || '';
    my %q;
    for my $pair ( split /&/, $qs ) {
        my ( $k, $v ) = split /=/, $pair, 2;
        next unless defined $k;
        $k =~ s/\+/ /g;
        $k =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/ge;
        $v = '' unless defined $v;
        $v =~ s/\+/ /g;
        $v =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/ge;
        $q{$k} = $v;
    }
    return %q;
}

my %_JSON_ESC = (
    '"'  => '"',
    '\\' => '\\',
    '/'  => '/',
    'b'  => "\b",
    'f'  => "\f",
    'n'  => "\n",
    'r'  => "\r",
    't'  => "\t",
);

sub _json_unesc_tok {
    my ($tok) = @_;
    return $_JSON_ESC{$tok} if exists $_JSON_ESC{$tok};
    if ( $tok =~ /^u([dD][89aAbB][0-9a-fA-F]{2})\\u([dD][c-fC-F][0-9a-fA-F]{2})$/ ) {
        my $u = chr( 0x10000 + ( ( hex($1) - 0xD800 ) << 10 ) + ( hex($2) - 0xDC00 ) );
        utf8::encode($u);
        return $u;
    }
    if ( $tok =~ /^u([0-9a-fA-F]{4})$/ ) {
        my $u = chr( hex($1) );
        utf8::encode($u);
        return $u;
    }
    return $tok;
}

sub read_post_json {
    my $len = int( $ENV{'CONTENT_LENGTH'} || 0 );
    return {} if $len <= 0 || $len > 16384;
    my $raw = '';
    read( STDIN, $raw, $len );
    my %data;
    while ( $raw =~ /"([A-Za-z0-9_]+)"\s*:\s*(?:"((?:[^"\\]|\\.)*)"|(-?\d+(?:\.\d+)?))/g ) {
        my ( $k, $sv, $nv ) = ( $1, $2, $3 );
        if ( defined $sv ) {
            $sv =~ s/\\(u[dD][89aAbB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|["\\\/bfnrt])/_json_unesc_tok($1)/ge;
            $data{$k} = $sv;
        }
        elsif ( defined $nv ) {
            $data{$k} = $nv;
        }
    }
    return \%data;
}

sub get_meta_json {
    my $dev = sprintf(
        '{"id":%s,"name":%s,"vendor":%s,"soc":%s,"title":%s,"stock_ui_url":%s,"boot_restore_path":%s,"access_hint_ip":%s,"arfcn_presets":%s,"lte_bands":%s}',
        json_str( $PROFILE{'id'}                // 'custom' ),
        json_str( $PROFILE{'name'}              // 'ODU Device' ),
        json_str( $PROFILE{'vendor'}            // '' ),
        json_str( $PROFILE{'soc'}               // '' ),
        json_str( $PROFILE{'title'}             // 'JManager — ODU Console' ),
        json_str( $PROFILE{'stock_ui_url'}      // '/' ),
        json_str( $PROFILE{'boot_restore_path'} // '' ),
        json_str( $PROFILE{'access_hint_ip'}    // '' ),
        json_str_array( $PROFILE{'arfcn_presets'} ),
        json_str_array( $PROFILE{'lte_bands'} )
    );
    my @fkeys = sort keys %FEATURES;
    my $feat = '{' . join( ',', map { json_str($_) . ':' . ( $FEATURES{$_} ? 'true' : 'false' ) } @fkeys ) . '}';
    return ( $dev, $feat );
}

# ---------------------------------------------------------------------- metrics
sub get_thermals_json {
    return '[]' unless $FEATURES{'thermals'};
    my @zones;
    if ( opendir( my $dh, '/sys/class/thermal' ) ) {
        while ( my $e = readdir($dh) ) {
            push @zones, "/sys/class/thermal/$e" if $e =~ /^thermal_zone\d+$/;
        }
        closedir($dh);
    }
    my @sorted = sort {
        my ($na) = $a =~ /(\d+)$/;
        my ($nb) = $b =~ /(\d+)$/;
        ( $na || 0 ) <=> ( $nb || 0 );
    } @zones;

    my @items;
    for my $z (@sorted) {
        my ($id) = $z =~ /thermal_zone(\d+)$/;
        next unless defined $id;
        my $raw_t = read_trimmed("$z/temp");
        next unless $raw_t =~ /^-?\d+$/;
        my $milli = int($raw_t);
        next if $milli <= -200000;
        my $type = read_trimmed("$z/type") || "zone$id";
        my $deg  = sprintf( '%.1f', $milli / 1000.0 );
        my $meta = $THERMAL_META{$type};
        my ( $label, $group, $desc, $primary ) = $meta
            ? ( $meta->[0], $meta->[1], $meta->[2], 'true' )
            : ( $type, 'aux', 'Additional kernel thermal sensor', 'false' );
        $primary = 'false' if $type =~ /-(?:lowf|step|cpe-step|alt-usr)$/;
        push @items, sprintf(
            '{"zone":%d,"type":%s,"label":%s,"group":%s,"desc":%s,"primary":%s,"raw":%d,"c":%s}',
            $id, json_str($type), json_str($label), json_str($group), json_str($desc),
            $primary, $milli, $deg
        );
    }
    return '[' . join( ',', @items ) . ']';
}

sub get_sys_json {
    my $uptime_raw = read_trimmed('/proc/uptime');
    my ($uptime_sec) = $uptime_raw =~ /^([0-9.]+)/;
    $uptime_sec = '0' unless defined $uptime_sec;

    my $load_raw = read_trimmed('/proc/loadavg');
    my @ld       = split /\s+/, $load_raw;
    my $load1    = defined( $ld[0] ) && $ld[0] =~ /^[0-9.]+$/ ? $ld[0] : '0';
    my $load5    = defined( $ld[1] ) && $ld[1] =~ /^[0-9.]+$/ ? $ld[1] : '0';
    my $load15   = defined( $ld[2] ) && $ld[2] =~ /^[0-9.]+$/ ? $ld[2] : '0';

    my $meminfo = read_file_str('/proc/meminfo');
    my %mem;
    while ( $meminfo =~ /^(\w+):\s+(\d+)\s+kB/mg ) {
        $mem{$1} = int($2);
    }
    my $mtotal = $mem{'MemTotal'}     || 0;
    my $mavail = $mem{'MemAvailable'} || ( ( $mem{'MemFree'} || 0 ) + ( $mem{'Buffers'} || 0 ) + ( $mem{'Cached'} || 0 ) );
    my $mfree  = $mem{'MemFree'}      || 0;
    my $mbuf   = $mem{'Buffers'}      || 0;
    my $mcach  = $mem{'Cached'}       || 0;
    my $mused  = $mtotal > $mavail ? $mtotal - $mavail : 0;

    my $stat_raw = read_file_str('/proc/stat');
    my ( $cpu_busy, $cpu_total ) = ( 0, 0 );
    if ( $stat_raw =~ /^cpu\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)/m ) {
        my ( $u, $n, $s, $id, $iw, $irq, $sirq ) = ( $1, $2, $3, $4, $5, $6, $7 );
        my $idle = $id + $iw;
        my $work = $u + $n + $s + $irq + $sirq;
        $cpu_busy  = $work;
        $cpu_total = $work + $idle;
    }

    my $if_re   = $PROFILE{'iface_regex'} || qr/^(?:rmnet_data\d+|rmnet_ipa\d+|wwan\d+|eth\d+|br-lan|bridge\d+)$/;
    my $net_raw = read_file_str('/proc/net/dev');
    my @ifaces;
    for my $ln ( split /\n/, $net_raw ) {
        if ( $ln =~ /^\s*([^:\s]+):\s*(\d+)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+(\d+)\s+(\d+)/ ) {
            my ( $iface, $rx_b, $rx_p, $tx_b, $tx_p ) = ( $1, $2, $3, $4, $5 );
            next unless $iface =~ $if_re;
            push @ifaces, sprintf(
                '%s:{"rx_bytes":%s,"rx_pkts":%s,"tx_bytes":%s,"tx_pkts":%s}',
                json_str($iface), $rx_b, $rx_p, $tx_b, $tx_p
            );
        }
    }

    my $arp_raw = read_file_str('/proc/net/arp');
    my @arps;
    for my $ln ( split /\n/, $arp_raw ) {
        next if $ln =~ /^IP address/;
        my @f = split /\s+/, $ln;
        next unless @f >= 6;
        push @arps, sprintf(
            '{"ip":%s,"flags":%s,"mac":%s,"dev":%s}',
            json_str( $f[0] ), json_str( $f[2] ), json_str( $f[3] ), json_str( $f[5] )
        );
    }

    return sprintf(
        '{"uptime":%s,"load":[%s,%s,%s],"mem":{"total_kb":%d,"used_kb":%d,"avail_kb":%d,"free_kb":%d,"buf_kb":%d,"cached_kb":%d},"cpu":{"busy":%d,"total":%d},"net":{%s},"arp":[%s]}',
        $uptime_sec, $load1, $load5, $load15,
        $mtotal, $mused, $mavail, $mfree, $mbuf, $mcach,
        $cpu_busy, $cpu_total,
        join( ',', @ifaces ),
        join( ',', @arps )
    );
}

# ---------------------------------------------------------------------- speedtest server list (optional CLI)
sub emit_st_servers {
    my ($refresh) = @_;
    my $cli  = $PROFILE{'ookla_cli_path'} // '/data/data_persist/bin/speedtest';
    my $home = $PROFILE{'cli_home'}       // '/tmp/jm_cli_home';
    my $sc   = $PROFILE{'srv_cache'}      // '/tmp/jm_st_servers.json';

    return emit_json('{"ok":false,"installed":false,"error":"Optional Ookla CLI not installed (M-Lab NDT7 browser test works without it)"}')
        unless $cli && -x $cli;

    if ( !$refresh ) {
        my $cached = read_fresh_cache( $sc, 120 );
        $cached =~ s/^\s+|\s+$//g;
        if ( $cached =~ /^\{.*\}$/s ) {
            return emit_json( sprintf( '{"ok":true,"installed":true,"cached":true,"data":%s}', $cached ) );
        }
    }

    mkdir( $home, 0755 ) unless -d $home;
    $ENV{'HOME'} = $home;
    my $out = run_cmd( $cli, '--accept-license', '--accept-gdpr', '-L', '-f', 'json' );
    my $srv_json = '';
    for my $ln ( split /\r?\n/, $out ) {
        $ln =~ s/^\s+|\s+$//g;
        if ( $ln =~ /^\{.*"servers"\s*:/ ) {
            $srv_json = $ln;
            last;
        }
    }
    if ( $srv_json ne '' ) {
        write_file_atomic( $sc, $srv_json );
        return emit_json( sprintf( '{"ok":true,"installed":true,"cached":false,"data":%s}', $srv_json ) );
    }
    return emit_json( sprintf( '{"ok":false,"installed":true,"error":%s}', json_str( $out || 'Failed to query speedtest servers' ) ) );
}

# ---------------------------------------------------------------------- AT & 3GPP SMS PDU engine
my @_GSM7_BASIC = (
    '@', chr(0xA3), '$', chr(0xA5), chr(0xE8), chr(0xE9), chr(0xF9), chr(0xEC),
    chr(0xF2), chr(0xC7), "\n", chr(0xD8), chr(0xF8), "\r", chr(0xC5), chr(0xE5),
    chr(0x394), '_', chr(0x3A6), chr(0x393), chr(0x39B), chr(0x3A9), chr(0x3A0), chr(0x3A8),
    chr(0x3A3), chr(0x398), chr(0x39E), undef, chr(0xC6), chr(0xE6), chr(0xDF), chr(0xC9),
    ' ', '!', '"', '#', chr(0xA4), '%', '&', "'", '(', ')', '*', '+', ',', '-', '.', '/',
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ':', ';', '<', '=', '>', '?',
    chr(0xA1), 'A'..'Z', chr(0xC4), chr(0xD6), chr(0xD1), chr(0xDC), chr(0xA7),
    chr(0xBF), 'a'..'z', chr(0xE4), chr(0xF6), chr(0xF1), chr(0xFC), chr(0xE0),
);
my %_GSM7_EXT = (
    0x0A => "\f", 0x14 => '^', 0x28 => '{', 0x29 => '}', 0x2F => '\\',
    0x3C => '[',  0x3D => '~', 0x3E => ']', 0x40 => '|', 0x65 => chr(0x20AC),
);
my %_GSM7_ENC;
for my $i ( 0 .. $#_GSM7_BASIC ) {
    $_GSM7_ENC{ ord( $_GSM7_BASIC[$i] ) } = [$i] if defined $_GSM7_BASIC[$i];
}
for my $e ( keys %_GSM7_EXT ) {
    $_GSM7_ENC{ ord( $_GSM7_EXT{$e} ) } = [ 0x1B, $e ];
}

sub _at_read_until {
    my ( $fh, $rin, $stop_re, $max_s ) = @_;
    my ( $buf, $t0 ) = ( '', time() );
    while ( time() - $t0 <= $max_s ) {
        if ( select( my $r = $rin, undef, undef, 0.15 ) > 0 ) {
            my $n = sysread( $fh, my $ch, 4096 );
            last if !defined($n) || $n == 0;
            $buf .= $ch;
            return ( 1, $buf ) if $buf =~ $stop_re;
        }
    }
    return ( 0, $buf );
}

sub at_run {
    my ($cmds) = @_;
    my $dev = $PROFILE{'at_dev'} || '';
    return ( 0, 'at_dev not configured in device profile', [] ) unless $dev ne '' && -e $dev;
    my ($got) = try_acquire_dir_lock( '/tmp/jm_l_at', 8 );
    return ( 0, 'Modem AT channel busy, try again', [] ) unless $got;

    my @out;
    my $ok_all = 1;
    my $err    = '';
    if ( sysopen( my $fh, $dev, 2 ) ) {
        my $rin = '';
        vec( $rin, fileno($fh), 1 ) = 1;
        while ( select( my $r = $rin, undef, undef, 0.04 ) > 0 ) {
            sysread( $fh, my $d, 4096 ) or last;
        }
        my $done_re = qr/(?:^|\r|\n)(?:OK|ERROR|\+CM[ES] ERROR:[^\r\n]*)\s*$/;
        syswrite( $fh, "AT\r" );
        my ($ready) = _at_read_until( $fh, $rin, $done_re, 1 );
        if ( !$ready ) {
            syswrite( $fh, "\x1B\r" );
            select( undef, undef, undef, 0.1 );
            while ( select( my $r = $rin, undef, undef, 0.04 ) > 0 ) {
                sysread( $fh, my $d, 4096 ) or last;
            }
        }
        for my $item (@$cmds) {
            if ( ref($item) eq 'ARRAY' ) {
                my ( $c1, $pdu ) = @$item;
                syswrite( $fh, "$c1\r" );
                my ( $hit1, $b1 ) = _at_read_until( $fh, $rin, qr/(?:>\s*|(?:ERROR|\+CM[ES] ERROR:[^\r\n]*)\s*)$/, 4 );
                if ( !$hit1 || $b1 !~ />\s*$/ ) {
                    syswrite( $fh, "\x1B" );
                    select( undef, undef, undef, 0.1 );
                    $ok_all = 0;
                    $err    = $b1 || 'Timeout waiting for CMGS prompt';
                    push @out, $b1;
                    last;
                }
                syswrite( $fh, "$pdu\x1A" );
                my ( $hit2, $b2 ) = _at_read_until( $fh, $rin, $done_re, 15 );
                push @out, $b2;
                if ( !$hit2 || $b2 !~ /(?:^|\r|\n)OK\s*$/ ) {
                    $ok_all = 0;
                    ($err)  = $b2 =~ /(\+CM[ES] ERROR:[^\r\n]*|ERROR)/;
                    $err  ||= 'Timeout waiting for CMGS response';
                    last;
                }
            }
            else {
                syswrite( $fh, "$item\r" );
                my ( $hit, $b ) = _at_read_until( $fh, $rin, $done_re, 3 );
                push @out, $b;
                if ( !$hit || $b !~ /(?:^|\r|\n)OK\s*$/ ) {
                    $ok_all = 0;
                    ($err)  = $b =~ /(\+CM[ES] ERROR:[^\r\n]*|ERROR)/;
                    $err  ||= "AT timeout on $item";
                    last;
                }
            }
        }
        close($fh);
    }
    else {
        $ok_all = 0;
        $err    = "Cannot open $dev: $!";
    }
    release_dir_lock();
    return ( $ok_all, $err, \@out );
}

sub _gsm7_decode_septets {
    my ( $bytes, $start_septet, $total_septets ) = @_;
    my ( $out, $esc ) = ( '', 0 );
    for my $k ( $start_septet .. $total_septets - 1 ) {
        my $bi = int( ( $k * 7 ) / 8 );
        my $sh = ( $k * 7 ) % 8;
        my $b0 = $bytes->[$bi] // 0;
        my $b1 = $bytes->[ $bi + 1 ] // 0;
        my $v  = ( ( $b0 >> $sh ) | ( $b1 << ( 8 - $sh ) ) ) & 0x7F;
        if ($esc) {
            $out .= $_GSM7_EXT{$v} // ' ';
            $esc = 0;
        }
        elsif ( $v == 0x1B ) {
            $esc = 1;
        }
        else {
            $out .= $_GSM7_BASIC[$v] // ' ';
        }
    }
    utf8::encode($out);
    return $out;
}

sub _decode_bcdn {
    my ($hex) = @_;
    my $s = '';
    for ( my $i = 0 ; $i + 1 < length($hex) ; $i += 2 ) {
        my $hi = substr( $hex, $i,     1 );
        my $lo = substr( $hex, $i + 1, 1 );
        $s .= $lo unless uc($lo) eq 'F';
        $s .= $hi unless uc($hi) eq 'F';
    }
    return $s;
}

sub _decode_addr {
    my ( $hex, $pos ) = @_;
    return ( '', $pos ) if $pos + 4 > length($hex);
    my $len_semi = hex( substr( $hex, $pos,     2 ) );
    my $toa      = hex( substr( $hex, $pos + 2, 2 ) );
    my $octs     = int( ( $len_semi + 1 ) / 2 );
    my $end      = $pos + 4 + $octs * 2;
    return ( '', $end ) if $end > length($hex) || $len_semi == 0;
    my $raw = substr( $hex, $pos + 4, $octs * 2 );
    if ( ( $toa & 0x70 ) == 0x50 ) {
        my @bytes   = map { hex($_) } ( $raw =~ /../g );
        my $septets = int( ( $len_semi * 4 ) / 7 );
        return ( _gsm7_decode_septets( \@bytes, 0, $septets ), $end );
    }
    my $num = _decode_bcdn($raw);
    $num = '+' . $num if ( $toa & 0x70 ) == 0x10 && $num ne '';
    return ( $num, $end );
}

sub _decode_scts {
    my ($hex) = @_;
    return '' unless length($hex) >= 14;
    my @o;
    for my $i ( 0 .. 6 ) {
        my $b = substr( $hex, $i * 2, 2 );
        push @o, substr( $b, 1, 1 ) . substr( $b, 0, 1 );
    }
    my $tz_b  = hex( substr( $hex, 13, 1 ) . substr( $hex, 12, 1 ) );
    my $neg   = ( $tz_b & 0x08 ) ? '-' : '+';
    my $qhrs  = ( ( $tz_b & 0x07 ) * 10 ) + ( ( $tz_b >> 4 ) & 0x0F );
    my $tmins = $qhrs * 15;
    return sprintf( '20%s-%s-%s %s:%s:%s %s%02d:%02d', @o[ 0 .. 5 ], $neg, int( $tmins / 60 ), $tmins % 60 );
}

sub _decode_ucs2_bytes {
    my (@bytes) = @_;
    my $out = '';
    my $i   = 0;
    while ( $i + 1 < @bytes ) {
        my $u = ( $bytes[$i] << 8 ) | $bytes[ $i + 1 ];
        $i += 2;
        if ( $u >= 0xD800 && $u <= 0xDBFF && $i + 1 < @bytes ) {
            my $lo = ( $bytes[$i] << 8 ) | $bytes[ $i + 1 ];
            if ( $lo >= 0xDC00 && $lo <= 0xDFFF ) {
                $u = 0x10000 + ( ( $u - 0xD800 ) << 10 ) + ( $lo - 0xDC00 );
                $i += 2;
            }
        }
        $out .= chr($u);
    }
    utf8::encode($out);
    return $out;
}

sub decode_pdu {
    my ( $hex, $stat, $mem, $idx ) = @_;
    $hex =~ s/[^0-9A-Fa-f]//g;
    return undef if length($hex) < 16;
    my $sca_len = hex( substr( $hex, 0, 2 ) );
    my $pos     = 2 + $sca_len * 2;
    return undef if $pos + 4 > length($hex);

    my $fo   = hex( substr( $hex, $pos, 2 ) );
    my $mti  = $fo & 0x03;
    my $udhi = ( $fo & 0x40 ) ? 1 : 0;
    $pos += 2;
    $pos += 2 if $mti == 1;    # TP-MR for SMS-SUBMIT

    my ( $addr, $npos ) = _decode_addr( $hex, $pos );
    $pos = $npos;
    return undef if $pos + 6 > length($hex);
    $pos += 2;                 # TP-PID
    my $dcs = hex( substr( $hex, $pos, 2 ) );
    $pos += 2;

    my $ts = '';
    if ( $mti == 0 ) {
        $ts = _decode_scts( substr( $hex, $pos, 14 ) );
        $pos += 14;
    }
    elsif ( $mti == 1 ) {
        my $vpf = ( $fo >> 3 ) & 0x03;
        $pos += ( $vpf == 2 ) ? 2 : ( $vpf ? 14 : 0 );
    }
    return undef if $pos + 2 > length($hex);

    my $udl     = hex( substr( $hex, $pos, 2 ) );
    my $ud_hex  = substr( $hex, $pos + 2 );
    my @ud_byte = map { hex($_) } ( $ud_hex =~ /../g );

    my ( $ref, $total, $seq, $udh_skip_octs ) = ( 0, 1, 1, 0 );
    if ( $udhi && @ud_byte > 1 ) {
        my $udhl = $ud_byte[0];
        $udh_skip_octs = 1 + $udhl;
        my $p = 1;
        while ( $p + 1 < $udh_skip_octs && $p + 1 < @ud_byte ) {
            my $iei = $ud_byte[$p];
            my $iel = $ud_byte[ $p + 1 ];
            if ( $iei == 0x00 && $iel == 3 && $p + 4 < @ud_byte ) {
                ( $ref, $total, $seq ) = @ud_byte[ $p + 2 .. $p + 4 ];
            }
            elsif ( $iei == 0x08 && $iel == 4 && $p + 5 < @ud_byte ) {
                $ref = ( $ud_byte[ $p + 2 ] << 8 ) | $ud_byte[ $p + 3 ];
                ( $total, $seq ) = @ud_byte[ $p + 4 .. $p + 5 ];
            }
            $p += 2 + $iel;
        }
    }

    my ( $text, $enc ) = ( '', 'GSM-7' );
    my $grp = ( ( $dcs & 0xC0 ) == 0xC0 ) ? 0 : ( $dcs & 0x0C );
    if ( $grp == 0x08 ) {
        $enc = 'UCS-2';
        my $end = ( $udl < @ud_byte ) ? $udl : scalar(@ud_byte);
        $text = _decode_ucs2_bytes( @ud_byte[ $udh_skip_octs .. $end - 1 ] ) if $end > $udh_skip_octs;
    }
    elsif ( $grp == 0x04 ) {
        $enc = '8-bit';
        my $end = ( $udl < @ud_byte ) ? $udl : scalar(@ud_byte);
        if ( $end > $udh_skip_octs ) {
            $text = join( '', map { chr( $ud_byte[$_] ) } ( $udh_skip_octs .. $end - 1 ) );
            utf8::encode($text);
        }
    }
    else {
        my $skip_sep = $udhi ? int( ( $udh_skip_octs * 8 + 6 ) / 7 ) : 0;
        $text = _gsm7_decode_septets( \@ud_byte, $skip_sep, $udl ) if $udl > $skip_sep;
    }

    return {
        idx  => int($idx),
        mem  => $mem,
        stat => int($stat),
        dir  => ( $mti == 1 ) ? 'out' : 'in',
        addr => $addr || 'Unknown',
        ts   => $ts,
        text => $text,
        enc  => $enc,
        ref  => $ref,
        tot  => ( $total || 1 ),
        seq  => ( $seq || 1 ),
    };
}

sub _encode_da {
    my ($num) = @_;
    $num =~ s/[\s\-()]//g;
    my $toa = ( $num =~ s/^\+// ) ? 0x91 : 0x81;
    my $len = length($num);
    $num .= 'F' if $len % 2;
    my $sw = '';
    for ( my $i = 0 ; $i < length($num) ; $i += 2 ) {
        $sw .= substr( $num, $i + 1, 1 ) . substr( $num, $i, 1 );
    }
    return sprintf( '%02X%02X%s', $len, $toa, $sw );
}

sub encode_submit_pdus {
    my ( $to, $utf8_text ) = @_;
    my $u = $utf8_text;
    utf8::decode($u);
    my @cps = unpack( 'U*', $u );
    my $da  = _encode_da($to);

    my $is_gsm7 = 1;
    my @seps;
    for my $cp (@cps) {
        if ( exists $_GSM7_ENC{$cp} ) { push @seps, $_GSM7_ENC{$cp}; }
        else                          { $is_gsm7 = 0; last; }
    }

    my @frames;
    my $ref = int( rand(250) ) + 1;
    if ($is_gsm7) {
        my @flat = map { @$_ } @seps;
        my @parts;
        if ( @flat <= 160 ) {
            @parts = ( \@flat );
        }
        else {
            my @cur;
            for my $tok (@seps) {
                if ( @cur + @$tok > 153 && @cur ) {
                    push @parts, [@cur];
                    @cur = ();
                }
                push @cur, @$tok;
            }
            push @parts, [@cur] if @cur;
        }
        my $tot = scalar(@parts);
        for my $i ( 0 .. $#parts ) {
            my $ch    = $parts[$i];
            my @bytes = $tot > 1 ? ( 0x05, 0x00, 0x03, $ref, $tot, $i + 1 ) : ();
            my $sk    = $tot > 1 ? 7 : 0;
            for my $j ( 0 .. $#$ch ) {
                my $k  = $sk + $j;
                my $bi = int( ( $k * 7 ) / 8 );
                my $sh = ( $k * 7 ) % 8;
                $bytes[$bi] |= ( $ch->[$j] << $sh ) & 0xFF;
                $bytes[ $bi + 1 ] |= ( $ch->[$j] >> ( 8 - $sh ) ) if $sh > 1;
            }
            my $udl    = $sk + scalar(@$ch);
            my $fo     = $tot > 1 ? 0x51 : 0x11;
            my $ud_hex = join( '', map { sprintf( '%02X', $_ // 0 ) } @bytes );
            my $pdu    = sprintf( '00%02X00%s0000AA%02X%s', $fo, $da, $udl, $ud_hex );
            push @frames, [ ( length($pdu) / 2 ) - 1, $pdu ];
        }
        return ( 'GSM-7', \@frames );
    }

    my @units;
    for my $cp (@cps) {
        if ( $cp <= 0xFFFF ) { push @units, $cp; }
        else {
            my $n = $cp - 0x10000;
            push @units, ( 0xD800 + ( $n >> 10 ), 0xDC00 + ( $n & 0x3FF ) );
        }
    }
    my @parts;
    if ( @units <= 70 ) {
        @parts = ( \@units );
    }
    else {
        my $idx = 0;
        while ( $idx < @units ) {
            my $take = ( $idx + 67 < @units ) ? 67 : ( @units - $idx );
            $take-- if $take > 1 && $units[ $idx + $take - 1 ] >= 0xD800 && $units[ $idx + $take - 1 ] <= 0xDBFF;
            push @parts, [ @units[ $idx .. $idx + $take - 1 ] ];
            $idx += $take;
        }
    }
    my $tot = scalar(@parts);
    for my $i ( 0 .. $#parts ) {
        my $ch     = $parts[$i];
        my $udh    = $tot > 1 ? sprintf( '050003%02X%02X%02X', $ref, $tot, $i + 1 ) : '';
        my $ud_hex = $udh . join( '', map { sprintf( '%04X', $_ ) } @$ch );
        my $udl    = ( length($udh) / 2 ) + ( scalar(@$ch) * 2 );
        my $fo     = $tot > 1 ? 0x51 : 0x11;
        my $pdu    = sprintf( '00%02X00%s0008AA%02X%s', $fo, $da, $udl, $ud_hex );
        push @frames, [ ( length($pdu) / 2 ) - 1, $pdu ];
    }
    return ( 'UCS-2', \@frames );
}

sub ims_http_json {
    my ( $method, $path, $payload ) = @_;
    my $base = $PROFILE{'ims_api'} // '';
    return '' unless $base ne '' && -x '/usr/bin/curl';
    my $url = $base . $path;
    if ( $method eq 'GET' ) {
        my $raw = run_cmd( '/usr/bin/curl', '-fsS', '--max-time', '4', $url );
        return ( $raw =~ /^\s*\{.*\}\s*$/s ) ? $raw : '';
    }
    my $tmp = "/tmp/jm_ims_req.$$";
    write_file_atomic( $tmp, defined($payload) ? $payload : '{}' );
    my $raw = run_cmd(
        '/usr/bin/curl', '-fsS', '--max-time', '28',
        '-X', 'POST', '-H', 'Content-Type: application/json',
        '--data-binary', '@' . $tmp, $url
    );
    unlink($tmp);
    return ( $raw =~ /^\s*\{.*\}\s*$/s ) ? $raw : '';
}

sub get_ims_sip_json {
    return '{"mode":"ims_sip","ok":false,"error":"vowifi disabled by device profile"}' unless $FEATURES{'vowifi'};
    my $st  = ims_http_json( 'GET', '/status' );
    my $sip = ims_http_json( 'GET', '/sip' );
    if ( $st ne '' && $sip ne '' ) {
        return sprintf( '{"mode":"ims_sip","ok":true,"status":%s,"sip":%s}', $st, $sip );
    }
    return '{"mode":"ims_sip","ok":false,"error":"jodu-ims daemon is not running or unreachable on loopback"}';
}

sub get_sms_json {
    return '{"ok":false,"error":"sms disabled by device profile"}' unless $FEATURES{'sms'};
    my $ims_down = 0;
    if ( ( $PROFILE{'ims_api'} // '' ) ne '' ) {
        my $ims_sms = ims_http_json( 'GET', '/sms' );
        if ( $ims_sms ne '' && $ims_sms =~ /"ok"\s*:\s*true/ ) {
            my $ims_st = ims_http_json( 'GET', '/status' );
            return sprintf(
                '{"mode":"sms","ok":true,"source":"ims","ts":%d,"ims_status":%s,"ims_sms":%s}',
                time(),
                ( $ims_st ne '' ? $ims_st : 'null' ),
                $ims_sms
            );
        }
        $ims_down = 1;
    }
    my ( $ok, $err, $res ) = at_run(
        [
            'AT+CMGF=0',
            'AT+CSCA?',
            'AT+CGSMS?',
            'AT+CPMS="ME","ME","ME"',
            'AT+CMGL=4',
            'AT+CPMS="SM","SM","SM"',
            'AT+CMGL=4',
            'AT+CPMS="ME","ME","ME"',
        ]
    );
    return sprintf( '{"ok":false,"error":%s}', json_str( $err || 'AT query failed' ) ) unless $ok;

    my ($csca)  = ( $res->[1] || '' ) =~ /\+CSCA:\s*"([^"]*)"/;
    my ($cgsms) = ( $res->[2] || '' ) =~ /\+CGSMS:\s*(\d+)/;
    my ( $me_u, $me_m ) = ( $res->[3] || '' ) =~ /\+CPMS:\s*(\d+),(\d+)/;
    my ( $sm_u, $sm_m ) = ( $res->[5] || '' ) =~ /\+CPMS:\s*(\d+),(\d+)/;

    my @raw;
    for my $pair ( [ 'ME', $res->[4] || '' ], [ 'SM', $res->[6] || '' ] ) {
        my ( $mem, $blk ) = @$pair;
        my @lines = split /\r?\n/, $blk;
        for ( my $i = 0 ; $i < @lines ; $i++ ) {
            if ( $lines[$i] =~ /^\+CMGL:\s*(\d+),(\d+),[^,]*,\d+/ ) {
                my ( $idx, $stat ) = ( $1, $2 );
                my $pdu = '';
                $pdu = $lines[ ++$i ] if $i + 1 < @lines;
                $pdu =~ s/\s+//g;
                my $msg = decode_pdu( $pdu, $stat, $mem, $idx );
                push @raw, $msg if $msg;
            }
        }
    }

    my ( %groups, @order, @merged );
    for my $m (@raw) {
        if ( $m->{'tot'} > 1 && $m->{'ref'} > 0 ) {
            my $gk = join( '|', $m->{'mem'}, $m->{'addr'}, $m->{'ref'}, $m->{'tot'} );
            push @order, $gk unless exists $groups{$gk};
            push @{ $groups{$gk} }, $m;
        }
        else {
            my $gk = "S|" . $m->{'mem'} . "|" . $m->{'idx'};
            push @order, $gk;
            $groups{$gk} = [$m];
        }
    }
    for my $gk (@order) {
        my @parts = sort { $a->{'seq'} <=> $b->{'seq'} } @{ $groups{$gk} };
        my $first = $parts[0];
        push @merged, {
            mem  => $first->{'mem'},
            idxs => [ map { $_->{'idx'} } @parts ],
            stat => $first->{'stat'},
            dir  => $first->{'dir'},
            addr => $first->{'addr'},
            ts   => $first->{'ts'},
            text => join( '', map { $_->{'text'} } @parts ),
            enc  => $first->{'enc'},
        };
    }
    @merged = sort { ( $b->{'ts'} cmp $a->{'ts'} ) || ( $b->{'idxs'}[0] <=> $a->{'idxs'}[0] ) } @merged;

    my $msg_json = '[' . join(
        ',',
        map {
            sprintf(
                '{"mem":%s,"idxs":[%s],"stat":%d,"dir":%s,"addr":%s,"ts":%s,"text":%s,"enc":%s}',
                json_str( $_->{'mem'} ),
                join( ',', @{ $_->{'idxs'} } ),
                $_->{'stat'},
                json_str( $_->{'dir'} ),
                json_str( $_->{'addr'} ),
                json_str( $_->{'ts'} ),
                json_str( $_->{'text'} ),
                json_str( $_->{'enc'} ),
            )
        } @merged
    ) . ']';

    return sprintf(
        '{"mode":"sms","ok":true,"source":"at","ims_down":%s,"ts":%d,"csca":%s,"cgsms":%s,"storage":{"me_used":%d,"me_max":%d,"sm_used":%d,"sm_max":%d},"messages":%s}',
        ( $ims_down ? 'true' : 'false' ),
        time(),
        json_str( $csca // '' ),
        ( defined($cgsms) ? int($cgsms) : 'null' ),
        int( $me_u // 0 ), int( $me_m // 0 ), int( $sm_u // 0 ), int( $sm_m // 0 ),
        $msg_json
    );
}

# ---------------------------------------------------------------------- responses
sub emit_json {
    my ($json_body) = @_;
    print "Content-Type: application/json\r\n";
    print "Cache-Control: no-store\r\n\r\n";
    print $json_body, "\n";
}

sub handle_post {
    my ($action) = @_;
    my $body = read_post_json();
    clear_json_cache() unless $action eq 'diag';

    if ( $action eq 'pci_lock' ) {
        return emit_json('{"ok":false,"error":"pci_lock disabled by device profile"}') unless $FEATURES{'pci_lock'};
        my $en = defined( $body->{'enable'} ) ? $body->{'enable'} : '1';
        return emit_json('{"ok":false,"error":"invalid enable"}') unless $en eq '0' || $en eq '1';
        my $payload;
        if ( $en eq '0' ) {
            my $pci  = ( defined( $body->{'pci'} )    && $body->{'pci'}    =~ /^\d+$/ ) ? $body->{'pci'}    : '0';
            my $arf  = ( defined( $body->{'earfcn'} ) && $body->{'earfcn'} =~ /^\d+$/ ) ? $body->{'earfcn'} : '0';
            my $band = ( defined( $body->{'band'} )   && $body->{'band'}   =~ /^n?(\d+)$/ ) ? $1 : '78';
            $payload = sprintf( '{"enable":"0","pci":"%s","earfcn":"%s","band":"%s"}', $pci, $arf, $band );
        }
        else {
            my $pci  = $body->{'pci'}    // '';
            my $arf  = $body->{'earfcn'} // '';
            my $band = $body->{'band'}   // '78';
            $band =~ s/^n//i;
            return emit_json('{"ok":false,"error":"PCI must be 0..1007"}')
                unless $pci =~ /^\d+$/ && $pci >= 0 && $pci <= 1007;
            return emit_json('{"ok":false,"error":"NR-ARFCN must be 1..3279165"}')
                unless $arf =~ /^\d+$/ && $arf >= 1 && $arf <= 3279165;
            return emit_json('{"ok":false,"error":"Band must be numeric 1..255"}')
                unless $band =~ /^\d+$/ && $band >= 1 && $band <= 255;
            $payload = sprintf( '{"enable":"1","pci":"%d","earfcn":"%d","band":"%d"}', $pci, $arf, $band );
        }
        my $res      = adapter_set( 'cell_lock', $payload );
        my $cur      = adapter_get('cell_lock');
        my $ok       = ( $res =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        my $raw_json = ( $res =~ /^\s*\{.*\}\s*$/s ) ? $res : json_str($res);
        return emit_json( sprintf( '{"ok":%s,"response":%s,"nr5g_cell_lock":%s}', $ok, $raw_json, $cur ) );
    }

    if ( $action eq 'band_lock' ) {
        return emit_json('{"ok":false,"error":"band_lock disabled by device profile"}') unless $FEATURES{'band_lock'};
        my $en5 = defined( $body->{'enable_5g'} ) ? $body->{'enable_5g'} : '1';
        my $b5  = defined( $body->{'band_5g'} )   ? $body->{'band_5g'}   : '';
        my $en4 = defined( $body->{'enable_4g'} ) ? $body->{'enable_4g'} : '0';
        my $b4  = defined( $body->{'band_4g'} )   ? $body->{'band_4g'}   : '';
        return emit_json('{"ok":false,"error":"invalid enable flag"}')
            unless ( $en5 eq '0' || $en5 eq '1' ) && ( $en4 eq '0' || $en4 eq '1' );
        return emit_json('{"ok":false,"error":"invalid 5G band format"}')
            unless $b5 eq '' || $b5 =~ /^n?\d+(?:,n?\d+)*$/;
        return emit_json('{"ok":false,"error":"invalid 4G band format"}')
            unless $b4 eq '' || $b4 =~ /^\d+(?:,\d+)*$/;

        my @b5s = map { /^n/i ? lc($_) : "n$_" } grep { length } split( /,/, $b5 );
        my $b5_norm = join( ',', @b5s );
        my $p5 = sprintf(
            '{"enable":"%s","pref_NR_5G":"%s","alig_NR_5G":"%s","fr_group":"2","trigger_type":"1"}',
            $en5, $b5_norm, $b5_norm
        );
        my $r5   = adapter_set( 'band_5g', $p5 );
        my $p4   = sprintf( '{"enable":"%s","lte_pref":"%s","alig_pref":"%s"}', $en4, $b4, $b4 );
        my $r4   = adapter_set( 'band_4g', $p4 );
        my $ok   = ( $r5 =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        my $r5j  = ( $r5 =~ /^\s*\{.*\}\s*$/s ) ? $r5 : json_str($r5);
        my $r4j  = ( $r4 =~ /^\s*\{.*\}\s*$/s ) ? $r4 : json_str($r4);
        my $cur5 = adapter_get('band_5g');
        my $cur4 = adapter_get('band_4g');
        my $fail = adapter_get('band_fail');
        return emit_json(
            sprintf(
                '{"ok":%s,"resp_5g":%s,"resp_4g":%s,"network_band_pref_5G":%s,"network_band_pref":%s,"band_switch_fail_reason":%s}',
                $ok, $r5j, $r4j, $cur5, $cur4, $fail
            )
        );
    }

    if ( $action eq 'diag_run' ) {
        return emit_json('{"ok":false,"error":"diagnostics disabled by device profile"}') unless $FEATURES{'diagnostics'};
        my $tool = $body->{'tool'} // '';
        my $host = $body->{'host'} // '';
        my $ep   = $SAFE_DIAG_POST{$tool};
        return emit_json('{"ok":false,"error":"unsupported diagnostic tool"}') unless $ep;
        return emit_json('{"ok":false,"error":"invalid hostname or IP"}')
            unless $host =~ /^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/;
        my $res = adapter_set( $ep, sprintf( '{"hostname":"%s"}', $host ) );
        my $ok  = ( $res =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        my $rj  = ( $res =~ /^\s*\{.*\}\s*$/s ) ? $res : json_str($res);
        return emit_json( sprintf( '{"ok":%s,"response":%s}', $ok, $rj ) );
    }

    if ( $action eq 'boot_restore' ) {
        return emit_json('{"ok":false,"error":"boot_restore disabled by device profile"}') unless $FEATURES{'boot_restore'};
        my $br = $PROFILE{'boot_restore_path'} // '';
        return emit_json('{"ok":false,"error":"boot_restore.sh missing"}')
            unless $br ne '' && -f $br;
        my $pid = open( my $fh, '-|' );
        return emit_json('{"ok":false,"error":"fork failed"}') unless defined $pid;
        if ( $pid == 0 ) {
            open( STDERR, '>&', \*STDOUT );
            $< = 0; $> = 0; $( = 0; $) = 0;
            exec( '/bin/sh', $br );
            exit 127;
        }
        local $/;
        my $out = <$fh>;
        close($fh);
        my $rc = $? >> 8;
        return emit_json(
            sprintf(
                '{"ok":%s,"rc":%d,"output":%s}',
                ( $rc == 0 ? 'true' : 'false' ), $rc, json_str( $out // '' )
            )
        );
    }

    if ( $action eq 'uninstall' ) {
        return emit_json('{"ok":false,"error":"uninstall disabled by device profile"}') unless $FEATURES{'uninstall'};
        my $confirm = $body->{'confirm'} // '';
        return emit_json('{"ok":false,"error":"confirmation required"}') unless $confirm eq 'CONFIRM_UNINSTALL';

        my $target = '';
        for my $cand ( $ENV{'SCRIPT_FILENAME'} // '', $0 // '' ) {
            next unless defined($cand) && $cand ne '' && -f $cand;
            my $head = read_file_str($cand);
            if ( index( $head, 'JManager Core CGI Engine' ) >= 0 ) {
                $target = $cand;
                last;
            }
        }
        return emit_json('{"ok":false,"error":"could not verify active JManager CGI path safely"}') if $target eq '';

        my $outcome = '';
        my $bak     = "$target.bak";
        my $done    = 0;
        if ( -f $bak ) {
            if ( rename( $bak, $target ) ) {
                chmod 0755, $target;
                $outcome = 'restored';
                $done    = 1;
            }
        }
        else {
            if ( unlink($target) ) {
                $outcome = 'removed';
                $done    = 1;
            }
        }

        if ( !$done ) {
            my $pid = fork();
            if ( defined($pid) && $pid == 0 ) {
                eval { $< = 0; $> = 0; $( = 0; $) = 0; };
                if ( -f $bak && rename( $bak, $target ) ) {
                    chmod 0755, $target;
                    exit 0;
                }
                elsif ( !-f $bak && unlink($target) ) {
                    exit 0;
                }
                exit 1;
            }
            if ( defined($pid) ) {
                waitpid( $pid, 0 );
                if ( ( $? >> 8 ) == 0 ) {
                    $outcome = ( -f $target ) ? 'restored' : 'removed';
                    $done    = 1;
                }
            }
        }
        return emit_json('{"ok":false,"error":"permission denied modifying CGI target — run uninstall.sh as root"}')
            unless $done;

        my @persists = @{ $PROFILE{'persist_paths'} || [] };
        if (@persists) {
            my $pid = fork();
            if ( defined($pid) && $pid == 0 ) {
                eval { $< = 0; $> = 0; $( = 0; $) = 0; };
                for my $p (@persists) {
                    next unless defined($p) && $p ne '' && -f $p;
                    my $txt = read_file_str($p);
                    unlink($p) if index( $txt, 'JManager Core CGI Engine' ) >= 0;
                }
                exit 0;
            }
            waitpid( $pid, 0 ) if defined($pid);
        }

        clear_json_cache();
        if ( opendir( my $tdh, '/tmp' ) ) {
            while ( my $te = readdir($tdh) ) {
                unlink("/tmp/$te") if $te =~ /^jm_/ && -f "/tmp/$te";
            }
            closedir($tdh);
        }

        return emit_json(
            sprintf(
                '{"ok":true,"outcome":%s,"target":%s,"stock_ui_url":%s}',
                json_str($outcome),
                json_str($target),
                json_str( $PROFILE{'stock_ui_url'} // '/' )
            )
        );
    }

    if ( $action eq 'lan_mode' ) {
        return emit_json('{"ok":false,"error":"lan_settings disabled by device profile"}') unless $FEATURES{'lan_settings'};
        my $mode  = $body->{'mode'}        // '';
        my $btype = $body->{'bridge_type'} // '1';
        my $mac   = $body->{'mac'}         // '';
        my $mtu   = $body->{'mtu'}         // '';
        return emit_json('{"ok":false,"error":"mode must be 0 (Bridge), 1 (Router), or 2 (EoGRE)"}')
            unless $mode eq '0' || $mode eq '1' || $mode eq '2';
        return emit_json('{"ok":false,"error":"bridge_type must be 0 or 1"}')
            unless $btype eq '0' || $btype eq '1';

        if ( $mode eq '0' && $btype eq '0' ) {
            return emit_json('{"ok":false,"error":"Valid MAC address required (AA:BB:CC:DD:EE:FF)"}')
                unless $mac =~ /^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$/;
        }
        else {
            $btype = '1';
            $mac   = '';
        }

        my $mtu_resp = 'null';
        if ( $mtu ne '' ) {
            return emit_json('{"ok":false,"error":"MTU must be 1280..1500"}')
                unless $mtu =~ /^\d+$/ && $mtu >= 1280 && $mtu <= 1500;
            my $cur_lan = adapter_get('lan_cfg');
            my ($ip) = $cur_lan =~ /"ipaddr"\s*:\s*"([^"]+)"/;
            my ($nm) = $cur_lan =~ /"netmask"\s*:\s*"([^"]+)"/;
            $ip ||= $PROFILE{'access_hint_ip'} || '192.168.225.1';
            $nm ||= '255.255.255.0';
            my $mr = adapter_set( 'lan_cfg', sprintf( '{"ipaddr":"%s","netmask":"%s","mtu":"%d"}', $ip, $nm, $mtu ) );
            $mtu_resp = ( $mr =~ /^\s*\{.*\}\s*$/s ) ? $mr : json_str($mr);
        }

        my $res = adapter_set( 'opmode', sprintf( '{"mode":"%s","bridge_type":"%s","mac":"%s"}', $mode, $btype, $mac ) );
        my $ok  = ( $res =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        my $rj  = ( $res =~ /^\s*\{.*\}\s*$/s ) ? $res : json_str($res);
        return emit_json( sprintf( '{"ok":%s,"response":%s,"mtu_response":%s,"opmode":%s,"lan_cfg":%s}', $ok, $rj, $mtu_resp, adapter_get('opmode'), adapter_get('lan_cfg') ) );
    }

    if ( $action eq 'lan_settings' ) {
        return emit_json('{"ok":false,"error":"lan_settings disabled by device profile"}') unless $FEATURES{'lan_settings'};
        my $ip    = $body->{'ipaddr'}        // '';
        my $nm    = $body->{'netmask'}       // '';
        my $mtu   = $body->{'mtu'}           // '1500';
        my $den   = $body->{'dhcp_enable'}   // '1';
        my $sip   = $body->{'startip'}       // '';
        my $eip   = $body->{'endip'}         // '';
        my $lease = $body->{'lease'}         // '86400';
        my $dom   = $body->{'domain'}        // '';
        my $dns1  = $body->{'primary_dns'}   // '';
        my $dns2  = $body->{'secondary_dns'} // '';
        my $ip_re = qr/^(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)$/;

        return emit_json('{"ok":false,"error":"Invalid LAN IP or Netmask"}')
            unless $ip =~ $ip_re && $nm =~ $ip_re;
        return emit_json('{"ok":false,"error":"MTU must be 1280..1500"}')
            unless $mtu =~ /^\d+$/ && $mtu >= 1280 && $mtu <= 1500;
        return emit_json('{"ok":false,"error":"Invalid DHCP pool / lease"}')
            unless ( $den eq '0' || $den eq '1' ) && $sip =~ $ip_re && $eip =~ $ip_re && $lease =~ /^\d+$/ && $lease >= 60 && $lease <= 2592000;
        return emit_json('{"ok":false,"error":"Invalid domain"}')
            unless $dom eq '' || $dom =~ /^[A-Za-z0-9.-]{1,64}$/;
        return emit_json('{"ok":false,"error":"Invalid Primary/Secondary DNS IPv4"}')
            unless ( $dns1 eq '' || $dns1 =~ $ip_re ) && ( $dns2 eq '' || $dns2 =~ $ip_re );

        my $r_cfg  = adapter_set( 'lan_cfg',  sprintf( '{"ipaddr":"%s","netmask":"%s","mtu":"%d"}', $ip, $nm, $mtu ) );
        my $r_dhcp = adapter_set( 'lan_dhcp', sprintf( '{"enable":"%s","startip":"%s","endip":"%s","lease":"%d","domain":"%s"}', $den, $sip, $eip, $lease, $dom ) );
        my $r_dns  = adapter_set( 'lan_dns',  sprintf( '{"primary_dns":"%s","secondary_dns":"%s"}', $dns1, $dns2 ) );
        my $ok     = ( $r_cfg =~ /"Status"\s*:\s*"ok"/ && $r_dhcp =~ /"Status"\s*:\s*"ok"/ && $r_dns =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        return emit_json(
            sprintf(
                '{"ok":%s,"cfg":%s,"dhcp":%s,"dns":%s,"lan_cfg":%s,"lan_dhcp":%s,"lan_dns":%s}',
                $ok,
                ( $r_cfg  =~ /^\s*\{.*\}\s*$/s ? $r_cfg  : json_str($r_cfg) ),
                ( $r_dhcp =~ /^\s*\{.*\}\s*$/s ? $r_dhcp : json_str($r_dhcp) ),
                ( $r_dns  =~ /^\s*\{.*\}\s*$/s ? $r_dns  : json_str($r_dns) ),
                adapter_get('lan_cfg'),
                adapter_get('lan_dhcp'),
                adapter_get('lan_dns'),
            )
        );
    }

    if ( $action eq 'lan_restart' ) {
        return emit_json('{"ok":false,"error":"lan_restart disabled by device profile"}') unless $FEATURES{'lan_restart'};
        my $res = adapter_set( 'lan_restart', '{"action":"1"}' );
        my $ok  = ( $res =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        return emit_json( sprintf( '{"ok":%s,"response":%s}', $ok, ( $res =~ /^\s*\{.*\}\s*$/s ? $res : json_str($res) ) ) );
    }

    if ( $action eq 'tm_reboot' ) {
        return emit_json('{"ok":false,"error":"scheduled_reboot disabled by device profile"}') unless $FEATURES{'scheduled_reboot'};
        my $en   = $body->{'enable'}    // '0';
        my $mode = $body->{'tm_mode'}   // '0';
        my $days = $body->{'tm_mwdays'} // '';
        my $hr   = $body->{'tm_hour'}   // '0';
        my $mn   = $body->{'tm_min'}    // '0';
        return emit_json('{"ok":false,"error":"invalid scheduled reboot params"}')
            unless ( $en eq '0' || $en eq '1' )
            && ( $mode eq '0' || $mode eq '1' || $mode eq '2' )
            && ( $days eq '' || $days =~ /^\d{1,2}$/ )
            && ( $hr =~ /^\d{1,2}$/ && $hr >= 0 && $hr <= 23 )
            && ( $mn =~ /^\d{1,2}$/ && $mn >= 0 && $mn <= 59 );
        my $res = adapter_set(
            'tm_reboot',
            sprintf( '{"enable":"%s","tm_mode":"%s","tm_mwdays":"%s","tm_hour":"%d","tm_min":"%d"}', $en, $mode, $days, $hr, $mn )
        );
        my $ok = ( $res =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        return emit_json( sprintf( '{"ok":%s,"response":%s,"tm_reboot":%s}', $ok, ( $res =~ /^\s*\{.*\}\s*$/s ? $res : json_str($res) ), adapter_get('tm_reboot') ) );
    }

    if ( $action eq 'sys_settings' ) {
        return emit_json('{"ok":false,"error":"scheduled_reboot/system settings disabled by device profile"}') unless $FEATURES{'scheduled_reboot'};
        my $hm = $body->{'health_monitor'} // '1';
        my $rt = $body->{'refresh_time'}   // '0';
        return emit_json('{"ok":false,"error":"invalid system setting params"}')
            unless ( $hm eq '0' || $hm eq '1' ) && ( $rt =~ /^\d+$/ && $rt >= 0 && $rt <= 3600 );
        my $r1 = adapter_set( 'health_mon',   sprintf( '{"enable":"%s"}', $hm ) );
        my $r2 = adapter_set( 'refresh_time', sprintf( '{"time":"%d"}', $rt ) );
        my $ok = ( $r1 =~ /"Status"\s*:\s*"ok"/ && $r2 =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        return emit_json(
            sprintf(
                '{"ok":%s,"health_mon":%s,"refresh_time":%s}',
                $ok,
                adapter_get('health_mon'),
                adapter_get('refresh_time')
            )
        );
    }

    if ( $action eq 'sms_send' ) {
        return emit_json('{"ok":false,"error":"sms disabled by device profile"}') unless $FEATURES{'sms'};
        my $to   = $body->{'to'}   // '';
        my $text = $body->{'text'} // '';
        $to =~ s/[\s\-()]//g;
        return emit_json('{"ok":false,"error":"Enter a valid recipient number (e.g. +9198...)"}')
            unless $to =~ /^\+?\d{3,20}$/;
        return emit_json('{"ok":false,"error":"Message text cannot be empty"}') unless length($text) > 0;
        if ( ( $PROFILE{'ims_api'} // '' ) ne '' && ims_http_json( 'GET', '/status' ) ne '' ) {
            my $payload = sprintf( '{"to":%s,"text":%s}', json_str($to), json_str($text) );
            my $res     = ims_http_json( 'POST', '/sms/send', $payload );
            if ( $res ne '' ) {
                ( my $out = $res ) =~ s/^\{/{"source":"ims",/;
                return emit_json($out);
            }
            return emit_json('{"ok":false,"source":"ims","error":"VoWiFi IMS SMS request failed"}');
        }
        my ( $enc, $frames ) = encode_submit_pdus( $to, $text );
        return emit_json('{"ok":false,"error":"Message too long (max 8 concatenated SMS parts)"}')
            if @$frames > 8;
        my @cmds = ( 'AT+CMGF=0', map { [ "AT+CMGS=$_->[0]", $_->[1] ] } @$frames );
        my ( $ok, $err, $res ) = at_run( \@cmds );
        my @mrs = map { /(\+CMGS:\s*\d+)/ ? $1 : () } @$res;
        my $cgsms = '';
        if ( !$ok ) {
            my ( $cok, undef, $cres ) = at_run( ['AT+CGSMS?'] );
            ($cgsms) = ( $cres->[0] || '' ) =~ /\+CGSMS:\s*(\d+)/ if $cok;
        }
        return emit_json(
            sprintf(
                '{"ok":%s,"encoding":%s,"parts":%d,"mr":%s,"cgsms":%s,"error":%s}',
                $ok ? 'true' : 'false',
                json_str($enc),
                scalar(@$frames),
                json_str( join( ', ', @mrs ) ),
                ( $cgsms ne '' ? int($cgsms) : 'null' ),
                json_str($err)
            )
        );
    }

    if ( $action eq 'sms_delete' ) {
        return emit_json('{"ok":false,"error":"sms disabled by device profile"}') unless $FEATURES{'sms'};
        my $mem = $body->{'mem'} // 'ME';
        my $ims_id = $body->{'id'} // '';
        if ( $mem eq 'IMS' || $ims_id ne '' ) {
            my $payload = sprintf( '{"id":%s}', json_str( $ims_id ne '' ? $ims_id : ( $body->{'idxs'} // '' ) ) );
            my $res     = ims_http_json( 'POST', '/sms/delete', $payload );
            return emit_json( $res ne '' ? $res : '{"ok":false,"error":"VoWiFi daemon unreachable"}' );
        }
        return emit_json('{"ok":false,"error":"Invalid SMS storage"}') unless $mem eq 'ME' || $mem eq 'SM';
        my $raw_idxs = $body->{'idxs'} // $body->{'idx'} // '';
        my @ids = grep { /^\d+$/ && $_ <= 255 } split /\s*,\s*/, $raw_idxs;
        return emit_json('{"ok":false,"error":"No valid SMS slot indices"}') unless @ids;
        my @cmds = ( 'AT+CMGF=0', qq{AT+CPMS="$mem","$mem","$mem"}, ( map { "AT+CMGD=$_" } @ids ), 'AT+CPMS="ME","ME","ME"' );
        my ( $ok, $err ) = at_run( \@cmds );
        return emit_json( sprintf( '{"ok":%s,"deleted":%d,"error":%s}', $ok ? 'true' : 'false', scalar(@ids), json_str($err) ) );
    }

    if ( $action eq 'sms_read' ) {
        return emit_json('{"ok":false,"error":"sms disabled by device profile"}') unless $FEATURES{'sms'};
        my $res = ims_http_json( 'POST', '/sms/read', '{}' );
        return emit_json( $res ne '' ? $res : '{"ok":false,"error":"VoWiFi daemon unreachable"}' );
    }

    if ( $action eq 'sms_config' ) {
        return emit_json('{"ok":false,"error":"sms disabled by device profile"}') unless $FEATURES{'sms'};
        my $cgsms = $body->{'cgsms'} // '';
        return emit_json('{"ok":false,"error":"CGSMS mode must be 0..3"}') unless $cgsms =~ /^[0-3]$/;
        my ( $ok, $err, $res ) = at_run( [ "AT+CGSMS=$cgsms", 'AT+CGSMS?' ] );
        my ($cur) = ( $res->[1] || '' ) =~ /\+CGSMS:\s*(\d+)/;
        return emit_json(
            sprintf(
                '{"ok":%s,"cgsms":%s,"error":%s}',
                $ok ? 'true' : 'false',
                defined($cur) ? int($cur) : 'null',
                json_str($err)
            )
        );
    }

    if ( $action eq 'reboot' ) {
        return emit_json('{"ok":false,"error":"reboot disabled by device profile"}') unless $FEATURES{'reboot'};
        my $confirm = $body->{'confirm'} // '';
        return emit_json('{"ok":false,"error":"confirmation required"}') unless $confirm eq 'CONFIRM_REBOOT';
        my $res = adapter_set( 'sys_reboot', '{"option":"1"}' );
        my $ok  = ( $res =~ /"Status"\s*:\s*"ok"/ ) ? 'true' : 'false';
        my $rj  = ( $res =~ /^\s*\{.*\}\s*$/s ) ? $res : json_str($res);
        return emit_json( sprintf( '{"ok":%s,"response":%s}', $ok, $rj ) );
    }

    return emit_json('{"ok":false,"error":"unknown action"}');
}

sub handle_plain {
    print "Content-Type: text/plain\r\n\r\n";
    print "profile=" . ( $PROFILE{'id'} // 'custom' ) . "\n";
    print "cgi-uid=$<\n";
    if ( $FEATURES{'guard_status'} ) {
        my $gpid   = read_trimmed('/tmp/boot_guard.pid');
        my $galive = 'no';
        if ( $gpid =~ /^\d+$/ && -r "/proc/$gpid/cmdline" ) {
            my $cmd = read_file_str("/proc/$gpid/cmdline");
            $cmd =~ tr/\0/ /;
            $galive = 'yes' if $cmd =~ /boot_guard/;
        }
        my $mounts = read_file_str('/proc/mounts');
        print 'adbd_flag=' . read_trimmed('/userdb/data/adbd') . "\n";
        print 'usb_comp=' . read_trimmed('/systemrw/boot_hsusb_comp') . "\n";
        print 'telnet_enb=' . adapter_get('telnet_en') . "\n";
        print 'ssh_enb=' . adapter_get('ssh_en') . "\n";
        print 'tr069_enable=' . adapter_get('tr069_en') . "\n";
        print 'fota_enable=' . adapter_get('fota_en') . "\n";
        print 'boot_restore_done=' . ( -f '/tmp/boot_restore_done' ? 'yes' : 'no' ) . "\n";
        print "boot_guard_alive=$galive\n";
        print 'shadow_mounted=' . ( $mounts =~ m{ /etc/shadow } ? 'yes' : 'no' ) . "\n";
    }
    my $tzs = $PROFILE{'plain_temp_zones'} || [];
    for my $pair (@$tzs) {
        my ( $k, $path ) = @$pair;
        my $v = read_trimmed($path);
        print "$k=" . ( $v =~ /^-?\d+$/ ? sprintf( '%.1fC', $v / 1000.0 ) : 'N/A' ) . "\n";
    }
    print 'nr5g_sa=' . adapter_get('sa') . "\n";
    print 'nr5g_cell_lock=' . adapter_get('cell_lock') . "\n";
}

sub emit_cached_json {
    my ( $mode, $json ) = @_;
    write_file_atomic( "/tmp/jm_c_${mode}.json", $json );
    release_cache_lock();
    return emit_json($json);
}

sub handle_json_get {
    my ( $mode, $q ) = @_;
    my $fresh = ( defined( $q->{'fresh'} ) && $q->{'fresh'} eq '1' ) ? 1 : 0;

    if ( $mode eq 'diag' ) {
        return emit_json('{"ok":false,"error":"diagnostics disabled by device profile"}') unless $FEATURES{'diagnostics'};
        my $type = $q->{'type'} // 'ping_result';
        my $ep   = $SAFE_DIAG_GET{$type};
        return emit_json('{"ok":false,"error":"invalid diag type"}') unless $ep;
        my $data = adapter_get($ep);
        return emit_json( sprintf( '{"mode":"diag","type":%s,"data":%s}', json_str($type), $data ) );
    }

    if ( $mode eq 'st_servers' ) {
        my $ref = ( defined( $q->{'refresh'} ) && $q->{'refresh'} eq '1' ) ? 1 : 0;
        return emit_st_servers($ref);
    }

    if ( $mode eq 'sms' ) {
        return emit_json( get_sms_json() );
    }

    if ( $mode eq 'ims_sip' ) {
        return emit_json( get_ims_sip_json() );
    }

    $mode = 'all' unless $mode eq 'temps' || $mode eq 'fast' || $mode eq 'mid';
    my %ttl = ( temps => 1, fast => 1, mid => 15, all => 15 );

    if ( !$fresh ) {
        my $cp     = "/tmp/jm_c_${mode}.json";
        my $cached = read_fresh_cache( $cp, $ttl{$mode} );
        return emit_json($cached) if $cached =~ /^\s*\{.*\}\s*$/s;
        my $waited = acquire_cache_lock( $mode, $ttl{$mode} );
        return emit_json($waited) if $waited ne '';
        $cached = read_fresh_cache( $cp, $ttl{$mode} );
        if ( $cached =~ /^\s*\{.*\}\s*$/s ) {
            release_cache_lock();
            return emit_json($cached);
        }
    }

    if ( $mode eq 'temps' ) {
        my $temps = get_thermals_json();
        my $sys   = get_sys_json();
        return emit_cached_json( 'temps', sprintf( '{"mode":"temps","ts":%d,"temps":%s,"sys":%s}', time(), $temps, $sys ) );
    }

    my $temps = get_thermals_json();
    my $sys   = get_sys_json();
    my $sa    = adapter_get('sa');
    my $sa_ex = adapter_get('sa_ex');
    my $rrc   = adapter_get('rrc');
    my $tput  = adapter_get('throughput');
    my $traf  = adapter_get('traffic');

    if ( $mode eq 'fast' ) {
        return emit_cached_json(
            'fast',
            sprintf(
                '{"mode":"fast","ts":%d,"temps":%s,"sys":%s,"sa":%s,"sa_ex":%s,"rrc":%s,"throughput":%s,"traffic":%s}',
                time(), $temps, $sys, $sa, $sa_ex, $rrc, $tput, $traf
            )
        );
    }

    my ( $dev_meta, $feat_meta ) = get_meta_json();
    my $st    = adapter_get('status');
    my $clock = $FEATURES{'pci_lock'} ? adapter_get('cell_lock') : '{"Status":"unsupported","Result":{}}';
    my $guard = $FEATURES{'guard_status'} ? get_guard_json() : '{}';
    my $nb    = $FEATURES{'cell_scanner'} ? adapter_get('neighbors') : '{"Status":"unsupported","Result":{"data":[]}}';
    my $cell  = adapter_get('cell');
    my $ca    = adapter_get('ca');
    my $b5g   = $FEATURES{'band_lock'} ? adapter_get('band_5g') : '{"Status":"unsupported","Result":{}}';
    my $b4g   = $FEATURES{'band_lock'} ? adapter_get('band_4g') : '{"Status":"unsupported","Result":{}}';
    my $bfail = $FEATURES{'band_lock'} ? adapter_get('band_fail') : '{"Status":"unsupported","Result":{}}';
    my $sntp  = adapter_get('sntp');
    my $wan4  = adapter_get('wan4');
    my $wan6  = adapter_get('wan6');
    my $tdly  = adapter_get('traffic_daily');
    my $tmth  = adapter_get('traffic_monthly');
    my $cls   = adapter_get('clients');
    my $opm   = $FEATURES{'lan_settings'} ? adapter_get('opmode') : '{"Status":"unsupported","Result":{}}';
    my $lcfg  = adapter_get('lan_cfg');
    my $ldhcp = adapter_get('lan_dhcp');
    my $ldns  = adapter_get('lan_dns');
    my $tmr   = $FEATURES{'scheduled_reboot'} ? adapter_get('tm_reboot') : '{"Status":"unsupported","Result":{}}';
    my $hmon  = $FEATURES{'scheduled_reboot'} ? adapter_get('health_mon') : '{"Status":"unsupported","Result":{}}';
    my $sref  = $FEATURES{'scheduled_reboot'} ? adapter_get('refresh_time') : '{"Status":"unsupported","Result":{}}';

    if ( $mode eq 'mid' ) {
        return emit_cached_json(
            'mid',
            sprintf(
                '{"mode":"mid","ts":%d,"device":%s,"features":%s,"temps":%s,"sys":%s,"guard":%s,"sa":%s,"sa_ex":%s,"rrc":%s,"status":%s,"throughput":%s,"cell_lock":%s,"neighbors":%s,"cell":%s,"ca":%s,"band_5g":%s,"band_4g":%s,"band_fail":%s,"sntp":%s,"wan4":%s,"wan6":%s,"traffic":%s,"traffic_daily":%s,"traffic_monthly":%s,"clients":%s,"opmode":%s,"lan_cfg":%s,"lan_dhcp":%s,"lan_dns":%s,"tm_reboot":%s,"health_mon":%s,"refresh_time":%s}',
                time(), $dev_meta, $feat_meta, $temps, $sys, $guard, $sa, $sa_ex, $rrc, $st, $tput, $clock,
                $nb, $cell, $ca, $b5g, $b4g, $bfail, $sntp, $wan4, $wan6, $traf, $tdly, $tmth, $cls,
                $opm, $lcfg, $ldhcp, $ldns, $tmr, $hmon, $sref
            )
        );
    }

    # Full mode (?json=all or ?json=1)
    my $se    = get_static_eps($fresh);
    my $cpu_u = adapter_get('cpu_api');
    my $mem_u = adapter_get('mem_api');
    return emit_cached_json(
        'all',
        sprintf(
            '{"mode":"all","ts":%d,"device":%s,"features":%s,"temps":%s,"sys":%s,"guard":%s,"sa":%s,"sa_ex":%s,"rrc":%s,"status":%s,"throughput":%s,"cpu_api":%s,"mem_api":%s,"cell_lock":%s,"neighbors":%s,"cell":%s,"ca":%s,"band_cap":%s,"band_5g":%s,"band_4g":%s,"net_mode":%s,"band_fail":%s,"reg_stats":%s,"rrc_rel":%s,"pdu":%s,"dev":%s,"fw":%s,"hw":%s,"serial":%s,"uptime_api":%s,"hostname":%s,"sntp":%s,"apn":%s,"profile":%s,"attach_apn":%s,"opmode":%s,"wan4":%s,"wan6":%s,"traffic":%s,"traffic_daily":%s,"traffic_monthly":%s,"lan_cfg":%s,"lan_dhcp":%s,"lan_dns":%s,"lan6_cfg":%s,"lan6_radvd":%s,"eth":%s,"lan_mac":%s,"clients":%s,"leases":%s,"tm_reboot":%s,"health_mon":%s,"refresh_time":%s}',
            time(), $dev_meta, $feat_meta, $temps, $sys, $guard,
            $sa, $sa_ex, $rrc, $st, $tput, $cpu_u, $mem_u, $clock,
            $nb, $cell, $ca,
            $se->{'band_cap'},
            $b5g, $b4g,
            $se->{'net_mode'},
            $bfail,
            adapter_get('reg_stats'),
            adapter_get('rrc_rel'),
            adapter_get('pdu'),
            $se->{'dev'},
            $se->{'fw'},
            $se->{'hw'},
            $se->{'serial'},
            adapter_get('uptime_api'),
            $se->{'hostname'},
            $sntp,
            $se->{'apn'},
            $se->{'profile'},
            $se->{'attach_apn'},
            $opm,
            $wan4, $wan6, $traf, $tdly, $tmth,
            $lcfg, $ldhcp, $ldns,
            adapter_get('lan6_cfg'),
            adapter_get('lan6_radvd'),
            adapter_get('eth'),
            $se->{'lan_mac'},
            $cls,
            adapter_get('leases'),
            $tmr, $hmon, $sref,
        )
    );
}

# ---------------------------------------------------------------------- dispatch
my %Q      = parse_query();
my $METHOD = $ENV{'REQUEST_METHOD'} || 'GET';

if ( $METHOD eq 'POST' ) {
    handle_post( $Q{'action'} // '' );
    exit 0;
}

if ( defined $Q{'json'} && $Q{'json'} ne '' ) {
    handle_json_get( $Q{'json'}, \%Q );
    exit 0;
}

my $ACCEPT = $ENV{'HTTP_ACCEPT'} || '';
if ( ( defined $Q{'plain'} && $Q{'plain'} eq '1' ) || $ACCEPT !~ /text\/html/i ) {
    handle_plain();
    exit 0;
}

print "Content-Type: text/html; charset=utf-8\r\n";
print "Cache-Control: no-store\r\n\r\n";

while (<DATA>) {
    print;
}

__DATA__
<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>JManager — Cellular ODU Console</title>
<style>
:root{
  --bg:#08090b;--bg2:#0b0c10;--card:#111317;--well:#17191f;--hover:#1d2028;
  --border:#1b1e25;--border2:#262a34;--ink:#f4f5f7;--muted:#8e94a0;--dim:#5b616e;
  --blue:#2563eb;--blue-hi:#3b82f6;--blue-bg:rgba(37,99,235,.15);--blue-bd:rgba(59,130,246,.32);
  --green:#10b981;--green-bg:rgba(16,185,129,.13);--green-bd:rgba(16,185,129,.30);
  --amber:#f59e0b;--amber-bg:rgba(245,158,11,.13);--amber-bd:rgba(245,158,11,.30);
  --red:#ef4444;--red-bg:rgba(239,68,68,.13);--red-bd:rgba(239,68,68,.30);
  --cyan:#06b6d4;--violet:#8b5cf6;--radius:14px;--radius-sm:10px;
  --font:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --mono:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,"Liberation Mono",monospace;
}
[data-theme="light"]{
  --bg:#f4f5f7;--bg2:#ffffff;--card:#ffffff;--well:#f1f3f6;--hover:#e9ecf1;
  --border:#e4e7ec;--border2:#d0d5dd;--ink:#0f172a;--muted:#525866;--dim:#848c99;
  --blue-bg:rgba(37,99,235,.10);--green-bg:rgba(16,185,129,.11);
  --amber-bg:rgba(245,158,11,.11);--red-bg:rgba(239,68,68,.11);
}
*{box-sizing:border-box}
html,body{height:100%;max-width:100%;overflow-x:hidden;margin:0;background:var(--bg);color:var(--ink);font:13.5px/1.45 var(--font);-webkit-font-smoothing:antialiased}
button,input,select{font:inherit;color:inherit}
.mono{font-family:var(--mono)}
.app{display:grid;grid-template-columns:242px minmax(0,1fr);min-height:100vh;max-width:100%}

/* Sidebar & Mobile Backdrop */
.side{background:var(--bg2);border-right:1px solid var(--border);display:flex;flex-direction:column;position:sticky;top:0;height:100vh;z-index:50;transition:transform .2s ease}
.side-backdrop{display:none;position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:45}
.side-backdrop.open{display:block}
.brand{display:flex;align-items:center;gap:11px;padding:16px 16px 14px;border-bottom:1px solid var(--border)}
.brand-mark{width:34px;height:34px;border-radius:10px;background:var(--blue);display:grid;place-items:center;color:#fff;font-weight:700;font-size:15px;letter-spacing:-.02em;flex-shrink:0}
.brand-txt strong{display:block;font-size:14px;font-weight:600;letter-spacing:-.01em;line-height:1.2}
.brand-txt span{display:block;font-size:11px;color:var(--muted);margin-top:1px}
.nav{padding:12px 10px;flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:2px}
.nav-grp{font-size:10.5px;font-weight:600;text-transform:uppercase;letter-spacing:.07em;color:var(--dim);padding:12px 10px 5px}
.nav-grp:first-child{padding-top:4px}
.nav-item{display:flex;align-items:center;gap:10px;width:100%;padding:9px 11px;border-radius:9px;border:none;background:transparent;color:var(--muted);cursor:pointer;text-align:left;font-size:13px;font-weight:500;transition:background .12s,color .12s}
.nav-item svg{width:16px;height:16px;flex-shrink:0;opacity:.82}
.nav-item:hover{background:var(--well);color:var(--ink)}
.nav-item.active{background:var(--blue);color:#fff;font-weight:600}
.nav-item.active svg{opacity:1}
.nav-badge{margin-left:auto;font-size:10.5px;padding:1px 7px;border-radius:999px;background:var(--well);border:1px solid var(--border2);color:var(--muted);font-family:var(--mono)}
.nav-item.active .nav-badge{background:rgba(255,255,255,.18);border-color:rgba(255,255,255,.28);color:#fff}
.side-foot{padding:12px 14px;border-top:1px solid var(--border);font-size:11.5px;color:var(--muted)}
.side-foot .sf-row{display:flex;justify-content:space-between;gap:8px;margin-top:3px}
.side-foot .sf-row:first-child{margin-top:0;color:var(--ink);font-weight:600}

/* Main workspace + minimal 52px Topbar */
.main{display:flex;flex-direction:column;min-width:0;max-width:100%}
.top{min-height:52px;background:var(--bg2);border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;padding:6px 22px;position:sticky;top:0;z-index:30;gap:10px}
.top-l,.top-r{display:flex;align-items:center;gap:8px;min-width:0}
.top-div{width:1px;height:18px;background:var(--border2);margin:0 4px}
.crumb{font-size:12.5px;color:var(--muted);font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.crumb strong{color:var(--ink);font-weight:600}
.icon-btn{height:30px;min-width:30px;padding:0 8px;border-radius:8px;border:1px solid var(--border2);background:var(--card);color:var(--muted);display:inline-flex;align-items:center;justify-content:center;gap:5px;cursor:pointer;font-size:12px;flex-shrink:0}
.icon-btn:hover{background:var(--well);color:var(--ink)}
.icon-btn svg{width:14px;height:14px}
.menu-btn{display:none}
.pill{display:inline-flex;align-items:center;gap:6px;padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:500;background:var(--well);border:1px solid var(--border2);color:var(--muted);white-space:nowrap}
.pill.ok{background:var(--green-bg);border-color:var(--green-bd);color:var(--green)}
.pill.warn{background:var(--amber-bg);border-color:var(--amber-bd);color:var(--amber)}
.pill.bad{background:var(--red-bg);border-color:var(--red-bd);color:var(--red)}
.pill.blue{background:var(--blue-bg);border-color:var(--blue-bd);color:var(--blue-hi)}
.dot{width:6px;height:6px;border-radius:50%;background:currentColor}
.sel-sm{height:30px;padding:0 8px;border-radius:8px;border:1px solid var(--border2);background:var(--card);color:var(--ink);font-size:12px;cursor:pointer}

.content{padding:22px 26px 36px;max-width:1380px;width:100%;margin:0 auto;min-width:0}
.page-hero{display:flex;align-items:flex-end;justify-content:space-between;gap:14px;margin-bottom:18px;flex-wrap:wrap}
.page-hero h1{margin:0;font-size:21px;font-weight:600;letter-spacing:-.02em;line-height:1.2}
.page-hero p{margin:4px 0 0;font-size:12.5px;color:var(--muted)}
.hero-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.tab{display:none;min-width:0}
.tab.active{display:block}

/* Authentic JManager Cards & Strips */
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px;min-width:0;max-width:100%}
.card-h{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:14px;flex-wrap:wrap}
.card-t{font-size:13.5px;font-weight:600;letter-spacing:-.01em;display:flex;align-items:center;gap:8px;margin:0}
.card-sub{font-size:11.5px;color:var(--muted)}
.jm-dash{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:16px;align-items:start;min-width:0}
.jm-dash > *,.grid > *{min-width:0}
.jm-col{display:flex;flex-direction:column;gap:16px;min-width:0}

/* Network Status 3 Hero Circles */
.hero-circles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;padding:6px 4px 4px}
.hc-item{display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px}
.hc-orb-wrap{position:relative;width:74px;height:74px;display:grid;place-items:center}
.hc-orb{width:74px;height:74px;border-radius:50%;background:var(--well);border:1.5px solid var(--border2);display:grid;place-items:center;color:var(--ink)}
.hc-orb.net5g{background:radial-gradient(circle at 30% 25%,rgba(37,99,235,.22),rgba(37,99,235,.06));border-color:rgba(59,130,246,.42)}
.hc-orb.sim{background:radial-gradient(circle at 30% 25%,rgba(139,92,246,.18),rgba(23,25,31,.9));border-color:var(--border2)}
.hc-orb.svc-ok{background:radial-gradient(circle,rgba(16,185,129,.22) 0%,rgba(16,185,129,.08) 54%,rgba(16,185,129,.02) 100%);border-color:rgba(16,185,129,.42);box-shadow:0 0 0 5px rgba(16,185,129,.07)}
.hc-orb.svc-bad{background:radial-gradient(circle,rgba(239,68,68,.20) 0%,rgba(239,68,68,.04) 70%);border-color:rgba(239,68,68,.42)}
.hc-big{font-size:18px;font-weight:700;letter-spacing:-.02em}
.hc-badge{position:absolute;right:0;bottom:0;width:22px;height:22px;border-radius:50%;background:var(--green);border:2.5px solid var(--card);color:#fff;display:grid;place-items:center}
.hc-badge.warn{background:var(--amber)}
.hc-badge.bad{background:var(--red)}
.hc-badge svg{width:11px;height:11px}
.hc-lbl{font-size:11px;color:var(--muted)}
.hc-val{font-size:13px;font-weight:600;color:var(--ink)}

/* Full-width .jm-row strips */
.jm-rows{display:flex;flex-direction:column;gap:8px}
.jm-row{display:flex;align-items:center;justify-content:space-between;gap:12px;background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);padding:10px 13px;min-height:42px}
.jm-row-k{font-size:12px;color:var(--muted);display:flex;align-items:center;gap:7px;flex-shrink:0}
.jm-row-v{font-size:12.5px;font-weight:600;color:var(--ink);text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.jm-meter{display:flex;align-items:center;gap:10px;flex:1;justify-content:flex-end;min-width:0}
.jm-mbar{width:130px;max-width:45%;height:6px;border-radius:999px;background:var(--card);border:1px solid var(--border2);overflow:hidden;flex-shrink:0}
.jm-mfill{height:100%;border-radius:999px;transition:width .35s ease}

/* Hardware Device Graphic & Bottom Uptime Tiles */
.dev-hero{display:flex;flex-direction:column;align-items:center;padding:8px 0 14px;gap:6px}
.dev-svg-wrap{width:108px;height:96px;border-radius:16px;background:radial-gradient(circle at 50% 35%,rgba(37,99,235,.16),transparent 72%),var(--well);border:1px solid var(--border2);display:grid;place-items:center}
.dev-title{font-size:14px;font-weight:600;margin-top:2px}
.dev-sub{font-size:11.5px;color:var(--muted)}
.uptime-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:12px}
.up-mini{background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);padding:11px 12px;min-width:0}
.up-mini .uk{font-size:11px;color:var(--muted)}
.up-mini .uv{font-size:15px;font-weight:700;font-family:var(--mono);margin-top:3px;color:var(--ink)}

/* Generic Grids, KVs, Forms, Buttons */
.grid{display:grid;gap:16px}
.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
.g3{grid-template-columns:repeat(3,minmax(0,1fr))}
.g4{grid-template-columns:repeat(4,minmax(0,1fr))}
.span2{grid-column:span 2}
.kv-list{display:grid;gap:7px}
.kv{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:7px 11px;border-radius:9px;background:var(--well);border:1px solid var(--border)}
.kv-k{font-size:12px;color:var(--muted)}
.kv-v{font-size:12.5px;font-weight:600;text-align:right;word-break:break-all}

.chips{display:flex;flex-wrap:wrap;gap:7px}
.chip{background:var(--well);border:1px solid var(--border);border-radius:8px;padding:5px 9px;font-size:11.5px;font-family:var(--mono)}
.chip span{color:var(--muted);font-family:var(--font);margin-right:5px}

.meter-top{display:flex;justify-content:space-between;font-size:12px;margin-bottom:5px}
.meter-track{height:7px;border-radius:999px;background:var(--well);border:1px solid var(--border);overflow:hidden}
.meter-fill{height:100%;border-radius:999px;transition:width .35s ease}

.sig-bars{display:flex;align-items:flex-end;gap:3px;height:20px}
.sig-bar{width:4px;border-radius:2px;background:var(--border2)}
.sig-bar.on{background:var(--green)}
.sig-bar.warn{background:var(--amber)}
.sig-bar.bad{background:var(--red)}

.spd-row{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.spd-box{background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);padding:12px;min-width:0}
.spd-lbl{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}
.spd-val{font-size:21px;font-weight:700;margin-top:2px;font-family:var(--mono)}
.spd-sub{font-size:11.5px;color:var(--muted);margin-top:3px;font-family:var(--mono);overflow-wrap:anywhere;word-break:break-word}
.spark{height:88px;width:100%;border-radius:var(--radius-sm);background:var(--well);border:1px solid var(--border);padding:5px;margin-top:10px}

.temp-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}
.temp-tile{background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);padding:10px 12px}
.temp-row{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px}
.temp-name{font-size:12px;font-weight:600}
.temp-sub{font-size:10.5px;color:var(--muted);font-family:var(--mono)}
.temp-val{font-size:18px;font-weight:700;font-family:var(--mono)}

.btn{height:34px;padding:0 13px;border-radius:9px;border:1px solid var(--border2);background:var(--well);color:var(--ink);font-size:12.5px;font-weight:500;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;transition:background .12s,border-color .12s}
.btn:hover{background:var(--hover)}
.btn:disabled{opacity:.48;cursor:not-allowed}
.btn-primary{background:var(--blue);border-color:var(--blue);color:#fff}
.btn-primary:hover{background:var(--blue-hi);border-color:var(--blue-hi)}
.btn-danger{background:var(--red-bg);border-color:var(--red-bd);color:var(--red)}
.btn-danger:hover{background:rgba(239,68,68,.22)}
.btn-sm{height:28px;padding:0 10px;font-size:11.5px;border-radius:8px}

.form-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}
.field label{display:block;font-size:11.5px;color:var(--muted);margin-bottom:5px;font-weight:500}
.field input,.field select,.field textarea{width:100%;height:36px;padding:0 11px;border-radius:9px;border:1px solid var(--border2);background:var(--well);color:var(--ink);outline:none;font:inherit}
.field textarea{height:auto;min-height:96px;padding:9px 11px;resize:vertical;line-height:1.45}
.field input:focus,.field select:focus,.field textarea:focus{border-color:var(--blue-hi)}
.field-hint{font-size:11px;color:var(--dim);margin-top:4px}
.sms-list{display:flex;flex-direction:column;gap:8px;max-height:420px;overflow-y:auto;padding-right:2px}
.sms-item{background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);padding:10px 12px;min-width:0}
.sms-top{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:5px}
.sms-body{font-size:13px;line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;margin-bottom:7px}
.sms-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:11px;color:var(--muted)}

.notice{padding:11px 13px;border-radius:var(--radius-sm);font-size:12px;border:1px solid var(--border2);background:var(--well);color:var(--muted);line-height:1.48}
.notice.warn{background:var(--amber-bg);border-color:var(--amber-bd);color:var(--amber)}
.notice.bad{background:var(--red-bg);border-color:var(--red-bd);color:var(--red)}
.notice.ok{background:var(--green-bg);border-color:var(--green-bd);color:var(--green)}
.notice.blue{background:var(--blue-bg);border-color:var(--blue-bd);color:var(--blue-hi)}

.tbl-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%;border:1px solid var(--border);border-radius:var(--radius-sm)}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{padding:9px 11px;text-align:left;border-bottom:1px solid var(--border);white-space:nowrap}
th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);background:var(--well)}
tr:last-child td{border-bottom:none}
tbody tr:hover{background:rgba(255,255,255,.02)}

.band-list{display:flex;flex-wrap:wrap;gap:8px}
.band-chk{display:flex;align-items:center;gap:6px;padding:6px 11px;border-radius:8px;background:var(--well);border:1px solid var(--border2);cursor:pointer;font-size:12.5px}

.align-box{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.align-kpi{background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);padding:12px;text-align:center;min-width:0}
.align-num{font-size:24px;font-weight:700;font-family:var(--mono);margin:4px 0}
.align-peak{font-size:11px;color:var(--muted)}
.term-out{background:#060709;border:1px solid var(--border2);border-radius:var(--radius-sm);padding:12px;font:12px/1.5 var(--mono);color:#d1d5db;min-height:110px;max-height:300px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-width:100%}
[data-theme="light"] .term-out{background:#0f172a;color:#e2e8f0}

.st-grid{display:grid;grid-template-columns:minmax(180px,1fr) minmax(220px,1.5fr) auto;gap:12px;align-items:end;margin-bottom:12px}
.diag-bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.diag-bar input{flex:2 1 180px;min-width:0;height:36px;padding:0 11px;border-radius:9px;border:1px solid var(--border2);background:var(--well)}
.diag-bar select{flex:1 1 140px;min-width:0;height:36px}

.mode-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.mode-opt{border:1px solid var(--border2);background:var(--well);border-radius:var(--radius-sm);padding:12px;cursor:pointer;text-align:left;transition:border-color .15s,background .15s;min-width:0}
.mode-opt:hover{background:var(--hover)}
.mode-opt.selected{border-color:var(--blue);background:var(--blue-bg)}
.mode-opt strong{display:block;font-size:13px;color:var(--ink)}
.mode-opt span{display:block;font-size:11.5px;color:var(--muted);margin-top:3px}

.switch-row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 13px;background:var(--well);border:1px solid var(--border);border-radius:var(--radius-sm);flex-wrap:wrap}
.chk-inline{display:flex;align-items:center;gap:8px;font-size:12.5px;cursor:pointer}

.toasts{position:fixed;right:14px;left:auto;bottom:14px;max-width:calc(100vw - 28px);display:flex;flex-direction:column;gap:8px;z-index:90}
.toast{padding:10px 14px;border-radius:10px;background:var(--card);border:1px solid var(--border2);font-size:12.5px;box-shadow:0 8px 24px rgba(0,0,0,.45)}
.toast.ok{border-color:var(--green-bd);color:var(--green)}
.toast.bad{border-color:var(--red-bd);color:var(--red)}

.modal-bg{position:fixed;inset:0;background:rgba(0,0,0,.65);display:none;place-items:center;z-index:100;padding:16px}
.modal-bg.open{display:grid}
.modal{background:var(--card);border:1px solid var(--border2);border-radius:14px;max-width:430px;width:100%;padding:20px}

@media (max-width:1120px){
  .jm-dash,.g2,.g3{grid-template-columns:minmax(0,1fr)}
  .g4,.align-box{grid-template-columns:repeat(2,minmax(0,1fr))}
  .span2{grid-column:span 1}
  .mode-cards,.st-grid{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:900px){
  .app{grid-template-columns:minmax(0,1fr)}
  .side{position:fixed;left:0;top:0;bottom:0;width:246px;transform:translateX(-100%)}
  .side.open{transform:translateX(0)}
  .menu-btn{display:inline-flex}
  .top{height:auto;padding:8px 12px;flex-wrap:wrap;row-gap:6px}
  .top-l{flex:1 1 auto;overflow:hidden}
  .top-r{flex:1 1 100%;flex-wrap:wrap;justify-content:flex-start;gap:5px;padding-top:6px;border-top:1px solid var(--border)}
  .content{padding:14px 12px 28px}
  .jm-row-v,.kv-v{white-space:normal;word-break:break-word;overflow-wrap:anywhere}
}
@media (max-width:640px){
  .card{padding:13px;border-radius:12px}
  .page-hero{flex-direction:column;align-items:stretch;gap:10px;margin-bottom:14px}
  .page-hero h1{font-size:18px}
  .pill{font-size:10.5px;padding:2px 7px;gap:4px}
  .icon-btn,.sel-sm{height:28px;min-width:28px;font-size:11px;padding:0 7px}
  .hero-circles{gap:8px}
  .hc-orb-wrap,.hc-orb{width:58px;height:58px}
  .hc-badge{width:18px;height:18px;font-size:10px}
  .hc-big{font-size:15px}
  .hc-val{font-size:11.5px}
  .jm-row,.kv{padding:8px 10px;gap:8px;flex-wrap:wrap;min-height:38px}
  .jm-row-v,.kv-v{font-size:12px}
  .jm-mbar{width:84px;max-width:42%}
  .form-grid{grid-template-columns:minmax(0,1fr)}
  .temp-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  th,td{padding:7px 8px;font-size:11.5px}
}
@media (max-width:440px){
  .spd-val{font-size:16.5px}
  .align-num{font-size:19px}
  .up-mini .uv{font-size:13.5px}
  .g4,.align-box{grid-template-columns:minmax(0,1fr)}
}
</style>
</head>
<body>
<div class="app">
  <div class="side-backdrop" id="sideBackdrop"></div>
  <aside class="side" id="sidebar">
    <div class="brand">
      <div class="brand-mark">J</div>
      <div class="brand-txt">
        <strong id="brandTitle">JManager</strong>
        <span id="brandSub">Cellular ODU Console</span>
      </div>
    </div>
    <nav class="nav" id="navList">
      <div class="nav-grp">Dashboard</div>
      <button class="nav-item active" data-tab="home">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9.5L12 3l9 6.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>
        <span>Home</span>
      </button>

      <div class="nav-grp">5G Radio &amp; RF</div>
      <button class="nav-item" data-tab="cellular">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 20h.01M7 20v-4M12 20v-8M17 20V8M22 20V4"/></svg>
        <span>Cellular Information</span>
        <span class="nav-badge" id="navPciBadge">PCI —</span>
      </button>
      <button class="nav-item" data-tab="locks">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="10" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
        <span id="navLockLabel">PCI Cell Locking</span>
        <span class="nav-badge" id="navLockBadge">—</span>
      </button>
      <button class="nav-item" data-tab="scanner">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3"/></svg>
        <span>Cell Scanner</span>
      </button>

      <div class="nav-grp">Networking</div>
      <button class="nav-item" data-tab="network">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M2 12h20M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/></svg>
        <span>WAN &amp; Clients</span>
        <span class="nav-badge" id="navClientBadge">0</span>
      </button>
      <button class="nav-item" data-tab="sms">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
        <span>SMS Messages</span>
        <span class="nav-badge" id="navSmsBadge">—</span>
      </button>
      <button class="nav-item" data-tab="lanset">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="7" rx="2"/><rect x="2" y="13" width="20" height="7" rx="2"/><circle cx="6" cy="7.5" r="1"/><circle cx="6" cy="16.5" r="1"/></svg>
        <span>LAN Settings</span>
        <span class="nav-badge" id="navOpModeBadge">Router</span>
      </button>
      <button class="nav-item" data-tab="speedtest">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 14l4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>
        <span>Speedtest</span>
        <span class="nav-badge" id="navStBadge">Ready</span>
      </button>

      <div class="nav-grp">System &amp; Tools</div>
      <button class="nav-item" data-tab="thermals">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>
        <span>Thermals &amp; HW</span>
        <span class="nav-badge" id="navTempBadge">—°C</span>
      </button>
      <button class="nav-item" data-tab="diag">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>
        <span>Diagnostics</span>
      </button>
      <button class="nav-item" data-tab="sysmgmt">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/></svg>
        <span>User Mgmt &amp; Reboot</span>
      </button>
      <button class="nav-item" data-tab="guard">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        <span>ACS Guard &amp; Shell</span>
      </button>
    </nav>
    <div class="side-foot">
      <div class="sf-row"><span id="sideModel">ODU Device</span><span id="sideTechBadge" class="mono">5G SA</span></div>
      <div class="sf-row"><span>Firmware</span><span id="sideFw" class="mono">—</span></div>
      <div class="sf-row"><span>Stock UI</span><a id="stockUiLink" href="/" style="color:var(--blue-hi);text-decoration:none">Open / ↗</a></div>
    </div>
  </aside>

  <div class="main">
    <header class="top">
      <div class="top-l">
        <button class="icon-btn menu-btn" id="menuBtn" title="Menu">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        </button>
        <div class="top-div menu-btn"></div>
        <div class="crumb">Dashboard <span style="margin:0 5px;color:var(--dim)">/</span> <strong id="crumbTitle">Home</strong></div>
      </div>
      <div class="top-r">
        <span class="pill ok" id="pillRadio"><span class="dot"></span><span id="pillRadioTxt">Connecting</span></span>
        <span class="pill" id="pillTech">—</span>
        <span class="pill" id="pillCpuTemp">CPU: —</span>
        <span class="pill" id="pillGuard">Guard: —</span>
        <select class="sel-sm" id="pollSel" title="Polling interval">
          <option value="2000">2s</option>
          <option value="3000">3s</option>
          <option value="5000" selected>5s</option>
          <option value="10000">10s</option>
          <option value="0">Paused</option>
        </select>
        <button class="icon-btn" id="btnRefresh" title="Refresh Now">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 4v6h-6"/><path d="M1 20v-6h6"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>
        </button>
        <button class="icon-btn" id="btnMask" title="Toggle Sensitive Data Visibility">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
        </button>
        <button class="icon-btn" id="btnTheme" title="Toggle Light/Dark Theme">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/></svg>
        </button>
      </div>
    </header>

    <div class="content">
      <div class="page-hero">
        <div>
          <h1 id="pageTitle">Dashboard</h1>
          <p id="pageSub">Real-time 5G NR SA telemetry, hardware thermals, and ODU management</p>
        </div>
        <div class="hero-actions" id="heroActions">
          <button class="btn btn-sm" id="btnQuickSpeedtest">Ookla Speedtest</button>
          <button class="btn btn-sm" id="btnQuickLan">LAN Settings</button>
          <button class="btn btn-sm btn-danger" id="btnQuickReboot">Reboot ODU</button>
        </div>
      </div>

      <!-- TAB 1: HOME (JManager Matte Dashboard) -->
      <section class="tab active" id="tab-home">
        <div class="jm-dash">
          <div class="jm-col">
            <!-- Network Status 3 Hero Circles -->
            <div class="card">
              <div class="card-h">
                <div>
                  <h2 class="card-t">Network Status</h2>
                  <div class="card-sub" id="homeNetSub">Registration, SIM slot, and carrier service state</div>
                </div>
                <span class="pill ok" id="ovAttachPill"><span class="dot"></span>Connected</span>
              </div>
              <div class="hero-circles">
                <div class="hc-item">
                  <div class="hc-orb-wrap">
                    <div class="hc-orb net5g"><span class="hc-big" id="nvTechHero">5G</span></div>
                    <span class="hc-badge" id="nvTechBadge">✓</span>
                  </div>
                  <div class="hc-lbl">Network Mode</div>
                  <div class="hc-val" id="nvTech">—</div>
                </div>
                <div class="hc-item">
                  <div class="hc-orb-wrap">
                    <div class="hc-orb sim">
                      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 2h9l5 5v15a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/><rect x="8" y="12" width="8" height="6" rx="1"/></svg>
                    </div>
                    <span class="hc-badge" id="nvSimBadge">✓</span>
                  </div>
                  <div class="hc-lbl">SIM Slot</div>
                  <div class="hc-val" id="nvSim">—</div>
                </div>
                <div class="hc-item">
                  <div class="hc-orb-wrap">
                    <div class="hc-orb svc-ok" id="nvSvcOrb">
                      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="var(--green)" stroke-width="2"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><circle cx="12" cy="20" r="1.2" fill="var(--green)"/></svg>
                    </div>
                    <span class="hc-badge" id="nvSvcBadge">✓</span>
                  </div>
                  <div class="hc-lbl">Carrier Service</div>
                  <div class="hc-val" id="nvService">—</div>
                </div>
              </div>
              <div class="jm-rows" id="homeNetRows" style="margin-top:12px"></div>
            </div>

            <!-- 5G Primary Status Horizontal .jm-row Strips -->
            <div class="card">
              <div class="card-h">
                <div>
                  <h2 class="card-t">5G Primary Status</h2>
                  <div class="card-sub" id="sigMeta">Serving carrier, cell lock, and RF quality metrics</div>
                </div>
                <div style="display:flex;align-items:center;gap:9px">
                  <span id="sigQualityTxt" style="font-size:12px;font-weight:600"></span>
                  <div class="sig-bars" id="sigBars"></div>
                </div>
              </div>
              <div class="jm-rows" id="homePrimaryRows"></div>
              <div class="chips" id="ovSignalChips" style="margin-top:10px"></div>
            </div>

            <!-- Throughput & Thermals Sister Card -->
            <div class="card">
              <div class="card-h">
                <div>
                  <h2 class="card-t">Throughput &amp; Thermals</h2>
                  <div class="card-sub" id="tputSource">64-bit baseband counters &amp; SoC thermal zones</div>
                </div>
                <div style="display:flex;align-items:center;gap:8px">
                  <span class="pill" id="ovHotTemp">Peak: —°C</span>
                  <button class="btn btn-sm" id="btnGoSpeedtest">Speedtest →</button>
                </div>
              </div>
              <div class="spd-row">
                <div class="spd-box">
                  <div class="spd-lbl">Live Download</div>
                  <div class="spd-val" id="spdDown" style="color:var(--blue-hi)">0.00 Mbps</div>
                  <div class="spd-sub" id="totDown">Boot RX: —</div>
                </div>
                <div class="spd-box">
                  <div class="spd-lbl">Live Upload</div>
                  <div class="spd-val" id="spdUp" style="color:var(--green)">0.00 Mbps</div>
                  <div class="spd-sub" id="totUp">Boot TX: —</div>
                </div>
              </div>
              <div class="spark" id="tputSpark"></div>
              <div class="chips" id="ovTrafficChips" style="margin-top:10px"></div>
              <div class="temp-grid" id="ovTemps" style="margin-top:12px"></div>
              <div class="g2" id="ovLoadMeters" style="margin-top:12px"></div>
            </div>
          </div>

          <!-- Right Tall Device Information Card -->
          <div class="jm-col">
            <div class="card">
              <div class="card-h">
                <div>
                  <h2 class="card-t">Device Information</h2>
                  <div class="card-sub">ODU hardware identity &amp; network interface</div>
                </div>
                <div style="display:flex;align-items:center;gap:6px">
                  <span class="pill mono" id="ovClock">—</span>
                  <button class="icon-btn" id="btnHomeMask" title="Show/Hide Sensitive Device Info">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                  </button>
                </div>
              </div>
              <div class="dev-hero">
                <div class="dev-svg-wrap">
                  <svg width="56" height="56" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="14" y="8" width="36" height="44" rx="8" stroke="var(--blue-hi)" fill="rgba(37,99,235,0.08)"/>
                    <rect x="21" y="15" width="22" height="14" rx="3" stroke="var(--border2)" fill="rgba(255,255,255,0.03)"/>
                    <circle cx="26" cy="36" r="2.2" fill="var(--green)" stroke="none"/>
                    <circle cx="32" cy="36" r="2.2" fill="var(--blue-hi)" stroke="none"/>
                    <circle cx="38" cy="36" r="2.2" fill="var(--cyan)" stroke="none"/>
                    <path d="M26 52v5M38 52v5" stroke="var(--muted)" stroke-linecap="round"/>
                    <path d="M8 18c-3 4-3 12 0 16M56 18c3 4 3 12 0 16" stroke="var(--blue-hi)" stroke-linecap="round" opacity=".7"/>
                  </svg>
                </div>
                <div class="dev-title" id="devHeroTitle">Cellular Outdoor Unit</div>
                <div class="dev-sub" id="devHeroSub">5G Modem · Ethernet PoE</div>
              </div>
              <div class="jm-rows" id="homeDevRows"></div>
              <div class="uptime-pair">
                <div class="up-mini">
                  <div class="uk">Conn. Uptime</div>
                  <div class="uv" id="homeConnUp">—</div>
                </div>
                <div class="up-mini">
                  <div class="uk">Device Uptime</div>
                  <div class="uv" id="homeDevUp">—</div>
                </div>
              </div>
              <div class="jm-rows" id="homeGuardMini" style="margin-top:10px"></div>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 2: CELLULAR INFORMATION -->
      <section class="tab" id="tab-cellular">
        <div class="grid g2">
          <div class="card">
            <div class="card-h"><h2 class="card-t">5G NR SA Serving Cell</h2><span class="pill blue" id="cellBandBadge">—</span></div>
            <div class="kv-list" id="cellSaKv"></div>
          </div>
          <div class="card">
            <div class="card-h"><h2 class="card-t">TX Power, PDU Session &amp; CA</h2><span class="pill" id="caNote">—</span></div>
            <div class="kv-list" id="cellTxKv"></div>
          </div>
          <div class="card span2">
            <div class="card-h">
              <div><h2 class="card-t">Visible 5G Neighbor Cells</h2><div class="card-sub">Detected intra/inter-frequency gNodeB cells</div></div>
            </div>
            <div class="tbl-wrap">
              <table>
                <thead><tr><th>Role</th><th>PCI</th><th>NR-ARFCN</th><th>RSRP</th><th>RSRQ</th><th>Signal</th><th>Action</th></tr></thead>
                <tbody id="nbBodyCell"></tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 3: BAND & PCI LOCKING -->
      <section class="tab" id="tab-locks">
        <div class="grid g2">
          <div class="card" id="cardPciLock">
            <div class="card-h"><h2 class="card-t">5G NR PCI + ARFCN Cell Lock</h2><span class="pill" id="pciLockStatusPill">—</span></div>
            <div class="notice warn" id="pciLockBanner" style="margin-bottom:12px">Loading current lock state…</div>
            <div class="form-grid" style="margin-bottom:12px">
              <div class="field"><label>Target PCI (0–1007)</label><input id="inPci" type="number" min="0" max="1007" placeholder="e.g. 140"></div>
              <div class="field"><label>NR-ARFCN</label><input id="inArfcn" type="number" min="1" max="3279165" placeholder="e.g. 634080"></div>
              <div class="field"><label>Band (numeric)</label><input id="inBand" type="number" min="1" max="255" value="78"></div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn btn-primary" id="btnLockPci">Lock to PCI &amp; ARFCN</button>
              <button class="btn btn-danger" id="btnUnlockPci">Unlock (Auto Cell Selection)</button>
              <span id="pciPresetsRow" style="display:contents"></span>
            </div>
          </div>
          <div class="card" id="cardBandLock">
            <div class="card-h"><h2 class="card-t">5G NR &amp; 4G Band Locking</h2><span class="pill" id="bandLockStatusPill">—</span></div>
            <div class="notice" id="bandCapNote" style="margin-bottom:12px">Hardware band capability loading…</div>
            <div style="margin-bottom:10px;font-size:12px;color:var(--muted)">5G NR Preferred / Aligned Bands</div>
            <div class="band-list" id="nrBandBoxes" style="margin-bottom:14px"></div>
            <div style="margin-bottom:10px;font-size:12px;color:var(--muted)">4G LTE Bands (SA Fallback)</div>
            <div class="band-list" id="lteBandBoxes" style="margin-bottom:14px"></div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn btn-primary" id="btnApplyBands">Apply Band Lock</button>
              <button class="btn" id="btnUnlockBands">Reset Bands to Auto</button>
            </div>
            <div id="bandFailMsg" style="margin-top:10px;font-size:12px;color:var(--muted)"></div>
          </div>
          <div class="card span2">
            <div class="card-h"><h2 class="card-t">Quick Tower Selection</h2><div class="card-sub">Click a visible neighbor to prefill the lock form</div></div>
            <div class="tbl-wrap">
              <table>
                <thead><tr><th>Role</th><th>PCI</th><th>NR-ARFCN</th><th>RSRP</th><th>RSRQ</th><th>Signal</th><th>Action</th></tr></thead>
                <tbody id="nbBodyLock"></tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 4: CELL SCANNER / ANTENNA ALIGNMENT -->
      <section class="tab" id="tab-scanner">
        <div class="grid g2">
          <div class="card span2">
            <div class="card-h">
              <div><h2 class="card-t">Live Antenna Alignment &amp; Signal Tracker</h2><div class="card-sub">Set poll interval to 2s while aiming the ODU outdoors</div></div>
              <div style="display:flex;gap:8px">
                <button class="btn btn-sm" id="btnBeep">Beep: Off</button>
                <button class="btn btn-sm" id="btnResetPeak">Reset Peak Hold</button>
              </div>
            </div>
            <div class="align-box" id="alignKpis"></div>
          </div>
          <div class="card span2">
            <div class="card-h"><h2 class="card-t">Live Scanned 5G Towers</h2><span class="card-sub" id="scanCountSub">—</span></div>
            <div class="tbl-wrap">
              <table>
                <thead><tr><th>Role</th><th>PCI</th><th>NR-ARFCN</th><th>RSRP</th><th>RSRQ</th><th>Signal</th><th>Action</th></tr></thead>
                <tbody id="nbBodyScan"></tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 5: WAN & CLIENTS -->
      <section class="tab" id="tab-network">
        <div class="grid g2">
          <div class="card span2">
            <div class="card-h"><h2 class="card-t">Data Usage Summary (Baseband + QCMAP)</h2><span class="pill" id="netUsageTime">—</span></div>
            <div class="g4" id="netUsageCards"></div>
          </div>
          <div class="card"><div class="card-h"><h2 class="card-t">WAN IPv4</h2><span class="pill ok" id="wan4Pill">rmnet_data0</span></div><div class="kv-list" id="wan4Kv"></div></div>
          <div class="card"><div class="card-h"><h2 class="card-t">WAN IPv6</h2><span class="pill blue" id="wan6Pill">rmnet_data0</span></div><div class="kv-list" id="wan6Kv"></div></div>
          <div class="card"><div class="card-h"><h2 class="card-t">LAN &amp; Ethernet Summary</h2></div><div class="kv-list" id="lanKv"></div></div>
          <div class="card">
            <div class="card-h"><h2 class="card-t">Kernel Interfaces</h2><span class="card-sub">/proc/net/dev</span></div>
            <div class="tbl-wrap"><table><thead><tr><th>Iface</th><th>RX</th><th>RX Pkts</th><th>TX</th><th>TX Pkts</th></tr></thead><tbody id="ifaceTblBody"></tbody></table></div>
          </div>
          <div class="card span2">
            <div class="card-h"><h2 class="card-t">Connected LAN Clients</h2><span class="card-sub" id="clientTotalTxt">—</span></div>
            <div class="tbl-wrap">
              <table><thead><tr><th>Device Name</th><th>IPv4</th><th>IPv6</th><th>MAC Address</th><th>RX</th><th>TX</th><th>Status</th></tr></thead><tbody id="clientsBody"></tbody></table>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 6: LAN SETTINGS (Operating Modes + IP/DHCP/DNS + IPv6) -->
      <section class="tab" id="tab-lanset">
        <div class="grid g2">
          <div class="card span2">
            <div class="card-h">
              <div>
                <h2 class="card-t">LAN Operating Mode</h2>
                <div class="card-sub">Switch between Router (NAT), Bridge Pass-Through, or Jio EoGRE</div>
              </div>
              <span class="pill blue" id="lanModePill">—</span>
            </div>
            <div class="mode-cards" style="margin-bottom:14px">
              <button type="button" class="mode-opt" data-opm="1"><strong>Router Mode (Default)</strong><span>NAT + DHCP Server enabled on 192.168.225.x</span></button>
              <button type="button" class="mode-opt" data-opm="0"><strong>Bridge Mode</strong><span>Passes WAN directly to downstream router (Auto or Manual MAC)</span></button>
              <button type="button" class="mode-opt" data-opm="2"><strong>EoGRE Mode</strong><span>Carrier tunnel mode; local IPv4 stops (uses IPv6 [fd53:7cb8:383::1])</span></button>
            </div>
            <div id="lanModeForm" class="form-grid" style="margin-bottom:12px">
              <div class="field">
                <label>Selected Mode</label>
                <select id="inOpMode">
                  <option value="1">1 — Router (NAT + DHCP)</option>
                  <option value="0">0 — Bridge Mode</option>
                  <option value="2">2 — EoGRE Tunnel Mode</option>
                </select>
              </div>
              <div class="field" id="wrapBridgeType">
                <label>Bridge MAC Mode</label>
                <select id="inBridgeType">
                  <option value="1">Auto (First Connected Client)</option>
                  <option value="0">Enter Manual MAC Address</option>
                </select>
              </div>
              <div class="field" id="wrapBridgeMac">
                <label>Bridge Destination MAC</label>
                <input id="inBridgeMac" type="text" placeholder="AA:BB:CC:DD:EE:FF">
              </div>
              <div class="field">
                <label>LAN MTU (1280–1500)</label>
                <input id="inModeMtu" type="number" min="1280" max="1500" value="1500">
              </div>
            </div>
            <div class="notice warn" id="lanModeWarn" style="margin-bottom:12px"></div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
              <label class="chk-inline" id="wrapModeConfirm"><input type="checkbox" id="chkModeConfirm"> I understand Bridge / EoGRE will disconnect 192.168.225.1 access</label>
              <div style="display:flex;gap:8px;margin-left:auto">
                <button class="btn" id="btnLanModeReset">Reset Form</button>
                <button class="btn btn-primary" id="btnSaveLanMode">Apply Operating Mode</button>
              </div>
            </div>
          </div>

          <div class="card">
            <div class="card-h">
              <div><h2 class="card-t">IPv4 LAN, DHCP Server &amp; Custom DNS</h2><div class="card-sub">Matches stock /restful/lan/config, dhcp, dns</div></div>
              <button class="btn btn-sm" id="btnLanCfgReset">Sync Live</button>
            </div>
            <div id="lanSettingsForm" class="form-grid" style="margin-bottom:14px">
              <div class="field"><label>LAN IP Address</label><input id="inLanIp" type="text" placeholder="192.168.225.1"></div>
              <div class="field"><label>Subnet Mask</label><input id="inLanMask" type="text" placeholder="255.255.255.0"></div>
              <div class="field"><label>LAN MTU (1280–1500)</label><input id="inLanMtu" type="number" min="1280" max="1500"></div>
              <div class="field"><label>DHCP Server</label><select id="inDhcpEn"><option value="1">Enabled</option><option value="0">Disabled</option></select></div>
              <div class="field"><label>DHCP Start IP</label><input id="inDhcpStart" type="text" placeholder="192.168.225.20"></div>
              <div class="field"><label>DHCP End IP</label><input id="inDhcpEnd" type="text" placeholder="192.168.225.60"></div>
              <div class="field"><label>DHCP Lease (seconds)</label><input id="inDhcpLease" type="number" min="60" max="2592000"></div>
              <div class="field"><label>Local Domain (optional)</label><input id="inDhcpDom" type="text" placeholder="lan"></div>
              <div class="field"><label>Primary DNS (blank = auto)</label><input id="inDns1" type="text" placeholder="e.g. 1.1.1.1"></div>
              <div class="field"><label>Secondary DNS (blank = auto)</label><input id="inDns2" type="text" placeholder="e.g. 8.8.8.8"></div>
            </div>
            <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap">
              <button class="btn btn-danger" id="btnLanRestart">Restart LAN Stack</button>
              <button class="btn btn-primary" id="btnSaveLanSettings">Save LAN &amp; DHCP Settings</button>
            </div>
          </div>

          <div class="card">
            <div class="card-h"><h2 class="card-t">LAN IPv6 &amp; RADVD (Read-Only)</h2><span class="pill">DHCPv6 / RA</span></div>
            <div class="kv-list" id="lan6Kv"></div>
            <div class="card-h" style="margin-top:16px"><h2 class="card-t">Router Advertisement (RADVD)</h2></div>
            <div class="kv-list" id="radvdKv"></div>
          </div>
        </div>
      </section>

      <!-- TAB 7: SPEEDTEST (Ookla Pass-Through + M-Lab NDT7) -->
      <section class="tab" id="tab-speedtest">
        <div class="grid g2">
          <div class="card span2">
            <div class="card-h">
              <div><h2 class="card-t">5G Speedtest (Hardware IPA Pass-Through)</h2><div class="card-sub">Sustained 12s DL + 12s UL directly from your browser through the ODU's hardware offload</div></div>
              <span class="pill" id="stPhasePill">Idle</span>
            </div>
            <div class="st-grid">
              <div class="field">
                <label>Test Engine</label>
                <select id="stEngineSel">
                  <option value="ookla">Ookla Servers (12s DL + 12s UL)</option>
                  <option value="mlab">M-Lab NDT7 (10s WebSocket)</option>
                </select>
              </div>
              <div class="field">
                <label>Server Selection</label>
                <select id="stServerSel"><option value="auto">Auto (Probing nearest CORS Ookla servers…)</option></select>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="btn btn-sm" id="btnStRefreshSrv">↻ Probe Servers</button>
                <button class="btn btn-primary" id="btnStStart">▶ Start Speedtest</button>
                <button class="btn btn-danger" id="btnStStop" disabled>■ Stop</button>
              </div>
            </div>
            <div class="notice blue" id="stEngineNote" style="margin-bottom:12px">
              <strong>Ookla Pass-Through:</strong> uses official local Ookla HTTPS/CORS servers (<span class="mono">*.prod.hosts.ooklaserver.net:8080</span>) with multi-stream HTTP/1.1 connections via ODU IPA offload (no 125 Mbps ODU CPU cap). Switch to <strong>M-Lab NDT7</strong> anytime as an independent backup.
            </div>
            <div>
              <div class="meter-top"><span id="stProgTxt" style="color:var(--muted)">Ready</span><strong class="mono" id="stProgPct">0%</strong></div>
              <div class="meter-track"><div class="meter-fill" id="stProgBar" style="width:0%;background:var(--blue)"></div></div>
            </div>
          </div>

          <div class="card span2">
            <div class="g4">
              <div class="spd-box"><div class="spd-lbl">Download</div><div class="spd-val" id="stDlVal" style="color:var(--blue-hi)">— <small style="font-size:13px">Mbps</small></div><div class="spd-sub" id="stDlSub">Loaded Ping: — · Data: —</div></div>
              <div class="spd-box"><div class="spd-lbl">Upload</div><div class="spd-val" id="stUlVal" style="color:var(--green)">— <small style="font-size:13px">Mbps</small></div><div class="spd-sub" id="stUlSub">Loaded Ping: — · Data: —</div></div>
              <div class="spd-box"><div class="spd-lbl">Idle Latency</div><div class="spd-val" id="stPingVal">— <small style="font-size:13px">ms</small></div><div class="spd-sub" id="stPingSub">Jitter: — · Samples: —</div></div>
              <div class="spd-box"><div class="spd-lbl">Active Server</div><div id="stSrvVal" style="font-size:14px;font-weight:700;margin-top:4px;word-break:break-word">—</div><div class="spd-sub" id="stIpSub">Engine: —</div><div id="stShareWrap" style="margin-top:6px"></div></div>
            </div>
            <div class="spark" id="stChartBox" style="height:122px;margin-top:12px"></div>
          </div>

          <div class="card span2">
            <div class="card-h"><h2 class="card-t">Speedtest History</h2><button class="btn btn-sm" id="btnStClearHist">Clear</button></div>
            <div class="tbl-wrap">
              <table><thead><tr><th>Time</th><th>Server / Engine</th><th>5G Band/PCI</th><th>Ping</th><th>Download</th><th>Upload</th><th>Loaded Latency</th></tr></thead><tbody id="stHistBody"></tbody></table>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 8: THERMALS & HW -->
      <section class="tab" id="tab-thermals">
        <div class="grid g2">
          <div class="card span2">
            <div class="card-h">
              <div><h2 class="card-t">Live Hardware Thermal Sensors</h2><div class="card-sub">Broken -273°C uncalibrated zones are automatically filtered</div></div>
              <label class="chk-inline"><input type="checkbox" id="chkAllZones"> Show All Zones (56 total)</label>
            </div>
            <div class="temp-grid" id="thermFullGrid"></div>
          </div>
          <div class="card"><div class="card-h"><h2 class="card-t">CPU &amp; Memory Utilization</h2></div><div class="kv-list" id="thermSysKv"></div></div>
          <div class="card">
            <div class="card-h"><h2 class="card-t">Raw Thermal Zone Table</h2></div>
            <div class="tbl-wrap" style="max-height:340px;overflow:auto">
              <table><thead><tr><th>Zone</th><th>Type</th><th>Description</th><th>Temp</th><th>Raw mC</th></tr></thead><tbody id="thermTblBody"></tbody></table>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 9: DIAGNOSTICS -->
      <section class="tab" id="tab-diag">
        <div class="grid">
          <div class="card">
            <div class="card-h"><h2 class="card-t">ODU Network Diagnostics</h2><span class="card-sub">Runs directly inside the ODU via /restful/diagnostic</span></div>
            <div class="diag-bar">
              <select id="diagTool" class="sel-sm">
                <option value="ping">ping (IPv4)</option>
                <option value="ping6">ping6 (IPv6)</option>
                <option value="nslookup">nslookup</option>
                <option value="traceroute">traceroute (IPv4)</option>
                <option value="traceroute6">traceroute6 (IPv6)</option>
              </select>
              <input id="diagHost" type="text" value="1.1.1.1">
              <button class="btn btn-primary" id="btnDiagRun">Run Tool</button>
              <button class="btn" id="btnRoute4">IPv4 Routes</button>
              <button class="btn" id="btnRoute6">IPv6 Routes</button>
            </div>
            <pre class="term-out" id="diagOut">Select a diagnostic tool and click Run.</pre>
          </div>
        </div>
      </section>

      <!-- TAB 10: USER MGMT & REBOOT -->
      <section class="tab" id="tab-sysmgmt">
        <div class="grid g2">
          <div class="card" id="cardTmReboot">
            <div class="card-h">
              <div><h2 class="card-t">Scheduled Auto Reboot</h2><div class="card-sub">Persistent cron/schedule via /restful/sysadm/tm_reboot</div></div>
              <span class="pill" id="tmRebootPill">—</span>
            </div>
            <div id="tmRebootForm" class="form-grid" style="margin-bottom:14px">
              <div class="field">
                <label>Reboot Schedule</label>
                <select id="inTmMode">
                  <option value="never">Never (Disabled)</option>
                  <option value="0">Everyday</option>
                  <option value="1">Weekly</option>
                  <option value="2">Monthly</option>
                </select>
              </div>
              <div class="field" id="wrapTmWeekDay">
                <label>Day of Week</label>
                <select id="inTmWeekDay">
                  <option value="0">Sunday</option>
                  <option value="1">Monday</option>
                  <option value="2">Tuesday</option>
                  <option value="3">Wednesday</option>
                  <option value="4">Thursday</option>
                  <option value="5">Friday</option>
                  <option value="6">Saturday</option>
                </select>
              </div>
              <div class="field" id="wrapTmMonthDay">
                <label>Day of Month (1–31)</label>
                <input id="inTmMonthDay" type="number" min="1" max="31" value="1">
              </div>
              <div class="field" id="wrapTmHour">
                <label>Hour (0–23)</label>
                <input id="inTmHour" type="number" min="0" max="23" value="3">
              </div>
              <div class="field" id="wrapTmMin">
                <label>Minute (0–59)</label>
                <input id="inTmMin" type="number" min="0" max="59" value="0">
              </div>
            </div>
            <div style="display:flex;justify-content:flex-end;gap:8px">
              <button class="btn" id="btnTmReset">Sync Live</button>
              <button class="btn btn-primary" id="btnSaveTmReboot">Save Schedule</button>
            </div>
          </div>

          <div class="card">
            <div class="card-h">
              <div><h2 class="card-t">User Management &amp; Device Power</h2><div class="card-sub">Health monitor, stock screen refresh &amp; safe reboot</div></div>
            </div>
            <div id="sysSettingsForm" class="grid" style="gap:10px;margin-bottom:14px">
              <div class="switch-row">
                <div><strong>Network Health Monitor</strong><div class="card-sub">/restful/sysadm/nw_health_monitor</div></div>
                <select id="inHealthMon" class="sel-sm" style="height:34px">
                  <option value="1">Enabled (1)</option>
                  <option value="0">Disabled (0)</option>
                </select>
              </div>
              <div class="switch-row">
                <div><strong>Stock WebUI Refresh Interval</strong><div class="card-sub">/restful/sysadm/screen_refresh_time (0 = Off)</div></div>
                <input id="inRefreshTime" type="number" min="0" max="3600" style="width:96px;height:34px;padding:0 10px;border-radius:8px;border:1px solid var(--border2);background:var(--card)">
              </div>
            </div>
            <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap">
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="btn btn-danger" id="btnRebootOpen">Manual Reboot ODU…</button>
                <button class="btn btn-danger" id="btnUninstallOpen">Uninstall JManager…</button>
              </div>
              <button class="btn btn-primary" id="btnSaveSysSettings">Save System Settings</button>
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 11: ACS GUARD & SHELL -->
      <section class="tab" id="tab-guard">
        <div class="grid g2">
          <div class="card">
            <div class="card-h"><h2 class="card-t">ACS / FOTA / Persistence Guard</h2><span class="pill ok" id="sysGuardPill">—</span></div>
            <div class="kv-list" id="sysGuardKv" style="margin-bottom:12px"></div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn btn-primary" id="btnBootRestore">Run boot_restore.sh Now</button>
            </div>
            <pre class="term-out" id="restoreOut" style="margin-top:10px;min-height:60px;display:none"></pre>
          </div>
          <div class="card">
            <div class="card-h"><h2 class="card-t">Persistent Access &amp; Safety Notes</h2></div>
            <div class="notice ok" id="guardAccessNotice" style="margin-bottom:10px">
              <strong>Local Shell Access:</strong> Connect with the credentials configured during your ODU root setup (<span class="mono">root</span> over Telnet / SSH).
            </div>
            <div class="notice" id="guardArchNotice">
              JManager keeps the OEM web UI unmodified at <span class="mono">/</span> and queries telemetry through your device profile adapter over CGI.
            </div>
          </div>
        </div>
      </section>

      <!-- TAB 12: SMS MESSAGES & VOWIFI -->
      <section class="tab" id="tab-sms">
        <div class="card" id="cardVoWifiStatus" style="margin-bottom:14px">
          <div class="card-h">
            <div>
              <h2 class="card-t">VoWiFi Calling &amp; SIP Bridge</h2>
              <div class="card-sub">On-device native IMS registration (<span class="mono">jodu-ims</span>) &amp; LAN SIP server for Zoiper / Linphone</div>
            </div>
            <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
              <span class="pill" id="imsRegPill">IMS: Checking…</span>
              <span class="pill" id="sipClientPill">SIP: Idle</span>
              <button class="btn btn-sm" id="btnSipRefresh">Refresh</button>
            </div>
          </div>
          <div class="grid g2">
            <div class="kv-list" id="vowifiKvList"></div>
            <div class="kv-list" id="sipCredKvList"></div>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:10px">
            <button class="btn btn-sm" id="btnSipPwToggle">Show SIP Password</button>
            <button class="btn btn-sm" id="btnSipPwCopy">Copy SIP Password</button>
            <span class="card-sub" style="margin:0">Point Zoiper/Linphone (UDP) directly at the ODU LAN IP &amp; port — no PC needed.</span>
          </div>
        </div>
        <div class="grid g2">
          <div class="card" id="cardSmsInbox">
            <div class="card-h">
              <div>
                <h2 class="card-t">SMS Inbox</h2>
                <div class="card-sub" id="smsInboxSub">VoWiFi IMS &amp; modem SMS inbox / outbox</div>
              </div>
              <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
                <span class="pill" id="smsStorePill">ME 0/23 · SM 0/10</span>
                <span class="pill" id="smsSmscPill">SMSC: —</span>
                <button class="btn btn-sm" id="btnSmsMarkRead" style="display:none">Mark Read</button>
                <button class="btn btn-sm btn-primary" id="btnSmsRefresh">Refresh Inbox</button>
              </div>
            </div>
            <div class="switch-row" id="smsAtConfigRow" style="margin-bottom:12px">
              <div>
                <strong>SMS Domain (<span class="mono">AT+CGSMS</span>)</strong>
                <div class="card-sub">Packet Switched (PS / 5G NAS) vs Circuit Switched (CS)</div>
              </div>
              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                <select id="smsCgsmsSel" class="sel-sm" style="height:32px">
                  <option value="0">0 — PS / 5G NAS</option>
                  <option value="1">1 — CS Only (Stock)</option>
                  <option value="2">2 — PS Preferred</option>
                  <option value="3">3 — CS Preferred</option>
                </select>
                <button class="btn btn-sm" id="btnSmsCfgSave">Apply</button>
              </div>
            </div>
            <div class="sms-list" id="smsInboxList">
              <div class="notice">Click <strong>Refresh Inbox</strong> to read SMS messages.</div>
            </div>
          </div>

          <div class="card" id="cardSmsCompose">
            <div class="card-h">
              <div>
                <h2 class="card-t">Send SMS</h2>
                <div class="card-sub" id="smsComposeSub">Sends via VoWiFi IMS when online (falls back to AT PDU if offline)</div>
              </div>
              <span class="pill blue" id="smsCounterPill">0 / 160 · GSM-7</span>
            </div>
            <div class="field" style="margin-bottom:11px">
              <label>Recipient Phone Number</label>
              <input id="inSmsTo" type="text" placeholder="+9198XXXXXXXX or 10-digit number" maxlength="24">
            </div>
            <div class="field" style="margin-bottom:11px">
              <label>Message Text</label>
              <textarea id="inSmsText" placeholder="Type your SMS message…" maxlength="1500"></textarea>
            </div>
            <div class="notice blue" id="smsDomainTip" style="margin-bottom:12px">
              <strong>5G SA Tip:</strong> On Jio 5G SA (no 2G/3G fallback), if sending returns a <span class="mono">+CMS ERROR</span> under stock <span class="mono">CS Only (1)</span>, switch SMS Domain to <strong>PS Preferred (2)</strong> or <strong>PS / 5G NAS (0)</strong> and retry.
            </div>
            <div style="display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap">
              <button class="btn" id="btnSmsClear">Clear</button>
              <button class="btn btn-primary" id="btnSmsSend">Send SMS</button>
            </div>
            <div class="notice" id="smsSendStatus" style="margin-top:10px;display:none"></div>
          </div>
        </div>
      </section>
    </div>
  </div>
</div>

<div class="toasts" id="toasts"></div>
<div class="modal-bg" id="rebootModal">
  <div class="modal">
    <h3 style="margin:0 0 8px;font-size:16px">Confirm ODU Reboot</h3>
    <p style="margin:0 0 12px;color:var(--muted);font-size:13px">Internet connectivity will drop for ~60–90 seconds while the outdoor unit restarts. boot_guard &amp; ACS block remain active.</p>
    <div class="field" style="margin-bottom:14px">
      <label>Type REBOOT to confirm</label>
      <input id="rebootConfirmIn" type="text" placeholder="REBOOT">
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px">
      <button class="btn" id="btnRebootCancel">Cancel</button>
      <button class="btn btn-danger" id="btnRebootGo">Reboot Now</button>
    </div>
  </div>
</div>

<div class="modal-bg" id="uninstallModal">
  <div class="modal">
    <h3 style="margin:0 0 8px;font-size:16px">Safely Uninstall JManager</h3>
    <p id="uninstallDesc" style="margin:0 0 10px;color:var(--muted);font-size:13px">Removes JManager's CGI script (or restores your <span class="mono">.bak</span> file if one existed) and clears <span class="mono">/tmp/jm_*</span> cache. Your stock OEM WebUI (<span class="mono">/</span>), 5G/LAN settings, ADB/Telnet/SSH access, and ACS/FOTA guards stay untouched.</p>
    <div class="field" id="uninstallConfirmWrap" style="margin-bottom:14px">
      <label>Type UNINSTALL to confirm</label>
      <input id="uninstallConfirmIn" type="text" placeholder="UNINSTALL">
    </div>
    <div id="uninstallResultBox" class="notice" style="display:none;margin-bottom:12px"></div>
    <div style="display:flex;justify-content:flex-end;gap:8px">
      <button class="btn" id="btnUninstallCancel">Cancel</button>
      <button class="btn btn-danger" id="btnUninstallGo">Uninstall JManager</button>
      <a class="btn btn-primary" id="btnOpenStockUi" href="/" style="display:none;text-decoration:none">Open Stock WebUI (/)</a>
    </div>
  </div>
</div>

<script>
(() => {
  const $ = (id) => document.getElementById(id);
  const rawPoll = localStorage.getItem('jm_poll_ms');
  const savedPoll = rawPoll !== null ? Number(rawPoll) : NaN;
  const state = {
    data: null,
    pollMs: (Number.isFinite(savedPoll) && savedPoll >= 0) ? savedPoll : 5000,
    timer: null,
    fetching: false,
    activeTab: 'home',
    lastPollMode: '',
    masked: localStorage.getItem('jm_mask') === '1',
    theme: localStorage.getItem('jm_theme') || 'light',
    prevCpu: null,
    prevModem: null,
    prevNet: null,
    tputHist: [],
    peakRsrp: null,
    peakSinr: null,
    beepOn: false,
    audioCtx: null,
    lastMidTs: 0,
    hasAll: false,
    stAbort: null,
    stRunning: false,
    stServersLoaded: false,
    stOoklaList: [],
    stMlabList: [],
    smsData: null,
    smsLoaded: false,
    sipData: null,
    sipShowPw: false,
  };

  function esc(v) {
    return String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  }
  function setShow(id, yes) { const el = $(id); if (el) el.style.display = yes ? '' : 'none'; }
  function R(obj) { return (obj && obj.Status === 'ok' && obj.Result) ? obj.Result : {}; }
  function num(v, d = NaN) { const n = Number(v); return Number.isFinite(n) ? n : d; }
  function maskStr(v) {
    const s = String(v ?? '');
    if (!state.masked || !s || s === '—' || s === 'N/A') return s;
    if (s.length <= 4) return '••••';
    return s.slice(0, 2) + '••••••' + s.slice(-3);
  }
  function fmtBytes(b) {
    const n = num(b, 0);
    if (n >= 1e9) return (n / 1e9).toFixed(2) + ' GB';
    if (n >= 1e6) return (n / 1e6).toFixed(2) + ' MB';
    if (n >= 1e3) return (n / 1e3).toFixed(1) + ' KB';
    return n + ' B';
  }
  function fmtRate(bps) {
    const mbps = (Math.max(0, num(bps, 0)) * 8) / 1e6;
    return mbps.toFixed(2) + ' Mbps';
  }
  function fmtDur(sec) {
    const s = Math.max(0, Math.floor(num(sec, 0)));
    const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
    return (d ? d + 'd ' : '') + String(h).padStart(2,'0') + ':' + String(m).padStart(2,'0') + ':' + String(r).padStart(2,'0');
  }
  function toast(msg, ok = true) {
    const el = document.createElement('div');
    el.className = 'toast ' + (ok ? 'ok' : 'bad');
    el.textContent = msg;
    $('toasts').appendChild(el);
    setTimeout(() => el.remove(), 4500);
  }
  function kvHtml(rows) {
    return rows.map(([k, v, mask]) => {
      const shown = mask ? maskStr(v) : (v ?? '—');
      return `<div class="kv"><span class="kv-k">${esc(k)}</span><span class="kv-v mono">${esc(shown || '—')}</span></div>`;
    }).join('');
  }
  function jmRow(k, v, mask = false, pillClass = '') {
    const shown = mask ? maskStr(v) : (v ?? '—');
    const valHtml = pillClass
      ? `<span class="pill ${pillClass}">${esc(shown || '—')}</span>`
      : `<span class="jm-row-v mono">${esc(shown || '—')}</span>`;
    return `<div class="jm-row"><span class="jm-row-k">${esc(k)}</span>${valHtml}</div>`;
  }
  function jmMeterRow(k, valStr, pct, col) {
    const w = Math.max(3, Math.min(100, pct));
    return `<div class="jm-row">
      <span class="jm-row-k">${esc(k)}</span>
      <div class="jm-meter">
        <div class="jm-mbar"><div class="jm-mfill" style="width:${w.toFixed(1)}%;background:${col}"></div></div>
        <span class="jm-row-v mono" style="min-width:74px">${esc(valStr)}</span>
      </div>
    </div>`;
  }
  function tempColor(c) {
    if (c >= 75) return 'var(--red)';
    if (c >= 60) return 'var(--amber)';
    if (c >= 45) return 'var(--cyan)';
    return 'var(--green)';
  }
  function tempTilesHtml(list, all) {
    const filtered = all ? list : list.filter(t => t.primary);
    return filtered.map(t => {
      const pct = Math.max(5, Math.min(100, ((t.c - 15) / 75) * 100));
      const col = tempColor(t.c);
      return `<div class="temp-tile">
        <div class="temp-row">
          <div><div class="temp-name">${esc(t.label)}</div><div class="temp-sub">${esc(t.type)}</div></div>
          <div class="temp-val" style="color:${col}">${t.c.toFixed(1)}°</div>
        </div>
        <div class="meter-track"><div class="meter-fill" style="width:${pct.toFixed(1)}%;background:${col}"></div></div>
      </div>`;
    }).join('');
  }
  function meterHtml(label, valStr, pct, col) {
    const w = Math.max(2, Math.min(100, pct));
    return `<div>
      <div class="meter-top"><span style="color:var(--muted)">${esc(label)}</span><strong class="mono">${esc(valStr)}</strong></div>
      <div class="meter-track"><div class="meter-fill" style="width:${w.toFixed(1)}%;background:${col}"></div></div>
    </div>`;
  }

  function applyTheme() {
    document.documentElement.setAttribute('data-theme', state.theme);
    const maskStyle = state.masked ? 'border-color:var(--blue-bd);color:var(--blue-hi)' : '';
    $('btnMask').setAttribute('style', maskStyle);
    if ($('btnHomeMask')) $('btnHomeMask').setAttribute('style', maskStyle);
  }

  function playBeep(sinr, rsrp) {
    if (!state.beepOn) return;
    try {
      if (!state.audioCtx) state.audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const ctx = state.audioCtx;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      const score = Math.max(0, Math.min(1, ((num(sinr, -5) + 10) / 35 + (num(rsrp, -110) + 130) / 55) / 2));
      osc.frequency.value = 320 + score * 680;
      gain.gain.value = 0.04;
      osc.connect(gain); gain.connect(ctx.destination);
      osc.start(); osc.stop(ctx.currentTime + 0.07);
    } catch (_) {}
  }

  function renderSparkline() {
    const pts = state.tputHist;
    const box = $('tputSpark');
    if (pts.length < 2) { box.innerHTML = '<div style="height:100%;display:grid;place-items:center;color:var(--dim);font-size:12px">Collecting throughput samples…</div>'; return; }
    const w = 520, h = 84, pad = 6;
    const maxV = Math.max(125000, ...pts.map(p => Math.max(p.rx, p.tx)));
    const mkPath = (key) => pts.map((p, i) => {
      const x = pad + (i / (pts.length - 1)) * (w - pad * 2);
      const y = h - pad - (p[key] / maxV) * (h - pad * 2);
      return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(' ');
    const peakMbps = ((maxV * 8) / 1e6).toFixed(1);
    box.innerHTML = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" style="width:100%;height:100%">
      <text x="6" y="13" fill="var(--dim)" font-size="10">${peakMbps} Mbps</text>
      <path d="${mkPath('rx')}" fill="none" stroke="var(--blue-hi)" stroke-width="2.2"/>
      <path d="${mkPath('tx')}" fill="none" stroke="var(--green)" stroke-width="2"/>
    </svg>`;
  }

  function computeLiveMetrics(d) {
    let cpuPct = num(R(d.cpu_api).cur_usage, 0);
    if (d.sys && d.sys.cpu && d.sys.cpu.total > 0) {
      if (state.prevCpu && d.sys.cpu.total > state.prevCpu.total) {
        const dt = d.sys.cpu.total - state.prevCpu.total;
        const db = d.sys.cpu.busy - state.prevCpu.busy;
        cpuPct = Math.max(0, Math.min(100, (db / dt) * 100));
      }
      state.prevCpu = d.sys.cpu;
    }

    const tp = R(d.throughput);
    let rxBps = num(String(tp.avg_rx ?? '0').trim(), 0);
    let txBps = num(String(tp.avg_tx ?? '0').trim(), 0);
    let srcLabel = '5G modem (64-bit baseband)';
    const mRx = num(tp.rx, NaN), mTx = num(tp.tx, NaN);
    const up = num(d.sys && d.sys.uptime, 0);

    if (Number.isFinite(mRx) && Number.isFinite(mTx) && up > 0) {
      if (state.prevModem && up > state.prevModem.up) {
        const dt = up - state.prevModem.up;
        const drx = mRx - state.prevModem.rx;
        const dtx = mTx - state.prevModem.tx;
        if (drx >= 0 && dtx >= 0 && dt >= 0.4) { rxBps = drx / dt; txBps = dtx / dt; }
      }
      state.prevModem = { rx: mRx, tx: mTx, up };
    } else {
      const r0 = d.sys && d.sys.net && (d.sys.net.rmnet_ipa0 || d.sys.net.rmnet_data0);
      if (r0 && up > 0) {
        srcLabel = 'netdev fallback';
        if (state.prevNet && up > state.prevNet.up) {
          const dt = up - state.prevNet.up;
          const drx = r0.rx_bytes - state.prevNet.rx;
          const dtx = r0.tx_bytes - state.prevNet.tx;
          if (drx >= 0 && dtx >= 0) { rxBps = drx / dt; txBps = dtx / dt; }
        }
        state.prevNet = { rx: r0.rx_bytes, tx: r0.tx_bytes, up };
      }
    }
    state.tputHist.push({ rx: rxBps, tx: txBps });
    if (state.tputHist.length > 45) state.tputHist.shift();
    return { cpuPct, rxBps, txBps, srcLabel };
  }

  function updateLanModeVisibility() {
    const m = $('inOpMode').value;
    const bt = $('inBridgeType').value;
    document.querySelectorAll('.mode-opt').forEach(b => b.classList.toggle('selected', b.dataset.opm === m));
    $('wrapBridgeType').style.display = (m === '0') ? '' : 'none';
    $('wrapBridgeMac').style.display = (m === '0' && bt === '0') ? '' : 'none';
    $('wrapModeConfirm').style.display = (m === '1') ? 'none' : 'flex';
    const w = $('lanModeWarn');
    if (m === '1') {
      w.className = 'notice ok';
      w.textContent = 'Router Mode active: NAT, DHCP Server, and 192.168.225.1 local web console remain reachable over Ethernet/Wi-Fi.';
    } else if (m === '0') {
      w.className = 'notice warn';
      w.textContent = 'Bridge Mode passes the carrier IP straight to your downstream router. Local management at 192.168.225.1 will become unreachable until you connect to USB ADB or factory reset.';
    } else {
      w.className = 'notice bad';
      w.textContent = 'EoGRE Mode disables 192.168.225.1 IPv4 LAN access. Management requires IPv6 [fd53:7cb8:383::1] or USB ADB.';
    }
  }

  function updateTmVisibility() {
    const m = $('inTmMode').value;
    $('wrapTmWeekDay').style.display = (m === '1') ? '' : 'none';
    $('wrapTmMonthDay').style.display = (m === '2') ? '' : 'none';
    $('wrapTmHour').style.display = (m === 'never') ? 'none' : '';
    $('wrapTmMin').style.display = (m === 'never') ? 'none' : '';
  }

  function opModeLabel(opm) {
    if (opm.mode === '1') return 'Router';
    if (opm.mode === '0') return opm.bridge_type === '0' ? `Bridge (${opm.mac || 'MAC'})` : 'Bridge (Auto)';
    if (opm.mode === '2') return 'EoGRE';
    return opm.mode ? `Mode ${opm.mode}` : '—';
  }

  function applyCapabilities(dm, f) {
    if (!dm && !f) return;
    if (dm && Object.keys(dm).length) {
      if (dm.title) document.title = dm.title;
      if ($('brandTitle')) $('brandTitle').textContent = 'JManager';
      if ($('brandSub')) $('brandSub').textContent = `${dm.vendor ? dm.vendor + ' ' : ''}${dm.name || 'ODU'} Console`;
      if ($('stockUiLink') && dm.stock_ui_url) $('stockUiLink').href = dm.stock_ui_url;
      if ($('guardAccessNotice') && dm.access_hint_ip) {
        $('guardAccessNotice').innerHTML = `<strong>Local Shell Access:</strong> Connect via your ODU root setup credentials (for example <span class="mono">telnet ${esc(dm.access_hint_ip)}</span> or <span class="mono">ssh root@${esc(dm.access_hint_ip)}</span>).`;
      }
      if ($('guardArchNotice')) {
        $('guardArchNotice').innerHTML = `JManager keeps the OEM web UI unmodified at <span class="mono">${esc(dm.stock_ui_url || '/')}</span> and queries telemetry cleanly via its active device profile (<span class="mono">${esc(dm.id || 'custom')}</span>).`;
      }
      if ($('pciPresetsRow') && !$('pciPresetsRow').dataset.init) {
        $('pciPresetsRow').dataset.init = '1';
        const presets = Array.isArray(dm.arfcn_presets) ? dm.arfcn_presets : [];
        $('pciPresetsRow').innerHTML = presets.map(a => `<button class="btn btn-sm" onclick="setArfcnPreset('${esc(a)}')">Preset ${esc(a)}</button>`).join('');
      }
    }
    if (f && Object.keys(f).length) {
      const navShow = (tab, yes) => {
        document.querySelectorAll('.nav-item').forEach(b => { if (b.dataset.tab === tab) b.style.display = yes ? '' : 'none'; });
      };
      const hasBandLock = f.band_lock !== false;
      navShow('locks', !!(f.pci_lock || hasBandLock));
      if ($('navLockLabel')) $('navLockLabel').textContent = hasBandLock ? 'Band & PCI Locking' : 'PCI Cell Locking';
      if (typeof TAB_META !== 'undefined' && TAB_META.locks) {
        TAB_META.locks = hasBandLock
          ? ['Band & PCI Locking', 'Band & PCI Locking', 'Force specific NR5G tower PCI / ARFCN or restrict supported bands']
          : ['PCI Cell Locking', '5G NR PCI Cell Locking', 'Force specific NR5G tower PCI & ARFCN (band locking disabled for device safety)'];
        if (state.activeTab === 'locks') {
          $('crumbTitle').textContent = TAB_META.locks[0];
          $('pageTitle').textContent = TAB_META.locks[1];
          $('pageSub').textContent = TAB_META.locks[2];
        }
      }
      navShow('scanner', f.cell_scanner !== false);
      navShow('sms', f.sms !== false);
      navShow('lanset', f.lan_settings !== false);
      navShow('speedtest', f.speedtest !== false);
      navShow('thermals', f.thermals !== false);
      navShow('diag', f.diagnostics !== false);
      navShow('sysmgmt', !!(f.scheduled_reboot || f.reboot || f.uninstall));
      navShow('guard', f.guard_status !== false);
      setShow('cardPciLock', f.pci_lock !== false);
      if ($('cardPciLock')) $('cardPciLock').classList.toggle('span2', !hasBandLock);
      setShow('cardBandLock', hasBandLock);
      setShow('cardTmReboot', f.scheduled_reboot !== false);
      setShow('btnLanRestart', f.lan_restart !== false);
      setShow('btnRebootOpen', f.reboot !== false);
      setShow('btnUninstallOpen', f.uninstall !== false);
      setShow('btnQuickReboot', f.reboot !== false);
      setShow('btnQuickLan', f.lan_settings !== false);
      setShow('btnQuickSpeedtest', f.speedtest !== false);
      setShow('btnGoSpeedtest', f.speedtest !== false);
      setShow('pillGuard', f.guard_status !== false);
      setShow('homeGuardMini', f.guard_status !== false);
      setShow('btnBootRestore', f.boot_restore !== false);
      setShow('cardVoWifiStatus', !!f.vowifi);
    }
  }

  function renderAll() {
    const d = state.data;
    if (!d) return;
    const dm = d.device || {}, feat = d.features || {};
    applyCapabilities(dm, feat);
    const sa = R(d.sa), ex = R(d.sa_ex), st = R(d.status), rrc = R(d.rrc);
    const dev = R(d.dev), fw = R(d.fw), hw = R(d.hw), ser = R(d.serial);
    const clock = R(d.cell_lock), cell = R(d.cell), ca = R(d.ca);
    const pdu = R(d.pdu), reg = R(d.reg_stats), rrcrel = R(d.rrc_rel);
    const wan4 = R(d.wan4), wan6 = R(d.wan6), traf = R(d.traffic), trafD = R(d.traffic_daily), trafM = R(d.traffic_monthly);
    const tp = R(d.throughput), eth = R(d.eth), opm = R(d.opmode), apn = R(d.apn), prof = R(d.profile);
    const lan = R(d.lan_cfg), dhcp = R(d.lan_dhcp), dns = R(d.lan_dns), l6 = R(d.lan6_cfg), rvd = R(d.lan6_radvd);
    const bcap = R(d.band_cap), b5 = R(d.band_5g), b4 = R(d.band_4g), bfail = R(d.band_fail);
    const tmr = R(d.tm_reboot), hmon = R(d.health_mon), sref = R(d.refresh_time);
    const temps = Array.isArray(d.temps) ? d.temps : [];
    const { cpuPct, rxBps, txBps, srcLabel } = computeLiveMetrics(d);

    const attached = st.attach_status === '1';
    const simOk = st.sim_status === '1';
    const rsrp = num(sa.rsrp, -140), rsrq = num(sa.rsrq, -20), sinr = num(sa.sinr, -10);
    const cpuT = temps.find(t => t.type === 'cpu0-0-usr') || temps[0];
    const peakT = temps.reduce((m, t) => Math.max(m, t.c), 0);
    const g = d.guard || {};
    const acsOff = R(g.tr069).enable === '0';
    const fotaOff = R(g.fota).enable === '0';
    const guarded = acsOff && fotaOff && g.boot_guard_alive;

    // Topbar & sidebar pills
    $('pillRadio').className = 'pill ' + (attached ? 'ok' : 'warn');
    $('pillRadioTxt').textContent = attached ? 'Online' : 'Searching';
    $('pillTech').textContent = (sa.type || st.tech_status || '5G').replace('_', ' ');
    $('pillCpuTemp').textContent = cpuT ? `CPU ${cpuT.c.toFixed(1)}°C` : 'CPU —';
    $('pillGuard').className = 'pill ' + (guarded ? 'ok' : 'warn');
    $('pillGuard').textContent = guarded ? 'Guarded' : 'Check Guard';
    $('navTempBadge').textContent = cpuT ? `${cpuT.c.toFixed(0)}°C` : '—°C';
    $('navPciBadge').textContent = 'PCI ' + (sa.pci || '—');
    $('navLockBadge').textContent = clock.enable === '1' ? 'Locked' : 'Auto';
    $('navOpModeBadge').textContent = opm.mode === '0' ? 'Bridge' : opm.mode === '2' ? 'EoGRE' : 'Router';
    $('sideModel').textContent = hw.Model || dm.name || 'ODU Device';
    $('sideTechBadge').textContent = (sa.type || '5G SA').replace('_', ' ');
    $('sideFw').textContent = fw.apps || '—';

    // Home Tab: Network Status Hero Circles
    $('ovAttachPill').className = 'pill ' + (attached ? 'ok' : 'warn');
    $('ovAttachPill').innerHTML = `<span class="dot"></span>${attached ? 'Connected' : 'Searching'}`;
    const techNice = (sa.type || st.tech_status || '5G SA').replace('_', ' ');
    $('nvTechHero').textContent = techNice.includes('5G') ? '5G' : (techNice || 'NR');
    $('nvTech').textContent = techNice;
    $('nvTechBadge').className = 'hc-badge ' + (attached ? '' : 'warn');
    $('nvTechBadge').textContent = attached ? '✓' : '!';
    $('nvSim').textContent = simOk ? 'SIM 1 Ready' : 'No SIM';
    $('nvSimBadge').className = 'hc-badge ' + (simOk ? '' : 'bad');
    $('nvSimBadge').textContent = simOk ? '✓' : '×';
    $('nvSvcOrb').className = 'hc-orb ' + (attached ? 'svc-ok' : 'svc-bad');
    $('nvSvcBadge').className = 'hc-badge ' + (attached ? '' : 'bad');
    $('nvSvcBadge').textContent = attached ? '✓' : '!';
    $('nvService').textContent = attached ? (st.network_name || 'Connected') : 'No Service';

    const rrcTxt = rrc.nr_rrc_state === '1' ? 'Connected (RRC 1)' : `Idle (${rrc.nr_rrc_state ?? '—'})`;
    $('homeNetRows').innerHTML =
      jmRow('Operator / PLMN', `${st.plmn_name || st.network_name || '—'} (${cell.mcc || '—'}-${cell.mnc || '—'})`) +
      jmRow('RRC & Session State', `${rrcTxt} · ${prof.apn_name || '—'} (MTU ${apn.mtu || lan.mtu || '—'})`) +
      jmRow('Ethernet LAN Link', eth.link_status ? `${eth.link_status} · ${eth.speed || ''} ${eth.duplex_mode || ''}` : '—');

    // Home Tab: 5G Primary Status horizontal .jm-row strips
    const bwMhz = sa.bandwidth ? Number(sa.bandwidth).toFixed(0) : '—';
    $('sigMeta').textContent = `Band ${sa.band || 'n78'} · ${bwMhz} MHz · Rel ${ex.nr_release_ver || '15'}`;
    const sigLvl = num(sa.signal_strength || st.signal_level, 0);
    const qName = sigLvl >= 4 ? 'Excellent' : sigLvl === 3 ? 'Good' : sigLvl === 2 ? 'Fair' : 'Weak';
    $('sigQualityTxt').textContent = `${qName} (${sigLvl}/5)`;
    $('sigQualityTxt').style.color = sigLvl >= 3 ? 'var(--green)' : sigLvl === 2 ? 'var(--amber)' : 'var(--red)';
    $('sigBars').innerHTML = [1,2,3,4,5].map(i => {
      const cls = ['sig-bar', i <= sigLvl ? 'on' : '', sigLvl <= 1 ? 'bad' : sigLvl === 2 ? 'warn' : ''].join(' ');
      return `<div class="${cls}" style="height:${6 + i*3}px"></div>`;
    }).join('');
    $('homePrimaryRows').innerHTML =
      jmRow('Band', `${sa.band || 'n78'} (${bwMhz} MHz)`, false, 'blue') +
      jmRow('NR-ARFCN (DL / UL)', `${sa.dl_arfcn || '—'} / ${sa.ul_arfcn || '—'}`) +
      jmRow('PCI / Cell Lock', `PCI ${sa.pci || '—'} · ${clock.enable === '1' ? `Locked (${clock.pci})` : 'Auto'}`) +
      jmMeterRow('RSRP', `${sa.rsrp ?? '—'} dBm`, ((rsrp + 135) / 60) * 100, rsrp >= -90 ? 'var(--green)' : rsrp >= -105 ? 'var(--blue-hi)' : 'var(--amber)') +
      jmMeterRow('RSRQ', `${Number(rsrq).toFixed(1)} dB`, ((rsrq + 22) / 19) * 100, rsrq >= -10 ? 'var(--green)' : rsrq >= -15 ? 'var(--blue-hi)' : 'var(--amber)') +
      jmMeterRow('SINR', `${sa.sinr ?? '—'} dB`, ((sinr + 10) / 40) * 100, sinr >= 13 ? 'var(--green)' : sinr >= 3 ? 'var(--blue-hi)' : 'var(--amber)');
    $('ovSignalChips').innerHTML = [
      ['MIMO DL', ex.mimo_dl], ['Mod', ex.modulation_dl], ['MCS', ex.mcs],
      ['CQI', ex.cqi], ['BLER', (ex.bler_dl ?? '0') + '%'], ['RB', ex.resource_block], ['TA', sa.ta]
    ].map(([k,v]) => `<div class="chip"><span>${k}</span>${esc(v ?? '—')}</div>`).join('');

    // Home Tab: Throughput & Thermals sister card
    $('tputSource').textContent = srcLabel;
    $('spdDown').textContent = fmtRate(rxBps);
    $('spdUp').textContent = fmtRate(txBps);
    $('totDown').textContent = `Boot RX: ${tp.rx ? fmtBytes(tp.rx) : '—'}${traf.rx ? ` · Sess: ${traf.rx}` : ''}`;
    $('totUp').textContent = `Boot TX: ${tp.tx ? fmtBytes(tp.tx) : '—'}${traf.tx ? ` · Sess: ${traf.tx}` : ''}`;
    renderSparkline();
    $('ovTrafficChips').innerHTML = [
      ['Session', traf.total || '—'],
      ['Today', trafD.total ? `${trafD.total} (↓${trafD.rx} ↑${trafD.tx})` : '—'],
      ['Month', trafM.total ? `${trafM.total} (↓${trafM.rx} ↑${trafM.tx})` : '—'],
      ['Active', traf.used_time || '—'],
    ].map(([k,v]) => `<div class="chip"><span>${k}</span>${esc(v)}</div>`).join('');

    const prio = {'cpu0-0-usr':1,'pmxprairie_tz':2,'mdm-q6-usr':3,'modem-skin-usr':4,'ipa-usr':5,'modem-lte-sub6-pa1':6};
    const topTemps = [...temps].filter(t => t.primary).sort((a, b) => (prio[a.type] || 99) - (prio[b.type] || 99)).slice(0, 6);
    $('ovHotTemp').textContent = `Peak ${peakT.toFixed(1)}°C`;
    $('ovHotTemp').className = 'pill ' + (peakT >= 75 ? 'bad' : peakT >= 60 ? 'warn' : 'ok');
    $('ovTemps').innerHTML = tempTilesHtml(topTemps, true);
    const mem = (d.sys && d.sys.mem) ? d.sys.mem : {};
    const memPct = mem.total_kb ? (mem.used_kb / mem.total_kb) * 100 : 0;
    const memTxt = mem.total_kb ? `${(mem.used_kb/1024).toFixed(0)}/${(mem.total_kb/1024).toFixed(0)} MB (${memPct.toFixed(0)}%)` : `${R(d.mem_api).cur_usage || '—'} MB`;
    $('ovLoadMeters').innerHTML =
      meterHtml('CPU Usage', `${cpuPct.toFixed(0)}% (load ${d.sys?.load?.[0] ?? '—'})`, cpuPct, cpuPct > 80 ? 'var(--red)' : 'var(--blue-hi)') +
      meterHtml('RAM Usage', memTxt, memPct, memPct > 85 ? 'var(--amber)' : 'var(--cyan)');

    // Home Tab: Right Tall Device Information Card + 2 Uptime Mini-Cards
    $('ovClock').textContent = R(d.sntp).time || '—';
    const hwModel = hw.Model || dm.name || 'ODU Device';
    const hwRev = hw['PCB REV'] ? ` (Rev ${hw['PCB REV']})` : '';
    $('devHeroTitle').textContent = `${hwModel}${hwRev}`;
    $('devHeroSub').textContent = `${hw['RF Band SKU'] || dm.soc || dm.vendor || 'Cellular ODU'} · OpMode: ${opModeLabel(opm)}`;
    $('homeDevRows').innerHTML =
      jmRow('Firmware', fw.apps || '—') +
      jmRow('Serial Number', ser.serial_number || '—', true) +
      jmRow('IMEI', dev.imei || '—', true) +
      jmRow('IMSI / MSISDN', `${dev.imsi || '—'} / ${dev.msisdn || '—'}`, true) +
      jmRow('ICCID', dev.iccid || '—', true) +
      jmRow('LAN IP / MAC', `${lan.ipaddr || dm.access_hint_ip || '—'} · ${R(d.lan_mac).macaddr || '—'}`) +
      jmRow('WAN IPv4', wan4.ip || '—') +
      jmRow('WAN IPv6', wan6.ip || '—', true);
    $('homeConnUp').textContent = fmtDur(wan4.connect_time);
    $('homeDevUp').textContent = fmtDur(R(d.uptime_api).up_time || d.sys?.uptime);
    $('homeGuardMini').innerHTML =
      jmRow('ACS & FOTA Guard', guarded ? 'Protected (0 / BootGuard)' : 'Check Guard Tab', false, guarded ? 'ok' : 'warn') +
      jmRow('ADB & Console', `ADB=${g.adbd_flag || '—'} · ${g.usb_comp || '—'} · Telnet :23`);

    // Tab 2 & 4: Cellular & Alignment
    $('cellBandBadge').textContent = `${sa.band || 'n78'} · ${bwMhz} MHz`;
    if (Number.isFinite(rsrp) && (state.peakRsrp === null || rsrp > state.peakRsrp)) state.peakRsrp = rsrp;
    if (Number.isFinite(sinr) && (state.peakSinr === null || sinr > state.peakSinr)) state.peakSinr = sinr;
    playBeep(sinr, rsrp);
    $('alignKpis').innerHTML = `
      <div class="align-kpi"><div class="hc-lbl">RSRP</div><div class="align-num" style="color:${rsrp >= -90 ? 'var(--green)' : 'var(--blue-hi)'}">${sa.rsrp ?? '—'} <small style="font-size:13px">dBm</small></div><div class="align-peak">Peak Best: ${state.peakRsrp ?? '—'} dBm</div></div>
      <div class="align-kpi"><div class="hc-lbl">SINR</div><div class="align-num" style="color:${sinr >= 10 ? 'var(--green)' : 'var(--amber)'}">${sa.sinr ?? '—'} <small style="font-size:13px">dB</small></div><div class="align-peak">Peak Best: ${state.peakSinr ?? '—'} dB</div></div>
      <div class="align-kpi"><div class="hc-lbl">RSRQ</div><div class="align-num">${Number(rsrq).toFixed(1)} <small style="font-size:13px">dB</small></div><div class="align-peak">Target: &gt; -12 dB</div></div>
      <div class="align-kpi"><div class="hc-lbl">Serving Cell</div><div class="align-num" style="color:var(--violet)">PCI ${esc(sa.pci ?? '—')}</div><div class="align-peak">Beam ${esc(ex.beam_id ?? '0')} · TA ${esc(sa.ta ?? '—')}</div></div>
    `;
    $('cellSaKv').innerHTML = kvHtml([
      ['Band / Width', `${sa.band || '—'} · ${bwMhz} MHz`],
      ['DL / UL ARFCN', `${sa.dl_arfcn || '—'} / ${sa.ul_arfcn || '—'}`],
      ['MIMO DL / UL', `${ex.mimo_dl || '—'} / ${ex.mimo_ul || '—'}`],
      ['Modulation DL / UL', `${ex.modulation_dl || '—'} / ${ex.modulation_ul || '—'}`],
      ['MCS / CQI / Rank', `${ex.mcs ?? '—'} / ${ex.cqi ?? '—'} / ${ex.rank ?? '—'}`],
      ['Resource Blocks', ex.resource_block ?? '—'],
      ['BLER DL / UL', `${ex.bler_dl ?? '0'}% / ${ex.bler_ul ?? '0'}%`],
      ['Global Cell ID', cell.gci || sa.cell_id || '—'],
    ]);
    $('cellTxKv').innerHTML = kvHtml([
      ['PUSCH TX Power', `${sa.pusch_tx_power ?? '—'} dBm`],
      ['PUCCH TX Power', `${sa.pucch_tx_power ?? '—'} dBm`],
      ['SRS TX Power', `${sa.srs_tx_power ?? '—'} dBm`],
      ['PRACH / RACH Max', `${sa.prach_tx_power ?? '—'} / ${sa.rach_max_power ?? '—'} dBm`],
      ['PDU Session / QFI', `ID ${pdu.pdu_session_id ?? '—'} · QFI ${pdu.qfi ?? '—'} · QCI ${pdu.qci ?? '—'}`],
      ['NR Registrations', `OK:${reg.num_registrations ?? '0'} Fail:${reg.num_registration_failed ?? '0'} Dereg:${reg.num_deregistrations ?? '0'}`],
      ['RRC Releases', rrcrel.count ?? '0'],
      ['SCC / CA State', ca.state === '1' ? `Active B${ca.band} (${ca.bandwidth} MHz)` : 'Inactive (Single Carrier)'],
    ]);
    $('caNote').textContent = ca.state === '1' ? `CA Active · PCI ${ca.pci}` : 'CA Inactive (state=0)';

    const canPciLock = feat.pci_lock !== false;
    const nbs = Array.isArray(R(d.neighbors).data) ? R(d.neighbors).data : [];
    const nbRows = (btnLabel) => nbs.length ? nbs.map(n => {
      const serv = n.serving_status === '1';
      return `<tr>
        <td><span class="pill ${serv ? 'ok' : ''}">${serv ? 'Serving' : 'Neighbor'}</span></td>
        <td><strong>${esc(n.pci)}</strong></td>
        <td class="mono">${esc(n.arfcn)}</td>
        <td>${esc(n.rsrp)} dBm</td>
        <td>${esc(n.rsrq)} dB</td>
        <td>${esc(n.signal_strength)}</td>
        <td>${canPciLock ? `<button class="btn btn-sm" onclick="prefillLock('${esc(n.pci)}','${esc(n.arfcn)}')">${btnLabel}</button>` : '—'}</td>
      </tr>`;
    }).join('') : '<tr><td colspan="7" style="color:var(--muted)">No neighbor cells reported</td></tr>';
    $('nbBodyCell').innerHTML = nbRows('Use in PCI Lock →');
    $('nbBodyLock').innerHTML = nbRows('Select Cell');
    $('nbBodyScan').innerHTML = nbRows('Lock Cell →');
    $('scanCountSub').textContent = `${nbs.length} cell(s) detected`;

    // Tab 3: Locks
    const locked = clock.enable === '1';
    $('pciLockStatusPill').className = 'pill ' + (locked ? 'ok' : 'warn');
    $('pciLockStatusPill').textContent = locked ? `Locked PCI ${clock.pci}` : 'Unlocked (Auto)';
    $('pciLockBanner').className = 'notice ' + (locked ? 'ok' : 'warn');
    $('pciLockBanner').textContent = locked
      ? `Active Lock: PCI ${clock.pci} · NR-ARFCN ${clock.earfcn} · Band n${clock.band}. If tower ${clock.pci} goes offline, unlock here to restore automatic failover.`
      : 'Cell Lock is currently disabled. Modem selects serving tower automatically.';
    if (!$('inPci').dataset.edited && !['inPci','inArfcn','inBand'].includes(document.activeElement?.id)) {
      if (clock.pci && clock.pci !== '0') $('inPci').value = clock.pci; else if (sa.pci) $('inPci').value = sa.pci;
      if (clock.earfcn && clock.earfcn !== '0') $('inArfcn').value = clock.earfcn; else if (sa.dl_arfcn) $('inArfcn').value = sa.dl_arfcn;
      if (clock.band && clock.band !== '0') $('inBand').value = clock.band;
    }

    if (feat.band_lock !== false) {
      const capBands = (bcap.nr5g_bands || '78').split(',').map(x => x.trim()).filter(Boolean).map(x => x.startsWith('n') ? x : 'n' + x);
      const b5On = b5.enable === '1';
      $('bandLockStatusPill').className = 'pill ' + (b5On ? 'ok' : 'warn');
      $('bandLockStatusPill').textContent = b5On ? `Locked: ${b5.alig_NR_5G || b5.pref_NR_5G || 'custom'}` : 'Auto (Unlocked)';
      $('bandCapNote').textContent = `Capability: ${capBands.join(', ')} · Active 5G pref: "${b5.alig_NR_5G || b5.pref_NR_5G || 'auto'}" (enable=${b5.enable ?? '0'}).`;
      $('bandFailMsg').textContent = `Last band switch fail reason: ${bfail.reason || 'none'}`;
      if (!$('nrBandBoxes').dataset.init) {
        $('nrBandBoxes').dataset.init = '1';
        const cur5 = new Set((b5.alig_NR_5G || b5.pref_NR_5G || '').split(',').map(x => x.trim()));
        $('nrBandBoxes').innerHTML = capBands.map(b => `<label class="band-chk"><input type="checkbox" name="b5" value="${esc(b)}" ${cur5.has(b) ? 'checked' : ''}>${esc(b.toUpperCase())}</label>`).join('');
        const cur4 = new Set((b4.alig_pref || b4.lte_pref || '').split(',').map(x => x.trim()));
        const lteList = Array.isArray(dm.lte_bands) && dm.lte_bands.length ? dm.lte_bands : ['3','5','40'];
        $('lteBandBoxes').innerHTML = lteList.map(b => `<label class="band-chk"><input type="checkbox" name="b4" value="${esc(b)}" ${cur4.has(b) ? 'checked' : ''}>LTE B${esc(b)}</label>`).join('');
      }
    }

    // Tab 5: WAN & Clients
    $('netUsageTime').textContent = `Active: ${traf.used_time || '—'}`;
    $('netUsageCards').innerHTML = [
      ['Current Session', traf.total || '—', `↓${traf.rx || '—'} · ↑${traf.tx || '—'}`],
      ['Today Usage', trafD.total || '—', `↓${trafD.rx || '—'} · ↑${trafD.tx || '—'}`],
      ['Monthly Usage', trafM.total || '—', `↓${trafM.rx || '—'} · ↑${trafM.tx || '—'}`],
      ['Since Boot (64-bit)', tp.rx ? fmtBytes(num(tp.rx,0)+num(tp.tx,0)) : '—', `↓${fmtBytes(tp.rx)} · ↑${fmtBytes(tp.tx)}`],
    ].map(([t,v,s]) => `<div class="spd-box"><div class="spd-lbl">${esc(t)}</div><div class="spd-val" style="font-size:18px">${esc(v)}</div><div class="spd-sub">${esc(s)}</div></div>`).join('');

    $('wan4Pill').textContent = wan4.ifname || 'rmnet_data0';
    $('wan4Kv').innerHTML = kvHtml([
      ['WAN IPv4', wan4.ip || '—'],
      ['Netmask / GW', `${wan4.netmask || '—'} / ${wan4.gateway || '—'}`],
      ['DNS 1 / 2', `${wan4.primary_dns || '—'} / ${wan4.secondary_dns || '—'}`],
      ['CLAT (464XLAT)', wan4.clat_capable === '1' ? 'Yes' : 'No'],
      ['Connect Time', fmtDur(wan4.connect_time)],
    ]);
    $('wan6Pill').textContent = wan6.ifname || 'rmnet_data0';
    $('wan6Kv').innerHTML = kvHtml([
      ['WAN IPv6', `${wan6.ip || '—'}/${wan6.plen || '64'}`, true],
      ['Prefix Del', `${wan6.pd_addr || '—'}/${wan6.pd_len || '0'}`, true],
      ['Gateway', wan6.gateway || '—'],
      ['DNS v6 1 / 2', `${wan6.primary_dns || '—'} / ${wan6.secondary_dns || '—'}`],
      ['Connect Time', fmtDur(wan6.connect_time)],
    ]);
    $('lanKv').innerHTML = kvHtml([
      ['Hostname', R(d.hostname).name || '—'],
      ['LAN Gateway', `${lan.ipaddr || '—'} / ${lan.netmask || '—'} (MTU ${lan.mtu || '—'})`],
      ['DHCP Pool', dhcp.enable === '1' ? `${dhcp.startip} – ${dhcp.endip}` : 'Disabled'],
      ['Custom DNS', (dns.primary_dns || dns.secondary_dns) ? `${dns.primary_dns || '—'} / ${dns.secondary_dns || '—'}` : 'Auto (WAN DNS)'],
      ['Ethernet Port', `${eth.link_status || '—'} · ${eth.speed || ''} ${eth.duplex_mode || ''}`],
      ['Operating Mode', opModeLabel(opm)],
    ]);
    const netMap = d.sys?.net || {};
    $('ifaceTblBody').innerHTML = Object.keys(netMap).sort().map(k => {
      const n = netMap[k];
      return `<tr><td class="mono"><strong>${esc(k)}</strong></td><td>${fmtBytes(n.rx_bytes)}</td><td>${n.rx_pkts}</td><td>${fmtBytes(n.tx_bytes)}</td><td>${n.tx_pkts}</td></tr>`;
    }).join('') || '<tr><td colspan="5">No interfaces</td></tr>';

    const clRes = R(d.clients);
    let clList = [];
    if (Array.isArray(clRes.data)) clList = clRes.data;
    else if (clRes.mac) clList = [clRes];
    $('navClientBadge').textContent = clList.length;
    $('clientTotalTxt').textContent = `${clList.length} connected client(s)`;
    $('clientsBody').innerHTML = clList.length ? clList.map(c => `
      <tr>
        <td><strong>${esc(c.name || 'Unknown')}</strong></td>
        <td class="mono">${esc(c.ip || '—')}</td>
        <td class="mono">${esc(maskStr(c.v6ip || '—'))}</td>
        <td class="mono">${esc(c.mac || '—')}</td>
        <td>${fmtBytes(c.rx)}</td>
        <td>${fmtBytes(c.tx)}</td>
        <td>${c.isblocked === '1' ? '<span class="pill bad">Blocked</span>' : '<span class="pill ok">Allowed</span>'}</td>
      </tr>
    `).join('') : '<tr><td colspan="7" style="color:var(--muted)">No LAN clients reported</td></tr>';

    // Tab 6: LAN Settings Sync (skip if user edited form)
    $('lanModePill').textContent = opModeLabel(opm);
    if (!$('lanModeForm').dataset.edited && !['inOpMode','inBridgeType','inBridgeMac','inModeMtu'].includes(document.activeElement?.id)) {
      if (opm.mode !== undefined) $('inOpMode').value = String(opm.mode);
      if (opm.bridge_type !== undefined) $('inBridgeType').value = String(opm.bridge_type);
      $('inBridgeMac').value = opm.mac || '';
      if (lan.mtu) $('inModeMtu').value = lan.mtu;
      updateLanModeVisibility();
    }
    if (!$('lanSettingsForm').dataset.edited && !['inLanIp','inLanMask','inLanMtu','inDhcpEn','inDhcpStart','inDhcpEnd','inDhcpLease','inDhcpDom','inDns1','inDns2'].includes(document.activeElement?.id)) {
      if (lan.ipaddr) $('inLanIp').value = lan.ipaddr;
      if (lan.netmask) $('inLanMask').value = lan.netmask;
      if (lan.mtu) $('inLanMtu').value = lan.mtu;
      if (dhcp.enable !== undefined) $('inDhcpEn').value = String(dhcp.enable);
      if (dhcp.startip) $('inDhcpStart').value = dhcp.startip;
      if (dhcp.endip) $('inDhcpEnd').value = dhcp.endip;
      if (dhcp.lease) $('inDhcpLease').value = dhcp.lease;
      $('inDhcpDom').value = dhcp.domain || '';
      $('inDns1').value = dns.primary_dns || '';
      $('inDns2').value = dns.secondary_dns || '';
    }
    const l6Entries = Object.entries(l6);
    $('lan6Kv').innerHTML = l6Entries.length ? kvHtml(l6Entries.map(([k, v]) => [k, String(v ?? '—')])) : '<div class="notice">No DHCPv6 data reported</div>';
    const rvdEntries = Object.entries(rvd);
    $('radvdKv').innerHTML = rvdEntries.length ? kvHtml(rvdEntries.map(([k, v]) => [k, String(v ?? '—')])) : '<div class="notice">No RADVD data reported</div>';

    // Tab 8: Thermals & HW
    const showAllZones = $('chkAllZones').checked;
    $('thermFullGrid').innerHTML = tempTilesHtml(temps, showAllZones);
    $('thermSysKv').innerHTML = kvHtml([
      ['CPU Live Usage', `${cpuPct.toFixed(1)}% (API: ${R(d.cpu_api).cur_usage ?? '—'}%)`],
      ['Load Avg (1/5/15m)', (d.sys?.load || []).join(' / ') || '—'],
      ['RAM Used / Total', memTxt],
      ['RAM Free / Avail', mem.total_kb ? `${(mem.free_kb/1024).toFixed(1)} / ${(mem.avail_kb/1024).toFixed(1)} MB` : '—'],
      ['Buffers / Cached', mem.total_kb ? `${(mem.buf_kb/1024).toFixed(1)} / ${(mem.cached_kb/1024).toFixed(1)} MB` : '—'],
      ['Valid Sensors Found', `${temps.length} active thermal zones`],
    ]);
    $('thermTblBody').innerHTML = temps.filter(t => showAllZones || t.primary).map(t => `
      <tr>
        <td>zone${t.zone}</td>
        <td class="mono">${esc(t.type)}</td>
        <td>${esc(t.desc)}</td>
        <td><strong style="color:${tempColor(t.c)}">${t.c.toFixed(1)} °C</strong></td>
        <td class="mono">${t.raw}</td>
      </tr>
    `).join('');

    // Tab 10: User Mgmt & Reboot
    const tmEn = tmr.enable === '1';
    const tmModeNames = { '0': 'Everyday', '1': 'Weekly', '2': 'Monthly' };
    $('tmRebootPill').className = 'pill ' + (tmEn ? 'blue' : '');
    $('tmRebootPill').textContent = tmEn ? `${tmModeNames[tmr.tm_mode] || 'Scheduled'} @ ${String(tmr.tm_hour || '0').padStart(2,'0')}:${String(tmr.tm_min || '0').padStart(2,'0')}` : 'Disabled (Never)';
    if (!$('tmRebootForm').dataset.edited && !['inTmMode','inTmWeekDay','inTmMonthDay','inTmHour','inTmMin'].includes(document.activeElement?.id)) {
      $('inTmMode').value = tmEn ? String(tmr.tm_mode || '0') : 'never';
      if (tmr.tm_mode === '1' && tmr.tm_mwdays !== undefined && tmr.tm_mwdays !== '') $('inTmWeekDay').value = String(tmr.tm_mwdays);
      if (tmr.tm_mode === '2' && tmr.tm_mwdays !== undefined && tmr.tm_mwdays !== '') $('inTmMonthDay').value = String(tmr.tm_mwdays);
      if (tmr.tm_hour !== undefined) $('inTmHour').value = String(tmr.tm_hour);
      if (tmr.tm_min !== undefined) $('inTmMin').value = String(tmr.tm_min);
      updateTmVisibility();
    }
    if (!$('sysSettingsForm').dataset.edited && !['inHealthMon','inRefreshTime'].includes(document.activeElement?.id)) {
      if (hmon.enable !== undefined) $('inHealthMon').value = String(hmon.enable);
      if (sref.time !== undefined) $('inRefreshTime').value = String(sref.time);
    }

    // Tab 11: Guard
    $('sysGuardPill').className = 'pill ' + (guarded ? 'ok' : 'warn');
    $('sysGuardPill').textContent = guarded ? 'All Guards Active' : 'Check Guard State';
    const guardRows = [
      ['CGI Process UID', `${g.cgi_uid ?? '—'} (system)`],
      ['TR-069 / ACS', acsOff ? 'Blocked (enable=0)' : 'ACTIVE!'],
      ['FOTA Client', fotaOff ? 'Blocked (enable=0)' : 'ACTIVE!'],
      ['tr69c Null Bind', g.tr69c_nullbound ? 'Mounted (/dev/null)' : 'Not mounted'],
      ['boot_guard.sh', g.boot_guard_alive ? 'Running' : 'Not running'],
      ['boot_restore_done', g.boot_restore_done ? 'Yes' : 'No'],
      ['Shadow Bind', g.shadow_mounted ? 'Mounted (/data_persist)' : 'Not mounted'],
      ['USB ADB Persist', `adbd=${g.adbd_flag || '—'}, comp=${g.usb_comp || '—'}`],
    ];
    if (g.jodu_ims_alive !== undefined) {
      guardRows.push(['VoWiFi Daemon (jodu-ims)', g.jodu_ims_alive ? 'Running' : 'Not running']);
    }
    $('sysGuardKv').innerHTML = kvHtml(guardRows);
    if (state.sipData) renderVoWifi();
    if (state.smsData) renderSms();
  }

  async function fetchData(mode = 'fast', fresh = false) {
    if (state.fetching) return;
    state.fetching = true;
    state.lastPollMode = mode;
    try {
      const f = fresh ? '&fresh=1' : '';
      const r = await fetch(`?json=${encodeURIComponent(mode)}${f}&_=${Date.now()}`, { cache: 'no-store' });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const j = await r.json();
      if (mode === 'all') {
        state.data = j;
        state.hasAll = true;
        state.lastMidTs = Date.now();
      } else {
        if (mode === 'mid') state.lastMidTs = Date.now();
        state.data = Object.assign({}, state.data || {}, j);
      }
      renderAll();
    } catch (e) {
      $('pillRadio').className = 'pill bad';
      $('pillRadioTxt').textContent = 'Offline / Error';
    } finally {
      state.fetching = false;
    }
  }
  window.fetchData = fetchData;

  const RF_POLL_TABS = new Set(['home', 'cellular', 'locks', 'scanner', 'network']);
  function pollModeForTab() {
    return RF_POLL_TABS.has(state.activeTab) ? 'fast' : 'temps';
  }
  function nextPollMode() {
    if (!state.hasAll) return 'all';
    if (Date.now() - state.lastMidTs > 30000) return 'mid';
    return pollModeForTab();
  }

  function resetPoll() {
    if (state.timer) { clearInterval(state.timer); state.timer = null; }
    if (state.pollMs > 0 && !document.hidden) {
      state.timer = setInterval(() => {
        if (state.stRunning || state.stAbort || document.hidden) return;
        fetchData(nextPollMode());
      }, state.pollMs);
    }
  }
  if (typeof document.addEventListener === 'function') {
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        if (state.timer) { clearInterval(state.timer); state.timer = null; }
      } else {
        resetPoll();
        if (state.pollMs > 0 && !state.stRunning && !state.stAbort) fetchData(nextPollMode());
      }
    });
  }

  async function postAction(action, payload) {
    const r = await fetch(`?action=${encodeURIComponent(action)}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload || {}),
    });
    return r.json();
  }

  window.prefillLock = (pci, arfcn) => {
    $('inPci').value = pci;
    $('inArfcn').value = arfcn;
    $('inPci').dataset.edited = '1';
    switchTab('locks');
    toast(`Prefilled PCI ${pci} / ARFCN ${arfcn} — click Lock to apply.`);
  };
  window.setArfcnPreset = (arf) => {
    $('inArfcn').value = arf;
    $('inBand').value = '78';
    $('inPci').dataset.edited = '1';
  };

  const TAB_META = {
    home:      ['Home', 'Dashboard', 'Real-time 5G NR SA telemetry, hardware thermals, and ODU management'],
    cellular:  ['Cellular Information', 'Cellular Information', '5G NR SA serving carrier, TX power, CA state & visible neighbors'],
    locks:     ['PCI Cell Locking', '5G NR PCI Cell Locking', 'Force specific NR5G tower PCI & ARFCN (band locking disabled for device safety)'],
    scanner:   ['Cell Scanner', 'Cell Scanner & Alignment', 'Live RSRP/SINR peak tracker, audio aim tones & cell scan'],
    network:   ['WAN & Clients', 'WAN, Data Usage & Clients', 'Carrier IPv4/IPv6 sessions, usage counters & connected LAN devices'],
    sms:       ['SMS & VoWiFi', 'SMS Inbox & VoWiFi Calling', 'Send/receive VoWiFi & SIM SMS and manage LAN SIP calling credentials'],
    lanset:    ['LAN Settings', 'LAN Settings & Operating Mode', 'Configure Router / Bridge / EoGRE mode, IPv4/DHCP pool, DNS & IPv6 status'],
    speedtest: ['Speedtest', '5G Speedtest (IPA Pass-Through)', 'Sustained Ookla & M-Lab browser speedtest via hardware offload'],
    thermals:  ['Thermals & HW', 'Thermals & Hardware Load', 'Real-time SoC thermal zones, CPU utilization, and memory usage'],
    diag:      ['Diagnostics', 'Network Diagnostics', 'Run ping, traceroute, DNS lookup, and view ODU routing tables'],
    sysmgmt:   ['User Mgmt & Reboot', 'User Management & Auto Reboot', 'Scheduled periodic reboot, network health monitor & safe power control'],
    guard:     ['ACS Guard & Shell', 'ACS Guard & Persistence', 'Verify TR-069 / FOTA block, ADB persistence & recovery tools'],
  };

  function switchTab(name) {
    state.activeTab = name;
    document.querySelectorAll('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
    document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.id === 'tab-' + name));
    const m = TAB_META[name] || [name, name, ''];
    $('crumbTitle').textContent = m[0];
    $('pageTitle').textContent = m[1];
    $('pageSub').textContent = m[2];
    $('sidebar').classList.remove('open');
    $('sideBackdrop').classList.remove('open');
    if (name === 'speedtest') {
      if (!state.stServersLoaded) loadStServers(false);
    } else if (name === 'sms') {
      if (!state.smsLoaded) loadSms();
    } else if (RF_POLL_TABS.has(name) && state.lastPollMode === 'temps' && state.hasAll) {
      fetchData('fast');
    }
  }
  window.switchTab = switchTab;

  // Bind navigation & global controls
  document.querySelectorAll('.nav-item').forEach(btn => btn.addEventListener('click', () => switchTab(btn.dataset.tab)));
  $('menuBtn').addEventListener('click', () => {
    const o = $('sidebar').classList.toggle('open');
    $('sideBackdrop').classList.toggle('open', o);
  });
  $('sideBackdrop').addEventListener('click', () => {
    $('sidebar').classList.remove('open');
    $('sideBackdrop').classList.remove('open');
  });
  $('pollSel').addEventListener('change', (e) => {
    state.pollMs = Number(e.target.value);
    localStorage.setItem('jm_poll_ms', String(state.pollMs));
    resetPoll();
  });
  $('btnRefresh').addEventListener('click', () => fetchData('all', true));
  $('btnTheme').addEventListener('click', () => {
    state.theme = state.theme === 'dark' ? 'light' : 'dark';
    localStorage.setItem('jm_theme', state.theme);
    applyTheme();
  });
  const toggleMask = () => {
    state.masked = !state.masked;
    localStorage.setItem('jm_mask', state.masked ? '1' : '0');
    applyTheme();
    renderAll();
  };
  $('btnMask').addEventListener('click', toggleMask);
  $('btnHomeMask').addEventListener('click', toggleMask);
  $('btnQuickSpeedtest').addEventListener('click', () => switchTab('speedtest'));
  $('btnQuickLan').addEventListener('click', () => switchTab('lanset'));
  $('btnQuickReboot').addEventListener('click', () => { $('rebootConfirmIn').value = ''; $('rebootModal').classList.add('open'); });
  $('btnGoSpeedtest').addEventListener('click', () => switchTab('speedtest'));

  $('chkAllZones').addEventListener('change', renderAll);
  $('btnResetPeak').addEventListener('click', () => { state.peakRsrp = null; state.peakSinr = null; renderAll(); });
  $('btnBeep').addEventListener('click', () => {
    state.beepOn = !state.beepOn;
    $('btnBeep').textContent = state.beepOn ? 'Beep: On' : 'Beep: Off';
  });

  // PCI & Band Lock handlers
  ['inPci','inArfcn','inBand'].forEach(id => $(id).addEventListener('input', () => { $('inPci').dataset.edited = '1'; }));
  $('btnLockPci').addEventListener('click', async () => {
    const pci = $('inPci').value.trim(), earfcn = $('inArfcn').value.trim(), band = $('inBand').value.trim() || '78';
    $('btnLockPci').disabled = true;
    try {
      const res = await postAction('pci_lock', { enable: '1', pci, earfcn, band });
      toast(res.ok ? `PCI ${pci} lock applied!` : (res.error || 'PCI lock failed'), !!res.ok);
      delete $('inPci').dataset.edited;
      await fetchData('all');
    } catch (e) { toast('Request failed: ' + e.message, false); }
    finally { $('btnLockPci').disabled = false; }
  });
  $('btnUnlockPci').addEventListener('click', async () => {
    $('btnUnlockPci').disabled = true;
    try {
      const res = await postAction('pci_lock', { enable: '0', pci: $('inPci').value.trim() || '0', earfcn: $('inArfcn').value.trim() || '0', band: $('inBand').value.trim() || '78' });
      toast(res.ok ? 'PCI unlocked (Automatic mode)' : (res.error || 'Unlock failed'), !!res.ok);
      delete $('inPci').dataset.edited;
      await fetchData('all');
    } catch (e) { toast('Request failed: ' + e.message, false); }
    finally { $('btnUnlockPci').disabled = false; }
  });
  $('btnApplyBands').addEventListener('click', async () => {
    const b5 = [...document.querySelectorAll('input[name="b5"]:checked')].map(c => c.value).join(',');
    const b4 = [...document.querySelectorAll('input[name="b4"]:checked')].map(c => c.value).join(',');
    $('btnApplyBands').disabled = true;
    try {
      const res = await postAction('band_lock', { enable_5g: b5 ? '1' : '0', band_5g: b5, enable_4g: b4 ? '1' : '0', band_4g: b4 });
      toast(res.ok ? 'Band preferences updated!' : (res.error || 'Band update failed'), !!res.ok);
      delete $('nrBandBoxes').dataset.init;
      await fetchData('all');
    } catch (e) { toast('Request failed: ' + e.message, false); }
    finally { $('btnApplyBands').disabled = false; }
  });
  $('btnUnlockBands').addEventListener('click', async () => {
    $('btnUnlockBands').disabled = true;
    try {
      const res = await postAction('band_lock', { enable_5g: '0', band_5g: 'n78', enable_4g: '0', band_4g: '' });
      toast(res.ok ? 'Bands reset to Auto!' : (res.error || 'Reset failed'), !!res.ok);
      delete $('nrBandBoxes').dataset.init;
      await fetchData('all');
    } catch (e) { toast('Request failed: ' + e.message, false); }
    finally { $('btnUnlockBands').disabled = false; }
  });

  // LAN Mode & LAN Settings handlers
  document.querySelectorAll('.mode-opt').forEach(btn => btn.addEventListener('click', () => {
    $('inOpMode').value = btn.dataset.opm;
    $('lanModeForm').dataset.edited = '1';
    $('chkModeConfirm').checked = false;
    updateLanModeVisibility();
  }));
  ['inOpMode','inBridgeType','inBridgeMac','inModeMtu'].forEach(id => $(id).addEventListener('change', () => {
    $('lanModeForm').dataset.edited = '1';
    updateLanModeVisibility();
  }));
  $('btnLanModeReset').addEventListener('click', () => { delete $('lanModeForm').dataset.edited; $('chkModeConfirm').checked = false; renderAll(); });
  $('btnSaveLanMode').addEventListener('click', async () => {
    const mode = $('inOpMode').value;
    if (mode !== '1' && !$('chkModeConfirm').checked) {
      toast('Please tick the confirmation checkbox before switching away from Router mode', false);
      return;
    }
    const bridge_type = mode === '0' ? $('inBridgeType').value : '1';
    const mac = (mode === '0' && bridge_type === '0') ? $('inBridgeMac').value.trim() : '';
    const mtu = $('inModeMtu').value.trim() || '1500';
    $('btnSaveLanMode').disabled = true;
    try {
      const res = await postAction('lan_mode', { mode, bridge_type, mac, mtu });
      toast(res.ok ? 'LAN operating mode applied!' : (res.error || 'Failed to update mode'), !!res.ok);
      if (res.ok) { delete $('lanModeForm').dataset.edited; $('chkModeConfirm').checked = false; await fetchData('all'); }
    } catch (e) { toast('Error: ' + e.message, false); }
    finally { $('btnSaveLanMode').disabled = false; }
  });

  ['inLanIp','inLanMask','inLanMtu','inDhcpEn','inDhcpStart','inDhcpEnd','inDhcpLease','inDhcpDom','inDns1','inDns2']
    .forEach(id => $(id).addEventListener('input', () => { $('lanSettingsForm').dataset.edited = '1'; }));
  $('btnLanCfgReset').addEventListener('click', () => { delete $('lanSettingsForm').dataset.edited; renderAll(); });
  $('btnSaveLanSettings').addEventListener('click', async () => {
    const payload = {
      ipaddr: $('inLanIp').value.trim(),
      netmask: $('inLanMask').value.trim(),
      mtu: $('inLanMtu').value.trim() || '1500',
      dhcp_enable: $('inDhcpEn').value,
      startip: $('inDhcpStart').value.trim(),
      endip: $('inDhcpEnd').value.trim(),
      lease: $('inDhcpLease').value.trim() || '86400',
      domain: $('inDhcpDom').value.trim(),
      primary_dns: $('inDns1').value.trim(),
      secondary_dns: $('inDns2').value.trim(),
    };
    $('btnSaveLanSettings').disabled = true;
    try {
      const res = await postAction('lan_settings', payload);
      toast(res.ok ? 'LAN IP, DHCP & DNS saved!' : (res.error || 'Failed saving LAN settings'), !!res.ok);
      if (res.ok) { delete $('lanSettingsForm').dataset.edited; await fetchData('all'); }
    } catch (e) { toast('Error: ' + e.message, false); }
    finally { $('btnSaveLanSettings').disabled = false; }
  });
  $('btnLanRestart').addEventListener('click', async () => {
    if (!window.confirm('Restart LAN interface? Connected clients will briefly renew DHCP leases.')) return;
    $('btnLanRestart').disabled = true;
    try {
      const res = await postAction('lan_restart', {});
      toast(res.ok ? 'LAN stack restart triggered!' : (res.error || 'LAN restart failed'), !!res.ok);
    } catch (e) { toast('Error: ' + e.message, false); }
    finally { $('btnLanRestart').disabled = false; }
  });

  // User Mgmt & Reboot handlers
  ['inTmMode','inTmWeekDay','inTmMonthDay','inTmHour','inTmMin'].forEach(id => $(id).addEventListener('change', () => {
    $('tmRebootForm').dataset.edited = '1';
    updateTmVisibility();
  }));
  $('btnTmReset').addEventListener('click', () => { delete $('tmRebootForm').dataset.edited; renderAll(); });
  $('btnSaveTmReboot').addEventListener('click', async () => {
    const m = $('inTmMode').value;
    const payload = {
      enable: m === 'never' ? '0' : '1',
      tm_mode: m === 'never' ? '0' : m,
      tm_mwdays: m === '1' ? $('inTmWeekDay').value : m === '2' ? ($('inTmMonthDay').value.trim() || '1') : '',
      tm_hour: $('inTmHour').value.trim() || '3',
      tm_min: $('inTmMin').value.trim() || '0',
    };
    $('btnSaveTmReboot').disabled = true;
    try {
      const res = await postAction('tm_reboot', payload);
      toast(res.ok ? 'Scheduled auto-reboot updated!' : (res.error || 'Failed saving schedule'), !!res.ok);
      if (res.ok) { delete $('tmRebootForm').dataset.edited; await fetchData('all'); }
    } catch (e) { toast('Error: ' + e.message, false); }
    finally { $('btnSaveTmReboot').disabled = false; }
  });

  ['inHealthMon','inRefreshTime'].forEach(id => $(id).addEventListener('change', () => { $('sysSettingsForm').dataset.edited = '1'; }));
  $('btnSaveSysSettings').addEventListener('click', async () => {
    $('btnSaveSysSettings').disabled = true;
    try {
      const res = await postAction('sys_settings', {
        health_monitor: $('inHealthMon').value,
        refresh_time: $('inRefreshTime').value.trim() || '0',
      });
      toast(res.ok ? 'System settings updated!' : (res.error || 'Failed saving system settings'), !!res.ok);
      if (res.ok) { delete $('sysSettingsForm').dataset.edited; await fetchData('all'); }
    } catch (e) { toast('Error: ' + e.message, false); }
    finally { $('btnSaveSysSettings').disabled = false; }
  });

  // Diagnostics & Guard & Reboot modal
  $('btnDiagRun').addEventListener('click', async () => {
    const tool = $('diagTool').value, host = $('diagHost').value.trim();
    const resMap = { ping: 'ping_result', ping6: 'ping6_result', nslookup: 'nslookup_result', traceroute: 'traceroute_result', traceroute6: 'traceroute6_result' };
    $('btnDiagRun').disabled = true;
    $('diagOut').textContent = `Running ${tool} ${host} ...`;
    try {
      const st = await postAction('diag_run', { tool, host });
      if (!st.ok) { $('diagOut').textContent = JSON.stringify(st, null, 2); return; }
      for (let i = 0; i < 15; i++) {
        await new Promise(ok => setTimeout(ok, 1200));
        const r = await fetch(`?json=diag&type=${resMap[tool]}&_=${Date.now()}`, { cache: 'no-store' });
        const j = await r.json();
        const dd = j.data;
        if (dd && dd.Status === 'ok') {
          $('diagOut').textContent = dd.Result?.result || JSON.stringify(dd, null, 2);
          break;
        }
        $('diagOut').textContent = `Waiting (${i+1})… ${dd?.Result || ''}`;
      }
    } catch (e) { $('diagOut').textContent = 'Error: ' + e.message; }
    finally { $('btnDiagRun').disabled = false; }
  });
  async function showRoute(type) {
    $('diagOut').textContent = 'Fetching routing table…';
    const r = await fetch(`?json=diag&type=${type}&_=${Date.now()}`, { cache: 'no-store' });
    const j = await r.json();
    $('diagOut').textContent = j.data?.Result?.route_table || JSON.stringify(j, null, 2);
  }
  $('btnRoute4').addEventListener('click', () => showRoute('router_v4'));
  $('btnRoute6').addEventListener('click', () => showRoute('router_v6'));

  $('btnBootRestore').addEventListener('click', async () => {
    $('btnBootRestore').disabled = true;
    try {
      const res = await postAction('boot_restore', {});
      $('restoreOut').style.display = 'block';
      $('restoreOut').textContent = `rc=${res.rc}\n${res.output || ''}`;
      toast(res.ok ? 'boot_restore.sh executed cleanly!' : 'boot_restore finished with warning', !!res.ok);
      await fetchData('all');
    } catch (e) { toast('Failed: ' + e.message, false); }
    finally { $('btnBootRestore').disabled = false; }
  });

  $('btnRebootOpen').addEventListener('click', () => { $('rebootConfirmIn').value = ''; $('rebootModal').classList.add('open'); });
  $('btnRebootCancel').addEventListener('click', () => $('rebootModal').classList.remove('open'));
  $('btnRebootGo').addEventListener('click', async () => {
    if ($('rebootConfirmIn').value.trim() !== 'REBOOT') { toast('Type REBOOT exactly to confirm', false); return; }
    const res = await postAction('reboot', { confirm: 'CONFIRM_REBOOT' });
    $('rebootModal').classList.remove('open');
    toast(res.ok ? 'ODU rebooting now… reconnect in ~90s' : (res.error || 'Reboot failed'), !!res.ok);
  });

  $('btnUninstallOpen').addEventListener('click', () => {
    $('uninstallConfirmIn').value = '';
    $('uninstallConfirmWrap').style.display = '';
    $('uninstallResultBox').style.display = 'none';
    $('btnUninstallGo').style.display = '';
    $('btnUninstallGo').disabled = false;
    $('btnOpenStockUi').style.display = 'none';
    $('btnUninstallCancel').textContent = 'Cancel';
    $('uninstallModal').classList.add('open');
  });
  $('btnUninstallCancel').addEventListener('click', () => $('uninstallModal').classList.remove('open'));
  $('btnUninstallGo').addEventListener('click', async () => {
    if ($('uninstallConfirmIn').value.trim() !== 'UNINSTALL') { toast('Type UNINSTALL exactly to confirm', false); return; }
    $('btnUninstallGo').disabled = true;
    try {
      const res = await postAction('uninstall', { confirm: 'CONFIRM_UNINSTALL' });
      const box = $('uninstallResultBox');
      box.style.display = '';
      if (res.ok) {
        if (state.timer) { clearInterval(state.timer); state.timer = null; }
        state.pollMs = 0;
        $('pollSel').value = '0';
        const stockUrl = res.stock_ui_url || '/';
        box.className = 'notice ok';
        box.textContent = `JManager uninstalled cleanly (${res.outcome}: ${res.target}). Stock OEM WebUI at ${stockUrl} is untouched.`;
        $('uninstallConfirmWrap').style.display = 'none';
        $('btnUninstallGo').style.display = 'none';
        $('btnOpenStockUi').href = stockUrl;
        $('btnOpenStockUi').style.display = '';
        $('btnUninstallCancel').textContent = 'Close';
        toast('JManager uninstalled cleanly');
      } else {
        box.className = 'notice bad';
        box.textContent = res.error || 'Uninstall failed';
        $('btnUninstallGo').disabled = false;
        toast(res.error || 'Uninstall failed', false);
      }
    } catch (e) {
      $('uninstallResultBox').style.display = '';
      $('uninstallResultBox').className = 'notice bad';
      $('uninstallResultBox').textContent = 'Uninstall error: ' + e.message;
      $('btnUninstallGo').disabled = false;
    }
  });

  // SMS Inbox & Compose Controller
  const GSM7_ALL = new Set('@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !"#¤%&\'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà');
  const GSM7_EXT = new Set('\f^{}\\[~]|€');
  function estimateSms(txt) {
    let septets = 0, isGsm = true;
    for (const ch of String(txt || '')) {
      if (GSM7_ALL.has(ch)) septets += 1;
      else if (GSM7_EXT.has(ch)) septets += 2;
      else { isGsm = false; break; }
    }
    if (isGsm) {
      const parts = septets <= 160 ? 1 : Math.ceil(septets / 153);
      const cap = parts === 1 ? 160 : parts * 153;
      return { enc: 'GSM-7', count: septets, cap, parts };
    }
    const uLen = String(txt || '').length;
    const parts = uLen <= 70 ? 1 : Math.ceil(uLen / 67);
    const cap = parts === 1 ? 70 : parts * 67;
    return { enc: 'UCS-2', count: uLen, cap, parts };
  }
  function updateSmsCounter() {
    const m = estimateSms($('inSmsText').value);
    const over = m.parts > 8;
    $('smsCounterPill').className = 'pill ' + (over ? 'bad' : (m.parts > 1 ? 'warn' : 'blue'));
    $('smsCounterPill').textContent = `${m.count} / ${m.cap} · ${m.parts} SMS (${m.enc})`;
  }
  function renderVoWifi() {
    const j = state.sipData;
    if (!j) return;
    if (!j.ok) {
      $('imsRegPill').className = 'pill bad';
      $('imsRegPill').textContent = 'IMS: Daemon Offline';
      $('sipClientPill').className = 'pill';
      $('sipClientPill').textContent = 'SIP: Offline';
      $('vowifiKvList').innerHTML = `<div class="notice bad">${esc(j.error || 'jodu-ims daemon not reachable')}</div>`;
      $('sipCredKvList').innerHTML = '';
      return;
    }
    const st = j.status || {}, sip = j.sip || {};
    const reg = !!st.registered;
    $('imsRegPill').className = 'pill ' + (reg ? 'ok' : 'warn');
    $('imsRegPill').textContent = reg ? 'IMS: Registered' : `IMS: ${st.ims_status || 'connecting'}`;
    const sreg = !!sip.registered;
    $('sipClientPill').className = 'pill ' + (sip.active_call ? 'blue' : (sreg ? 'ok' : ''));
    $('sipClientPill').textContent = sip.active_call ? `In Call (${sip.call_state || sip.call_dir})` : (sreg ? 'SIP: Client Connected' : 'SIP: Waiting for Client');

    $('vowifiKvList').innerHTML = kvHtml([
      ['VoWiFi State', st.ims_status || (reg ? 'registered' : 'offline')],
      ['SIM Number (MSISDN)', st.msisdn ? maskStr(st.msisdn) : '—'],
      ['Active Call', sip.active_call ? `${sip.call_dir || ''} ${maskStr(sip.call_peer || '')} (${sip.call_state || ''})` : 'Idle'],
      ['SMS Inbox / Unread', `${st.sms_count ?? 0} total (${st.sms_unread ?? 0} unread)`],
      ['Daemon Memory / Uptime', `${st.rss_kb ? (st.rss_kb / 1024).toFixed(1) + ' MB' : '—'} · ${fmtDur(st.uptime_s || 0)}`],
    ]);
    const pw = sip.password || '';
    const pwShow = state.sipShowPw ? (pw || '—') : (pw ? '••••••••••••••••' : '—');
    $('sipCredKvList').innerHTML = kvHtml([
      ['SIP Server / Proxy', sip.server || '192.168.225.1'],
      ['Port & Transport', `${sip.port || 5060} / ${sip.transport || 'UDP'}`],
      ['Username / Auth ID', sip.username || 'phone'],
      ['SIP Password', pwShow],
      ['Connected SIP UA', sreg ? `${sip.user_agent || 'Client'} (${sip.expires_in || 0}s)` : 'Not registered yet'],
    ]);
  }
  async function loadVoWifi() {
    if (state.data && state.data.features && !state.data.features.vowifi) return;
    $('btnSipRefresh').disabled = true;
    try {
      const r = await fetch(`?json=ims_sip&_=${Date.now()}`, { cache: 'no-store' });
      state.sipData = await r.json();
      renderVoWifi();
    } catch (_) {
    } finally {
      $('btnSipRefresh').disabled = false;
    }
  }
  $('btnSipRefresh').addEventListener('click', loadVoWifi);
  $('btnSipPwToggle').addEventListener('click', () => {
    state.sipShowPw = !state.sipShowPw;
    $('btnSipPwToggle').textContent = state.sipShowPw ? 'Hide SIP Password' : 'Show SIP Password';
    renderVoWifi();
  });
  $('btnSipPwCopy').addEventListener('click', async () => {
    const pw = state.sipData && state.sipData.sip && state.sipData.sip.password;
    if (!pw) { toast('SIP password not loaded yet', false); return; }
    try {
      if (typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(pw);
        toast('SIP password copied!');
      } else {
        toast('Click Show SIP Password to copy manually', true);
      }
    } catch (_) { toast('Copy blocked — click Show SIP Password', false); }
  });

  function renderSms() {
    const d = state.smsData;
    if (!d) return;
    if (!d.ok) {
      $('smsInboxList').innerHTML = `<div class="notice bad">${esc(d.error || 'Failed to read SMS')}</div>`;
      return;
    }
    const isIms = d.source === 'ims' && d.ims_sms;
    setShow('smsAtConfigRow', !isIms);
    setShow('smsDomainTip', !isIms);
    if (isIms) {
      const idata = d.ims_sms || {};
      const msgs = Array.isArray(idata.messages) ? idata.messages : [];
      const unread = Number(idata.unread || 0);
      $('smsInboxSub').textContent = 'Native on-device VoWiFi IMS storage (/data/data_persist/ims/sms.json)';
      $('smsComposeSub').textContent = 'Sent directly over native ODU VoWiFi IMS (no PC needed)';
      $('smsStorePill').textContent = `VoWiFi · ${msgs.length} msgs` + (unread ? ` · ${unread} unread` : '');
      $('smsSmscPill').textContent = `MSISDN: ${idata.msisdn ? maskStr(idata.msisdn) : '—'}`;
      setShow('btnSmsMarkRead', unread > 0);
      $('navSmsBadge').textContent = unread > 0 ? `${unread} new` : String(msgs.length);
      if (!msgs.length) {
        $('smsInboxList').innerHTML = '<div class="notice">VoWiFi inbox is empty (0 messages).</div>';
        return;
      }
      $('smsInboxList').innerHTML = msgs.map(m => {
        const shownAddr = /^\+?\d{7,}$/.test(m.addr || '') ? maskStr(m.addr) : (m.addr || 'Unknown');
        const dirBadge = m.dir === 'out' ? '<span class="pill blue">Sent</span>' : '<span class="pill">Received</span>';
        const stMap = { delivered: 'ok', accepted: 'blue', submitted: 'blue', retrying: 'warn', failed: 'bad', received: m.unread ? 'warn' : '' };
        const stLabel = m.status || (m.unread ? 'unread' : 'read');
        const stPill = `<span class="pill ${stMap[stLabel] || ''}">${esc(stLabel)}</span>`;
        const errHtml = m.error ? `<div class="notice bad" style="margin:4px 0;padding:4px 8px;font-size:11px">${esc(m.error)}</div>` : '';
        return `<div class="sms-item">
          <div class="sms-top">
            <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
              <strong>${esc(shownAddr)}</strong>${dirBadge}${stPill}
            </div>
            <span class="mono" style="font-size:11px;color:var(--muted)">${esc(m.ts || '—')}</span>
          </div>
          <div class="sms-body">${esc(m.text || '')}</div>
          ${errHtml}
          <div class="sms-foot">
            <span>${m.parts ? `${m.parts} part(s)` : 'VoWiFi IMS'}</span>
            <div style="display:flex;gap:6px">
              <button class="btn btn-sm" data-act="reply" data-addr="${esc(m.addr || '')}">Reply</button>
              <button class="btn btn-sm btn-danger" data-act="del" data-mem="IMS" data-id="${esc(m.id || '')}">Delete</button>
            </div>
          </div>
        </div>`;
      }).join('');
      return;
    }

    $('smsInboxSub').textContent = d.ims_down ? 'VoWiFi daemon offline — showing modem ME & SIM SM fallback' : 'Modem ME & SIM SM messages over 3GPP PDU AT channel';
    $('smsComposeSub').textContent = 'Auto-selects GSM-7 or UCS-2 (Unicode) with multipart concatenation';
    setShow('btnSmsMarkRead', false);
    const st = d.storage || {};
    $('smsStorePill').textContent = `ME ${st.me_used ?? 0}/${st.me_max ?? 23} · SM ${st.sm_used ?? 0}/${st.sm_max ?? 10}`;
    $('smsSmscPill').textContent = `SMSC: ${d.csca ? maskStr(d.csca) : '—'}`;
    if (d.cgsms !== null && d.cgsms !== undefined) $('smsCgsmsSel').value = String(d.cgsms);
    const msgs = Array.isArray(d.messages) ? d.messages : [];
    $('navSmsBadge').textContent = String(msgs.length);
    if (!msgs.length) {
      $('smsInboxList').innerHTML = (d.ims_down ? '<div class="notice warn" style="margin-bottom:8px">jodu-ims VoWiFi daemon is not running — showing modem AT fallback.</div>' : '') +
        '<div class="notice">Inbox is empty (0 messages in ME and SM storage).</div>';
      return;
    }
    $('smsInboxList').innerHTML = (d.ims_down ? '<div class="notice warn" style="margin-bottom:8px">jodu-ims VoWiFi daemon is not running — showing modem AT fallback.</div>' : '') + msgs.map(m => {
      const idxs = Array.isArray(m.idxs) ? m.idxs.join(',') : String(m.idx ?? '');
      const shownAddr = /^\+?\d{7,}$/.test(m.addr || '') ? maskStr(m.addr) : (m.addr || 'Unknown');
      const dirBadge = m.dir === 'out' ? '<span class="pill blue">Sent</span>' : '';
      return `<div class="sms-item">
        <div class="sms-top">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
            <strong>${esc(shownAddr)}</strong>${dirBadge}
            <span class="pill">${esc(m.mem)} #${esc(idxs)} · ${esc(m.enc || 'GSM-7')}</span>
          </div>
          <span class="mono" style="font-size:11px;color:var(--muted)">${esc(m.ts || '—')}</span>
        </div>
        <div class="sms-body">${esc(m.text || '')}</div>
        <div class="sms-foot">
          <span>${m.stat === 0 ? 'Unread' : (m.stat === 1 ? 'Read' : 'Stored')}</span>
          <div style="display:flex;gap:6px">
            <button class="btn btn-sm" data-act="reply" data-addr="${esc(m.addr || '')}">Reply</button>
            <button class="btn btn-sm btn-danger" data-act="del" data-mem="${esc(m.mem || 'ME')}" data-idxs="${esc(idxs)}">Delete</button>
          </div>
        </div>
      </div>`;
    }).join('');
  }
  async function loadSms() {
    $('btnSmsRefresh').disabled = true;
    loadVoWifi();
    try {
      const r = await fetch(`?json=sms&_=${Date.now()}`, { cache: 'no-store' });
      state.smsData = await r.json();
      state.smsLoaded = true;
      renderSms();
    } catch (e) {
      $('smsInboxList').innerHTML = `<div class="notice bad">SMS read error: ${esc(e.message)}</div>`;
    } finally {
      $('btnSmsRefresh').disabled = false;
    }
  }
  $('inSmsText').addEventListener('input', updateSmsCounter);
  $('btnSmsRefresh').addEventListener('click', loadSms);
  $('btnSmsMarkRead').addEventListener('click', async () => {
    $('btnSmsMarkRead').disabled = true;
    try {
      const res = await postAction('sms_read', {});
      if (res.ok) await loadSms();
    } catch (_) {}
    finally { $('btnSmsMarkRead').disabled = false; }
  });
  $('btnSmsClear').addEventListener('click', () => {
    $('inSmsTo').value = ''; $('inSmsText').value = '';
    $('smsSendStatus').style.display = 'none';
    updateSmsCounter();
  });
  $('btnSmsCfgSave').addEventListener('click', async () => {
    $('btnSmsCfgSave').disabled = true;
    try {
      const res = await postAction('sms_config', { cgsms: $('smsCgsmsSel').value });
      toast(res.ok ? `SMS Domain updated (AT+CGSMS=${res.cgsms})` : (res.error || 'Update failed'), !!res.ok);
    } catch (e) { toast('Failed: ' + e.message, false); }
    finally { $('btnSmsCfgSave').disabled = false; }
  });
  $('btnSmsSend').addEventListener('click', async () => {
    const to = $('inSmsTo').value.trim(), text = $('inSmsText').value;
    if (!to) { toast('Enter a recipient phone number', false); return; }
    if (!text) { toast('Enter message text', false); return; }
    $('btnSmsSend').disabled = true;
    $('smsSendStatus').style.display = '';
    $('smsSendStatus').className = 'notice blue';
    $('smsSendStatus').textContent = 'Sending SMS…';
    try {
      const res = await postAction('sms_send', { to, text });
      if (res.ok) {
        $('smsSendStatus').className = 'notice ok';
        $('smsSendStatus').textContent = res.source === 'ims'
          ? `Sent via VoWiFi IMS (${res.parts || 1} part, ${res.status || 'submitted'})`
          : `Sent (${res.parts} part ${res.encoding}, ${res.mr || 'OK'})`;
        $('inSmsText').value = '';
        updateSmsCounter();
        toast('SMS sent!');
        await loadSms();
      } else {
        $('smsSendStatus').className = 'notice bad';
        let tip = '';
        if (String(res.error || '').includes('500')) {
          tip = ' — Modem has no active SMS transport on this 5G SA / non-IMS firmware (QMI WMS: NETWORK_NOT_READY). Jio 5G SA SMS & Calling require VoWiFi/IMS (ims-go or jodu52140-calling).';
        } else if (res.cgsms === 1) {
          tip = ' — Try changing SMS Domain (AT+CGSMS) to 2 (PS Preferred) or 0 (PS / 5G NAS) and retry.';
        }
        $('smsSendStatus').textContent = (res.error || 'Send failed') + tip;
        toast(res.error || 'SMS send failed', false);
      }
    } catch (e) {
      $('smsSendStatus').className = 'notice bad';
      $('smsSendStatus').textContent = 'Send failed: ' + e.message;
      toast('Send failed: ' + e.message, false);
    } finally {
      $('btnSmsSend').disabled = false;
    }
  });
  $('smsInboxList').addEventListener('click', async (ev) => {
    const btn = ev.target && ev.target.closest ? ev.target.closest('button[data-act]') : null;
    if (!btn) return;
    if (btn.dataset.act === 'reply') {
      const a = btn.dataset.addr || '';
      if (/^\+?\d+$/.test(a)) { $('inSmsTo').value = a; $('inSmsText').focus(); }
      else toast('Alphanumeric sender IDs cannot receive SMS replies', false);
    } else if (btn.dataset.act === 'del') {
      btn.disabled = true;
      try {
        const res = await postAction('sms_delete', btn.dataset.mem === 'IMS'
          ? { mem: 'IMS', id: btn.dataset.id }
          : { mem: btn.dataset.mem, idxs: btn.dataset.idxs });
        toast(res.ok ? 'Message deleted' : (res.error || 'Delete failed'), !!res.ok);
        if (res.ok) await loadSms();
      } catch (e) { toast('Delete failed: ' + e.message, false); }
      finally { btn.disabled = false; }
    }
  });

  // Ookla & M-Lab Browser IPA Pass-Through Speedtest Controller
  function getStHist() { try { return JSON.parse(localStorage.getItem('jm_st_hist') || '[]'); } catch (_) { return []; } }
  function renderStHist() {
    const rows = getStHist();
    $('stHistBody').innerHTML = rows.length ? rows.map(r => `
      <tr>
        <td>${esc(r.time)}</td>
        <td>${esc(r.server)}</td>
        <td class="mono">${esc(r.rf)}</td>
        <td>${esc(r.ping)} ms</td>
        <td><strong style="color:var(--blue-hi)">${esc(r.dl)} Mbps</strong></td>
        <td><strong style="color:var(--green)">${esc(r.ul)} Mbps</strong></td>
        <td>${esc(r.loaded || '—')}</td>
      </tr>
    `).join('') : '<tr><td colspan="7" style="color:var(--muted)">No speedtests run yet in this browser.</td></tr>';
  }
  function renderStChart(dlMbpsPts, ulMbpsPts) {
    const box = $('stChartBox');
    const dlArr = dlMbpsPts || [];
    const ulArr = ulMbpsPts || [];
    if (!dlArr.length && !ulArr.length) {
      box.innerHTML = '<div style="height:100%;display:grid;place-items:center;color:var(--dim);font-size:12px">Click Start Speedtest to measure sustained 5G throughput via hardware offload</div>';
      return;
    }
    const w = 640, h = 112, pad = 10;
    const maxM = Math.max(25, ...dlArr, ...ulArr);
    const mk = (arr, x0, x1) => arr.map((v, i) => {
      const x = arr.length === 1 ? (x0 + x1) / 2 : x0 + (i / (arr.length - 1)) * (x1 - x0);
      const y = h - pad - (v / maxM) * (h - pad * 2);
      return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(' ');
    const midX = w * 0.52;
    box.innerHTML = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" style="width:100%;height:100%">
      <text x="8" y="14" fill="var(--dim)" font-size="11">${maxM.toFixed(0)} Mbps</text>
      ${dlArr.length > 1 ? `<path d="${mk(dlArr, pad, midX - 10)}" fill="none" stroke="var(--blue-hi)" stroke-width="2.6"/>` : ''}
      ${ulArr.length > 1 ? `<path d="${mk(ulArr, midX + 10, w - pad)}" fill="none" stroke="var(--green)" stroke-width="2.6"/>` : ''}
    </svg>`;
  }

  function syncSpeedtestServerDropdown() {
    const eng = $('stEngineSel').value;
    const sel = $('stServerSel');
    if (eng === 'mlab') {
      sel.innerHTML = '<option value="auto">Auto (Nearest M-Lab NDT7 Edge Server)</option>' +
        state.stMlabList.map((m, idx) => `<option value="m_${idx}">${esc(m.location?.city || m.machine)} (${esc(m.location?.country || 'IN')})</option>`).join('');
      $('stEngineNote').innerHTML = '<strong>M-Lab NDT7:</strong> official Measurement Lab <span class="mono">wss://</span> WebSocket test (10s Download + 10s Upload) with BBR TCP MinRTT metrics directly through ODU IPA.';
    } else {
      if (state.stOoklaList.length) {
        sel.innerHTML = '<option value="auto">Auto (Lowest-Ping CORS Ookla Server)</option>' +
          state.stOoklaList.map(s => `<option value="${esc(s.id)}">${esc(s.name)} — ${esc(s.location)} (${s.rttMs.toFixed(0)} ms · #${esc(s.id)})</option>`).join('');
      } else {
        sel.innerHTML = '<option value="auto">Scanning / Auto Fallback to M-Lab if none support CORS</option>';
      }
      $('stEngineNote').innerHTML = '<strong>Ookla Pass-Through:</strong> uses official local Ookla HTTPS/CORS servers (<span class="mono">*.prod.hosts.ooklaserver.net:8080</span>) with multi-stream HTTP/1.1 connections via ODU IPA offload (no 125 Mbps ODU CPU cap). Switch to <strong>M-Lab NDT7</strong> anytime as an independent backup.';
    }
  }

  async function probeCandidateBase(base) {
    const ac = new AbortController();
    const timer = setTimeout(() => ac.abort(), 2800);
    try {
      const t0 = performance.now();
      const r1 = await fetch(`${base}/hello?_=${Date.now()}`, { mode: 'cors', cache: 'no-store', signal: ac.signal });
      if (!r1.ok) return null;
      await r1.text();
      const rttMs = performance.now() - t0;
      const r2 = await fetch(`${base}/upload?_=${Date.now()}`, {
        method: 'POST', mode: 'cors', cache: 'no-store',
        headers: { 'Content-Type': 'text/plain' }, body: 'ping', signal: ac.signal
      });
      if (!r2.ok) return null;
      return { base, rttMs };
    } catch (_) {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  async function loadStServers(refresh = false) {
    $('btnStRefreshSrv').disabled = true;
    $('stServerSel').innerHTML = '<option value="auto">Probing local Ookla CORS + TLS servers…</option>';
    try {
      const r = await fetch(`?json=st_servers&refresh=${refresh ? '1' : '0'}&_=${Date.now()}`, { cache: 'no-store' });
      const j = await r.json();
      if (j.ok && j.data && Array.isArray(j.data.servers)) {
        const probes = await Promise.all(j.data.servers.map(async (s) => {
          const port = s.port || 8080;
          const host = String(s.host || '');
          const cands = host.endsWith('.ooklaserver.net')
            ? [`https://${host}:${port}`]
            : [`https://${host}.prod.hosts.ooklaserver.net:${port}`, `https://${host}:${port}`];
          for (const base of cands) {
            const ok = await probeCandidateBase(base);
            if (ok) return Object.assign({}, s, ok);
          }
          return null;
        }));
        state.stOoklaList = probes.filter(Boolean).sort((a, b) => a.rttMs - b.rttMs);
        state.stServersLoaded = true;
        if (!state.stOoklaList.length) {
          toast('No local Ookla server enabled browser CORS here — M-Lab NDT7 fallback ready', false);
        }
      } else {
        state.stOoklaList = [];
        state.stServersLoaded = true;
        if (j.installed === false) {
          $('stEngineSel').value = 'mlab';
          toast('Ookla server CLI absent — M-Lab NDT7 WebSocket test selected', true);
        } else {
          toast(j.error || 'Could not load Ookla server list from ODU', false);
        }
      }
      // Pre-fetch M-Lab list silently in background too
      fetch('https://locate.measurementlab.net/v2/nearest/ndt/ndt7', { cache: 'no-store' })
        .then(res => res.ok ? res.json() : null)
        .then(mj => { if (mj && Array.isArray(mj.results)) state.stMlabList = mj.results; })
        .catch(() => {});
    } catch (e) {
      toast('Server probe failed: ' + e.message, false);
    } finally {
      syncSpeedtestServerDropdown();
      $('btnStRefreshSrv').disabled = false;
    }
  }

  function resetStCards() {
    $('stShareWrap').innerHTML = '';
    $('stDlVal').innerHTML = '— <small style="font-size:13px">Mbps</small>';
    $('stDlSub').textContent = 'Loaded Ping: — · Data: —';
    $('stUlVal').innerHTML = '— <small style="font-size:13px">Mbps</small>';
    $('stUlSub').textContent = 'Loaded Ping: — · Data: —';
    $('stPingVal').innerHTML = '— <small style="font-size:13px">ms</small>';
    $('stPingSub').textContent = 'Jitter: — · Samples: —';
    $('stSrvVal').textContent = '—';
    $('stIpSub').textContent = 'Engine: —';
  }

  async function measureLatencyLoop(url, samples, signal) {
    const rtts = [];
    for (let i = 0; i < samples; i++) {
      if (signal.aborted) break;
      const t0 = performance.now();
      const r = await fetch(`${url}?_=${Date.now()}_${i}`, { mode: 'cors', cache: 'no-store', signal });
      await r.text();
      if (i > 0) rtts.push(performance.now() - t0); // skip cold TLS warmup #0
    }
    if (!rtts.length) return { min: 0, avg: 0, jitter: 0 };
    const min = Math.min(...rtts);
    const avg = rtts.reduce((a, b) => a + b, 0) / rtts.length;
    let jitSum = 0;
    for (let i = 1; i < rtts.length; i++) jitSum += Math.abs(rtts[i] - rtts[i - 1]);
    const jitter = rtts.length > 1 ? jitSum / (rtts.length - 1) : 0;
    return { min, avg, jitter, count: rtts.length };
  }

  async function runOoklaPassThrough(srv, ac, activeXhrs) {
    const DL_MS = 12000, UL_MS = 12000, RAMP_MS = 1500;
    const dlPts = [], ulPts = [];
    $('stSrvVal').textContent = `${srv.name} (${srv.location})`;
    $('stIpSub').textContent = `Ookla HTTP/1.1 CORS (#${srv.id})`;

    // 1. Idle Latency (12 pings)
    $('stPhasePill').className = 'pill blue'; $('stPhasePill').textContent = 'Ping Test…';
    $('stProgPct').textContent = '5%'; $('stProgBar').style.width = '5%';
    $('stProgTxt').textContent = `Measuring idle ping to ${srv.name}…`;
    const idle = await measureLatencyLoop(`${srv.base}/hello`, 12, ac.signal);
    if (ac.signal.aborted) throw new DOMException('Aborted', 'AbortError');
    $('stPingVal').innerHTML = `${idle.min.toFixed(1)} <small style="font-size:13px">ms</small>`;
    $('stPingSub').textContent = `Jitter: ${idle.jitter.toFixed(1)} ms · Avg: ${idle.avg.toFixed(1)} ms`;

    // 2. Sustained 12s Multi-Stream Download (6 parallel fetch streams) + Loaded Ping
    $('stPhasePill').textContent = 'Downloading (12s)…';
    $('stProgTxt').textContent = 'Running 6 parallel Ookla download streams via IPA offload…';
    let dlTotal = 0, dlStop = false, dlSteadyBase = null, dlSteadyT = 0;
    const dlLoadedRtts = [];
    const dlWin = [];
    const dlStart = performance.now();

    const dlTicker = setInterval(() => {
      const now = performance.now();
      const elap = now - dlStart;
      if (elap >= RAMP_MS && dlSteadyBase === null) { dlSteadyBase = dlTotal; dlSteadyT = now; }
      dlWin.push({ t: now, b: dlTotal });
      while (dlWin.length > 2 && now - dlWin[0].t > 1600) dlWin.shift();
      const dtW = Math.max(0.25, (now - dlWin[0].t) / 1000);
      const mbps = ((dlTotal - dlWin[0].b) * 8) / (dtW * 1e6);
      dlPts.push(mbps);
      $('stDlVal').innerHTML = `${mbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
      const lp = dlLoadedRtts.length ? `${(dlLoadedRtts.reduce((a,b)=>a+b,0)/dlLoadedRtts.length).toFixed(0)} ms` : '—';
      $('stDlSub').textContent = `Loaded: ${lp} · ${fmtBytes(dlTotal)}`;
      const p = Math.min(54, 10 + Math.round((elap / DL_MS) * 44));
      $('stProgPct').textContent = p + '%'; $('stProgBar').style.width = p + '%';
      renderStChart(dlPts, ulPts);
    }, 250);

    const dlPingLoop = (async () => {
      while (!dlStop && !ac.signal.aborted) {
        await new Promise(r => setTimeout(r, 600));
        if (dlStop || ac.signal.aborted) break;
        try {
          const pt0 = performance.now();
          const pr = await fetch(`${srv.base}/hello?_=${Date.now()}`, { mode: 'cors', cache: 'no-store', signal: ac.signal });
          await pr.text();
          dlLoadedRtts.push(performance.now() - pt0);
        } catch (_) {}
      }
    })();

    const dlTimeout = setTimeout(() => { dlStop = true; }, DL_MS);
    const dlWorker = async (idx) => {
      while (!dlStop && !ac.signal.aborted) {
        const r = await fetch(`${srv.base}/download?nocache=${Date.now()}_${idx}&size=50000000`, { mode: 'cors', cache: 'no-store', signal: ac.signal });
        const reader = r.body.getReader();
        while (!dlStop && !ac.signal.aborted) {
          const { done, value } = await reader.read();
          if (done) break;
          dlTotal += value.byteLength;
        }
        try { await reader.cancel(); } catch (_) {}
      }
    };
    await Promise.all([0,1,2,3,4,5].map(dlWorker)).catch(e => { if (e.name !== 'AbortError') throw e; });
    dlStop = true;
    clearInterval(dlTicker); clearTimeout(dlTimeout);
    await dlPingLoop.catch(() => {});
    if (ac.signal.aborted) throw new DOMException('Aborted', 'AbortError');

    const dlEnd = performance.now();
    const finalDlMbps = (dlSteadyBase !== null && dlEnd - dlSteadyT > 1000)
      ? ((dlTotal - dlSteadyBase) * 8) / (((dlEnd - dlSteadyT) / 1000) * 1e6)
      : (dlTotal * 8) / (Math.max(0.5, (dlEnd - dlStart) / 1000) * 1e6);
    const dlLoadedAvg = dlLoadedRtts.length ? (dlLoadedRtts.reduce((a,b)=>a+b,0) / dlLoadedRtts.length).toFixed(1) : '—';
    $('stDlVal').innerHTML = `${finalDlMbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
    $('stDlSub').textContent = `Loaded: ${dlLoadedAvg} ms · ${fmtBytes(dlTotal)}`;

    // 3. Sustained 12s Multi-Stream Upload (4 parallel XHR HTTP/1.1 streams with pre-allocated 8MB Blob)
    $('stPhasePill').textContent = 'Uploading (12s)…';
    $('stProgTxt').textContent = 'Running 4 parallel Ookla HTTP/1.1 upload streams via IPA offload…';
    const ulBuf = new Uint8Array(8 * 1024 * 1024);
    for (let i = 0; i < ulBuf.length; i += 257) ulBuf[i] = (i * 31) & 0xff;
    const ulBlob = new Blob([ulBuf], { type: 'text/plain' });

    let ulDoneBytes = 0, ulStop = false, ulSteadyBase = null, ulSteadyT = 0;
    const ulLoadedRtts = [];
    const ulInFlight = new Map();
    const curUlBytes = () => {
      let s = ulDoneBytes;
      ulInFlight.forEach(v => { s += v; });
      return s;
    };
    const ulWin = [];
    const ulStart = performance.now();

    const ulTicker = setInterval(() => {
      const now = performance.now();
      const elap = now - ulStart;
      const tot = curUlBytes();
      if (elap >= RAMP_MS && ulSteadyBase === null) { ulSteadyBase = tot; ulSteadyT = now; }
      ulWin.push({ t: now, b: tot });
      while (ulWin.length > 2 && now - ulWin[0].t > 1600) ulWin.shift();
      const dtW = Math.max(0.25, (now - ulWin[0].t) / 1000);
      const mbps = ((tot - ulWin[0].b) * 8) / (dtW * 1e6);
      ulPts.push(mbps);
      $('stUlVal').innerHTML = `${mbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
      const lp = ulLoadedRtts.length ? `${(ulLoadedRtts.reduce((a,b)=>a+b,0)/ulLoadedRtts.length).toFixed(0)} ms` : '—';
      $('stUlSub').textContent = `Loaded: ${lp} · ${fmtBytes(tot)}`;
      const p = Math.min(98, 55 + Math.round((elap / UL_MS) * 43));
      $('stProgPct').textContent = p + '%'; $('stProgBar').style.width = p + '%';
      renderStChart(dlPts, ulPts);
    }, 250);

    const ulPingLoop = (async () => {
      while (!ulStop && !ac.signal.aborted) {
        await new Promise(r => setTimeout(r, 600));
        if (ulStop || ac.signal.aborted) break;
        try {
          const pt0 = performance.now();
          const pr = await fetch(`${srv.base}/hello?_=${Date.now()}`, { mode: 'cors', cache: 'no-store', signal: ac.signal });
          await pr.text();
          ulLoadedRtts.push(performance.now() - pt0);
        } catch (_) {}
      }
    })();

    const ulTimeout = setTimeout(() => {
      ulStop = true;
      activeXhrs.forEach(x => { try { x.abort(); } catch (_) {} });
    }, UL_MS);

    const runOneUploadPost = () => new Promise((resolve) => {
      if (ulStop || ac.signal.aborted) { resolve(); return; }
      const xhr = new XMLHttpRequest();
      const key = {};
      ulInFlight.set(key, 0);
      activeXhrs.add(xhr);
      const finalize = () => {
        const last = ulInFlight.get(key) || 0;
        ulInFlight.delete(key);
        activeXhrs.delete(xhr);
        ulDoneBytes += last;
        resolve();
      };
      xhr.upload.onprogress = (ev) => { ulInFlight.set(key, ev.loaded || 0); };
      xhr.onload = () => { ulInFlight.set(key, ulBlob.size); finalize(); };
      xhr.onerror = finalize;
      xhr.onabort = finalize;
      xhr.open('POST', `${srv.base}/upload?_=${Date.now()}_${Math.random()}`, true);
      xhr.setRequestHeader('Content-Type', 'text/plain');
      xhr.send(ulBlob);
    });

    const ulWorker = async () => {
      while (!ulStop && !ac.signal.aborted) await runOneUploadPost();
    };
    await Promise.all([0,1,2,3].map(ulWorker));
    ulStop = true;
    clearInterval(ulTicker); clearTimeout(ulTimeout);
    await ulPingLoop.catch(() => {});
    if (ac.signal.aborted) throw new DOMException('Aborted', 'AbortError');

    const ulEnd = performance.now();
    const finalUlBytes = curUlBytes();
    const finalUlMbps = (ulSteadyBase !== null && ulEnd - ulSteadyT > 1000)
      ? ((finalUlBytes - ulSteadyBase) * 8) / (((ulEnd - ulSteadyT) / 1000) * 1e6)
      : (finalUlBytes * 8) / (Math.max(0.5, (ulEnd - ulStart) / 1000) * 1e6);
    const ulLoadedAvg = ulLoadedRtts.length ? (ulLoadedRtts.reduce((a,b)=>a+b,0) / ulLoadedRtts.length).toFixed(1) : '—';
    $('stUlVal').innerHTML = `${finalUlMbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
    $('stUlSub').textContent = `Loaded: ${ulLoadedAvg} ms · ${fmtBytes(finalUlBytes)}`;

    return {
      server: `${srv.name} (Ookla ${srv.location})`,
      ping: idle.min.toFixed(1),
      dl: finalDlMbps.toFixed(2),
      ul: finalUlMbps.toFixed(2),
      loaded: `↓${dlLoadedAvg}ms / ↑${ulLoadedAvg}ms`,
    };
  }

  async function runMLabPassThrough(node, ac, activeWss) {
    const dlPts = [], ulPts = [];
    const srvLabel = `${node.location?.city || node.machine} (M-Lab NDT7)`;
    $('stSrvVal').textContent = srvLabel;
    $('stIpSub').textContent = `WSS NDT7 · ${node.machine}`;
    $('stPhasePill').className = 'pill blue'; $('stPhasePill').textContent = 'Downloading (10s)…';
    $('stProgPct').textContent = '8%'; $('stProgBar').style.width = '8%';
    $('stProgTxt').textContent = `Running 10s M-Lab WebSocket download from ${node.location?.city || 'India'}…`;

    let minRttMs = 0, lastRttMs = 0;
    const dlUrl = node.urls['wss:///ndt/v7/download'];
    const dlRes = await new Promise((resolve, reject) => {
      const ws = new WebSocket(dlUrl, 'net.measurementlab.ndt.v7');
      activeWss.add(ws);
      ws.binaryType = 'arraybuffer';
      let bytes = 0, t0 = performance.now(), lastUi = t0;
      ws.onmessage = (ev) => {
        if (typeof ev.data === 'string') {
          try {
            const msg = JSON.parse(ev.data);
            if (msg.TCPInfo?.MinRTT) minRttMs = msg.TCPInfo.MinRTT / 1000;
            if (msg.TCPInfo?.RTT) lastRttMs = msg.TCPInfo.RTT / 1000;
          } catch (_) {}
        } else {
          bytes += ev.data.byteLength || 0;
          const now = performance.now();
          if (now - lastUi >= 250) {
            lastUi = now;
            const dt = Math.max(0.25, (now - t0) / 1000);
            const mbps = (bytes * 8) / (dt * 1e6);
            dlPts.push(mbps);
            $('stDlVal').innerHTML = `${mbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
            $('stDlSub').textContent = `RTT: ${lastRttMs ? lastRttMs.toFixed(0)+' ms' : '—'} · ${fmtBytes(bytes)}`;
            const p = Math.min(52, 8 + Math.round((dt / 10) * 44));
            $('stProgPct').textContent = p + '%'; $('stProgBar').style.width = p + '%';
            renderStChart(dlPts, ulPts);
          }
        }
      };
      ws.onerror = () => reject(new Error('M-Lab download WebSocket error'));
      ws.onclose = () => {
        activeWss.delete(ws);
        const dt = Math.max(0.5, (performance.now() - t0) / 1000);
        resolve({ bytes, mbps: (bytes * 8) / (dt * 1e6) });
      };
    });
    if (ac.signal.aborted) throw new DOMException('Aborted', 'AbortError');
    $('stDlVal').innerHTML = `${dlRes.mbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
    $('stDlSub').textContent = `TCP RTT: ${lastRttMs.toFixed(1)} ms · ${fmtBytes(dlRes.bytes)}`;
    $('stPingVal').innerHTML = `${(minRttMs || lastRttMs).toFixed(1)} <small style="font-size:13px">ms</small>`;
    $('stPingSub').textContent = `BBR MinRTT · Server-side TCPInfo`;

    // Upload 10s
    $('stPhasePill').textContent = 'Uploading (10s)…';
    $('stProgTxt').textContent = `Running 10s M-Lab WebSocket upload…`;
    const ulUrl = node.urls['wss:///ndt/v7/upload'];
    let ulSrvMbps = null, ulRttMs = 0;
    const ulRes = await new Promise((resolve, reject) => {
      const ws = new WebSocket(ulUrl, 'net.measurementlab.ndt.v7');
      activeWss.add(ws);
      const chunk = new Uint8Array(65536);
      let sent = 0, t0 = performance.now(), stop = false, lastUi = t0;
      ws.onopen = () => {
        t0 = performance.now();
        setTimeout(() => { stop = true; try { ws.close(); } catch (_) {} }, 10000);
        const pump = () => {
          if (stop || ac.signal.aborted || ws.readyState !== 1) return;
          while (ws.bufferedAmount < 4 * 1024 * 1024 && !stop) {
            ws.send(chunk);
            sent += chunk.byteLength;
          }
          const now = performance.now();
          if (now - lastUi >= 250) {
            lastUi = now;
            const dt = Math.max(0.25, (now - t0) / 1000);
            const mbps = ulSrvMbps || ((sent * 8) / (dt * 1e6));
            ulPts.push(mbps);
            $('stUlVal').innerHTML = `${mbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
            $('stUlSub').textContent = `TCP RTT: ${ulRttMs ? ulRttMs.toFixed(0)+' ms' : '—'} · ${fmtBytes(sent)}`;
            const p = Math.min(98, 54 + Math.round((dt / 10) * 44));
            $('stProgPct').textContent = p + '%'; $('stProgBar').style.width = p + '%';
            renderStChart(dlPts, ulPts);
          }
          setTimeout(pump, 10);
        };
        pump();
      };
      ws.onmessage = (ev) => {
        if (typeof ev.data === 'string') {
          try {
            const msg = JSON.parse(ev.data);
            if (msg.AppInfo?.NumBytes && msg.AppInfo?.ElapsedTime) {
              ulSrvMbps = (msg.AppInfo.NumBytes * 8) / msg.AppInfo.ElapsedTime;
            }
            if (msg.TCPInfo?.RTT) ulRttMs = msg.TCPInfo.RTT / 1000;
          } catch (_) {}
        }
      };
      ws.onerror = () => reject(new Error('M-Lab upload WebSocket error'));
      ws.onclose = () => {
        activeWss.delete(ws);
        const dt = Math.max(0.5, (performance.now() - t0) / 1000);
        const finalM = ulSrvMbps || ((sent * 8) / (dt * 1e6));
        resolve({ sent, mbps: finalM });
      };
    });
    if (ac.signal.aborted) throw new DOMException('Aborted', 'AbortError');
    $('stUlVal').innerHTML = `${ulRes.mbps.toFixed(2)} <small style="font-size:13px">Mbps</small>`;
    $('stUlSub').textContent = `TCP RTT: ${ulRttMs.toFixed(1)} ms · ${fmtBytes(ulRes.sent)}`;
    return {
      server: srvLabel,
      ping: (minRttMs || lastRttMs || 0).toFixed(1),
      dl: dlRes.mbps.toFixed(2),
      ul: ulRes.mbps.toFixed(2),
      loaded: `TCP RTT ${ulRttMs ? ulRttMs.toFixed(0)+'ms' : '—'}`,
    };
  }

  async function startSpeedtest() {
    if (state.stRunning || state.stAbort) return;
    const ac = new AbortController();
    const activeXhrs = new Set();
    const activeWss = new Set();
    state.stAbort = {
      abort() {
        ac.abort();
        activeXhrs.forEach(x => { try { x.abort(); } catch (_) {} });
        activeWss.forEach(w => { try { w.close(); } catch (_) {} });
      }
    };
    state.stRunning = true;
    $('btnStStart').disabled = true; $('btnStRefreshSrv').disabled = true; $('btnStStop').disabled = false;
    $('navStBadge').textContent = 'Running';
    resetStCards();

    try {
      let eng = $('stEngineSel').value;
      const selVal = $('stServerSel').value;
      let summary = null;

      if (eng === 'ookla') {
        if (!state.stServersLoaded) await loadStServers(false);
        const target = selVal === 'auto'
          ? state.stOoklaList[0]
          : state.stOoklaList.find(s => String(s.id) === String(selVal));
        if (target) {
          summary = await runOoklaPassThrough(target, ac, activeXhrs);
        } else {
          eng = 'mlab';
          toast('No CORS-capable Ookla server found; running M-Lab NDT7', false);
        }
      }
      if (eng === 'mlab') {
        if (!state.stMlabList.length) {
          const ml = await fetch('https://locate.measurementlab.net/v2/nearest/ndt/ndt7', { signal: ac.signal, cache: 'no-store' }).then(r => r.json());
          state.stMlabList = ml.results || [];
        }
        const mIdx = selVal.startsWith('m_') ? Number(selVal.slice(2)) : 0;
        const node = state.stMlabList[mIdx] || state.stMlabList[0];
        if (!node) throw new Error('No M-Lab NDT7 server reachable');
        summary = await runMLabPassThrough(node, ac, activeWss);
      }

      if (summary) {
        $('stPhasePill').className = 'pill ok'; $('stPhasePill').textContent = 'Complete';
        $('stProgPct').textContent = '100%'; $('stProgBar').style.width = '100%';
        $('stProgTxt').textContent = 'Sustained hardware pass-through speedtest complete';
        const sa = R(state.data?.sa);
        const hist = getStHist();
        hist.unshift(Object.assign({
          id: 'st_' + Date.now(),
          time: new Date().toLocaleTimeString(),
          rf: `${sa.band || 'n78'} · PCI ${sa.pci || '—'}`,
        }, summary));
        localStorage.setItem('jm_st_hist', JSON.stringify(hist.slice(0, 15)));
        renderStHist();
      }
    } catch (e) {
      if (e.name === 'AbortError') {
        $('stPhasePill').className = 'pill warn'; $('stPhasePill').textContent = 'Stopped';
        $('stProgTxt').textContent = 'Speedtest stopped by user';
      } else {
        $('stPhasePill').className = 'pill bad'; $('stPhasePill').textContent = 'Error';
        $('stProgTxt').textContent = 'Speedtest error: ' + e.message;
        toast('Speedtest error: ' + e.message, false);
      }
    } finally {
      state.stAbort = null;
      state.stRunning = false;
      $('btnStStart').disabled = false; $('btnStRefreshSrv').disabled = false; $('btnStStop').disabled = true;
      $('navStBadge').textContent = 'Done';
      fetchData('fast');
    }
  }

  $('stEngineSel').addEventListener('change', syncSpeedtestServerDropdown);
  $('btnStRefreshSrv').addEventListener('click', () => loadStServers(true));
  $('btnStClearHist').addEventListener('click', () => { localStorage.removeItem('jm_st_hist'); renderStHist(); });
  $('btnStStart').addEventListener('click', startSpeedtest);
  $('btnStStop').addEventListener('click', () => {
    if (state.stAbort) { state.stAbort.abort(); toast('Stopping speedtest…'); }
  });

  renderStHist();
  renderStChart([], []);
  updateLanModeVisibility();
  updateTmVisibility();
  if ([2000, 3000, 5000, 10000, 0].includes(state.pollMs)) $('pollSel').value = String(state.pollMs);
  else state.pollMs = 5000;
  applyTheme();
  fetchData('fast').then(() => fetchData('all')).then(resetPoll);
})();
</script>
</body>
</html>
