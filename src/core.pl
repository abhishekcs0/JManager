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
