#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Offline verification suite for JManager repository:
  1. Builds both `jodu52040` and `template_custom` profiles via scripts/build.py
  2. Runs perl -c and node --check syntax checks on built artifacts
  3. Audits repository for unwanted strings, personal identifiers, or hardcoded passwords
  4. Runs a Node.js DOM smoke test validating both full (jodu52040) and stripped (template_custom) JSON renders
"""

import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build import build  # noqa: E402
from ims_helper import build_ims_setup_script, profile_needs_ims  # noqa: E402


FORBIDDEN_TERMS = [
    ("qmanager", "Old project name leftover"),
    ("qm_", "Old localStorage/JS prefix"),
    ("qm-", "Old CSS prefix"),
    ("cloudflare", "Removed Cloudflare reference"),
    ("Start On-ODU", "Removed on-ODU speedtest button"),
]

AUDIT_SALT = 'f281049a35b0518588089f424650bce7'
FORBIDDEN_HASH_LEN = [8, 9, 10]
FORBIDDEN_HASHES = {'aa6b95b202429cc9b40f4deabfff25d2a6559832f47d12d43f0196cfbdb36af3': 'Hardcoded default password string', '8eec1d949780bd0274bf826672a8cf20955f9e218cdccddce9801d1b42ea8680': 'Hardware MAC address', '80df81c583ab26dfe69b9fa4903e368a8a5995f715ee61b0f6ec8ab134b68e1e': 'Client MAC address', 'b524b6a458b81f36587b165878c7232c1e73cd9c280594cfa2721748e7848866': 'Phone MSISDN'}


def audit_tree() -> None:
    skip_dirs = {".git", "__pycache__", "dist"}
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in skip_dirs for part in p.parts):
            continue
        if p.name in {"LICENSE", "verify_repo.py"}:
            continue
        if p.suffix.lower() in {".mp4", ".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="replace").lower()
        for needle, reason in FORBIDDEN_TERMS:
            if needle.lower() in txt:
                raise AssertionError(f"Audit failed in {p.relative_to(ROOT)}: found '{needle}' ({reason})")
        for n in FORBIDDEN_HASH_LEN:
            if len(txt) < n:
                continue
            for i in range(len(txt) - n + 1):
                sub = txt[i:i + n]
                h = hashlib.sha256((AUDIT_SALT + sub).encode("utf-8")).hexdigest()
                if h in FORBIDDEN_HASHES:
                    raise AssertionError(f"Audit failed in {p.relative_to(ROOT)}: matched {FORBIDDEN_HASHES[h]}")
    print("[+] Clean-room & PII audit passed across repository.")


def dom_smoke(cgi_path: pathlib.Path) -> None:
    raw = cgi_path.read_text(encoding="utf-8")
    _, _, html = raw.partition("\n__DATA__\n")
    assert html, "Missing __DATA__ HTML payload"

    sample_full = {
        "mode": "all",
        "ts": 1700000000,
        "device": {
            "id": "jodu52040",
            "name": "JODU52040",
            "vendor": "Jio",
            "soc": "Qualcomm SDXPrairie",
            "title": "JManager — ODU Console",
            "stock_ui_url": "/",
            "boot_restore_path": "/data/data_persist/boot_restore.sh",
            "access_hint_ip": "192.168.225.1",
            "arfcn_presets": ["634080", "632064"],
            "lte_bands": ["3", "5", "40"],
        },
        "features": {
            "pci_lock": True, "band_lock": False, "cell_scanner": True, "sms": True, "vowifi": True,
            "lan_settings": True, "lan_restart": True, "scheduled_reboot": True,
            "reboot": True, "uninstall": True, "speedtest": True, "thermals": True,
            "diagnostics": True, "guard_status": True, "boot_restore": True,
        },
        "temps": [{"zone": 37, "type": "cpu0-0-usr", "label": "CPU", "group": "core", "desc": "CPU", "primary": True, "raw": 41200, "c": 41.2}],
        "sys": {"uptime": 3600, "load": [0.2, 0.3, 0.4], "mem": {"total_kb": 234300, "used_kb": 110000, "avail_kb": 124300, "free_kb": 40000, "buf_kb": 20000, "cached_kb": 50000}, "cpu": {"busy": 100, "total": 1000}, "net": {}, "arp": []},
        "guard": {"cgi_uid": 1000, "adbd_flag": "1", "usb_comp": "90DB", "boot_restore_done": True, "boot_guard_alive": True, "tr069": {"Status": "ok", "Result": {"enable": "0"}}, "fota": {"Status": "ok", "Result": {"enable": "0"}}},
        "sa": {"Status": "ok", "Result": {"type": "5G_SA", "pci": "381", "rsrp": "-91", "rsrq": "-13", "sinr": "5", "band": "n78", "bandwidth": "100", "dl_arfcn": "634080", "signal_strength": "3"}},
        "sa_ex": {"Status": "ok", "Result": {"mimo_dl": "MIMO_3X3", "modulation_dl": "256QAM", "mcs": "20", "cqi": "12", "bler_dl": "1"}},
        "rrc": {"Status": "ok", "Result": {"nr_rrc_state": "1"}},
        "status": {"Status": "ok", "Result": {"attach_status": "1", "sim_status": "1", "network_name": "Carrier5G"}},
        "throughput": {"Status": "ok", "Result": {"rx": "1000000", "tx": "500000"}},
        "cell_lock": {"Status": "ok", "Result": {"enable": "1", "pci": "381", "earfcn": "634080", "band": "78"}},
        "neighbors": {"Status": "ok", "Result": {"data": [{"serving_status": "1", "pci": "381", "arfcn": "634080", "rsrp": "-91", "rsrq": "-13", "signal_strength": "Good"}]}},
        "opmode": {"Status": "ok", "Result": {"mode": "1", "bridge_type": "1", "mac": ""}},
        "lan_cfg": {"Status": "ok", "Result": {"ipaddr": "192.168.225.1", "netmask": "255.255.255.0", "mtu": "1500"}},
        "lan_dhcp": {"Status": "ok", "Result": {"enable": "1", "startip": "192.168.225.20", "endip": "192.168.225.60", "lease": "86400", "domain": ""}},
        "lan_dns": {"Status": "ok", "Result": {"primary_dns": "", "secondary_dns": ""}},
        "tm_reboot": {"Status": "ok", "Result": {"enable": "0", "tm_mode": "0", "tm_mwdays": "", "tm_hour": "12", "tm_min": "12"}},
        "health_mon": {"Status": "ok", "Result": {"enable": "1"}},
        "refresh_time": {"Status": "ok", "Result": {"time": "0"}},
    }

    node_script = """
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const html = fs.readFileSync(process.argv[2], 'utf8');
const allJson = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const htmlBody = html.split('<script>')[0];
const jsCode = html.slice(html.indexOf('<script>') + 8, html.lastIndexOf('</script>'));
function makeCL(i=''){const s=new Set(String(i).split(/\\s+/).filter(Boolean));return{add:(...c)=>c.forEach(x=>s.add(x)),remove:(...c)=>c.forEach(x=>s.delete(x)),contains:c=>s.has(c),toggle:(c,f)=>{if(f===undefined){if(s.has(c)){s.delete(c);return false;}s.add(c);return true;}if(f)s.add(c);else s.delete(c);return !!f;},toString:()=>[...s].join(' ')};}
function makeEl(tag='div',attrs={}){const ls={},cl=makeCL(attrs.class||''),ds={};for(const[k,v]of Object.entries(attrs))if(k.startsWith('data-'))ds[k.slice(5)]=v;return{tagName:tag.toUpperCase(),id:attrs.id||'',value:attrs.value??'',checked:!!attrs.checked,disabled:false,_html:'',textContent:'',style:{},dataset:ds,classList:cl,get className(){return cl.toString();},set className(s){const nx=new Set(String(s).split(/\\s+/).filter(Boolean));for(const o of[...cl.toString().split(/\\s+/).filter(Boolean)])cl.remove(o);for(const n of nx)cl.add(n);},get innerHTML(){return this._html;},set innerHTML(s){this._html=String(s);},children:[],appendChild(c){this.children.push(c);return c;},remove(){},setAttribute(k,v){attrs[k]=String(v);},getAttribute(k){return attrs[k]??null;},addEventListener(e,fn){(ls[e]=ls[e]||[]).push(fn);},dispatchEvent(eo){const t=typeof eo==='string'?eo:eo.type,e=typeof eo==='string'?{type:t,target:this,preventDefault(){}}:eo;if(!e.target)e.target=this;for(const fn of ls[t]||[])fn(e);},click(){this.dispatchEvent('click');}};}
const byId=new Map(),nav=[],tabs=[],mopts=[];const tr=/<([a-zA-Z0-9]+)([^>]*)>/g;let m;
while((m=tr.exec(htmlBody))!==null){const tag=m[1],attrs={};const ar=/([a-zA-Z0-9_-]+)(?:="([^"]*)")?/g;let am;while((am=ar.exec(m[2]))!==null)attrs[am[1]]=am[2]!==undefined?am[2]:true;const el=makeEl(tag,attrs);if(attrs.id)byId.set(attrs.id,el);const c=String(attrs.class||'').split(/\\s+/);if(c.includes('nav-item'))nav.push(el);if(c.includes('tab'))tabs.push(el);if(c.includes('mode-opt'))mopts.push(el);}
byId.get('pollSel').value='0';
const doc={documentElement:makeEl('html',{'data-theme':'light'}),activeElement:null,getElementById:id=>byId.get(id)||null,createElement:t=>makeEl(t),querySelectorAll:s=>s==='.nav-item'?nav:s==='.tab'?tabs:s==='.mode-opt'?mopts:[]};
let mode='full';
const sb={window:null,document:doc,XMLHttpRequest:class{constructor(){this.upload={};}},Blob,Uint8Array,WebSocket:class{},localStorage:{getItem:()=>null,setItem:()=>{},removeItem:()=>{}},confirm:()=>true,setInterval:()=>1,clearInterval:()=>{},setTimeout,clearTimeout,performance:{now:()=>Date.now()},AbortController,DOMException,Number,String,Object,Array,Set,Map,JSON,Math,Date,Promise,Error,encodeURIComponent,fetch:async(u)=>{
  if(u.includes('json=st_servers')) return {ok:true,status:200,json:async()=>({ok:false,installed:false})};
  if(u.includes('json=ims_sip')) return {ok:true,status:200,json:async()=>({ok:true,status:{ims_status:'registered',registered:true,msisdn:'+910000000000',sms_count:1,sms_unread:0,rss_kb:9600,uptime_s:42},sip:{server:'192.168.225.1',port:5060,transport:'UDP',username:'phone',password:'testpass123',registered:false,active_call:false}})};
  if(u.includes('json=sms')) return {ok:true,status:200,json:async()=>({ok:true,csca:'+910000000000',cgsms:2,storage:{me_used:1,me_max:23,sm_used:0,sm_max:10},messages:[{mem:'ME',idxs:[1],stat:0,dir:'in',addr:'CA-TEST5G',ts:'2026-12-31 17:55:00 +05:30',text:'Hello 5G',enc:'GSM-7'}]})};
  const payload = JSON.parse(JSON.stringify(allJson));
  if(mode==='minimal'){ payload.features.pci_lock=false; payload.features.guard_status=false; payload.features.lan_settings=false; payload.features.sms=false; payload.features.vowifi=false; }
  return {ok:true,status:200,json:async()=>payload};
},console};
sb.window=sb;
(async()=>{
  vm.runInNewContext(jsCode, sb);
  for(let i=0;i<8;i++) await new Promise(r=>setImmediate(r));
  assert.strictEqual(doc.documentElement.getAttribute('data-theme'), 'light');
  byId.get('btnTheme').click();
  assert.strictEqual(doc.documentElement.getAttribute('data-theme'), 'dark');
  byId.get('btnTheme').click();
  assert.strictEqual(doc.documentElement.getAttribute('data-theme'), 'light');
  assert(byId.get('homePrimaryRows').innerHTML.includes('PCI 381'));
  assert(byId.get('pciPresetsRow').innerHTML.includes('634080'));
  for(const b of nav){ b.click(); assert(byId.get('tab-'+b.dataset.tab).classList.contains('active')); }
  for(let i=0;i<4;i++) await new Promise(r=>setImmediate(r));
  assert(byId.get('smsInboxList').innerHTML.includes('CA-TEST5G'));
  assert(byId.get('imsRegPill').textContent.includes('Registered'));
  byId.get('btnSmsRefresh').disabled = false;
  // Also verify VoWiFi native IMS SMS render path
  const origFetch = sb.fetch;
  sb.fetch = async(u) => u.includes('json=sms')
    ? {ok:true,status:200,json:async()=>({ok:true,source:'ims',ims_sms:{ok:true,registered:true,msisdn:'+910000000000',count:1,unread:1,messages:[{id:'sms-1',dir:'in',addr:'+910000000002',text:'IMS Hi',ts:'2026-12-31 19:00:00 +0530',unread:true,status:'received'}]}})}
    : origFetch(u);
  byId.get('btnSmsRefresh').click();
  for(let i=0;i<6;i++) await new Promise(r=>setImmediate(r));
  assert(byId.get('smsInboxList').innerHTML.includes('IMS Hi'));
  sb.fetch = origFetch;
  assert.strictEqual(byId.get('cardBandLock').style.display, 'none');
  assert(byId.get('cardPciLock').classList.contains('span2'));
  assert.strictEqual(byId.get('navLockLabel').textContent, 'PCI Cell Locking');
  mode='minimal';
  await sb.fetchData('all');
  assert.strictEqual(nav.find(b=>b.dataset.tab==='locks').style.display, 'none');
  assert.strictEqual(nav.find(b=>b.dataset.tab==='guard').style.display, 'none');
  assert.strictEqual(nav.find(b=>b.dataset.tab==='lanset').style.display, 'none');
  assert.strictEqual(nav.find(b=>b.dataset.tab==='sms').style.display, 'none');
  assert.strictEqual(byId.get('cardPciLock').style.display, 'none');
  assert.strictEqual(byId.get('cardVoWifiStatus').style.display, 'none');
  console.log('[+] Dual-profile DOM smoke test passed (full + minimal capabilities)');
  process.exit(0);
})();
"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as hf, \
         tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as jf, \
         tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as jsf:
        hf.write(html)
        jf.write(json.dumps(sample_full))
        jsf.write(node_script)
        hp, jp, jsp = hf.name, jf.name, jsf.name
    try:
        r = subprocess.run(["node", jsp, hp, jp], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0:
            raise RuntimeError(f"DOM smoke test failed:\n{r.stderr}")
    finally:
        for f in (hp, jp, jsp):
            pathlib.Path(f).unlink(missing_ok=True)


def pdu_smoke(cgi_path: pathlib.Path) -> None:
    raw = cgi_path.read_text(encoding="utf-8")
    head, _, _ = raw.partition("# ---------------------------------------------------------------------- dispatch")
    test_pl = head + r'''
my @cases = (
    ['+919999900000', "Hello €{[]}~\\^| GSM7!"],
    ['+919999900000', ("A" x 155) . "€" . ("B" x 25)],
    ['+919999900000', "नमस्ते \xF0\x9F\x9A\x80 5G UCS2!"],
    ['+919999900000', ("स" x 75) . " \xF0\x9F\x9A\x80"],
);
for my $c (@cases) {
    my ($to, $txt) = @$c;
    my ($enc, $frames) = encode_submit_pdus($to, $txt);
    my $joined = '';
    for my $i (0 .. $#$frames) {
        my $d = decode_pdu($frames->[$i][1], 1, 'ME', $i + 1) or die "decode failed";
        die "addr mismatch: $d->{addr} vs $to" unless $d->{addr} eq $to;
        $joined .= $d->{text};
    }
    die "roundtrip mismatch ($enc): '$joined' vs '$txt'" unless $joined eq $txt;
}
# Test 3GPP SMS-DELIVER with alphanumeric sender "JM-TEST" (13 semi-octets, TOA D0)
my $deliver_alpha = "07911999999999F9040DD0CA668B5A9C520100006221137155002205C8329BFD06";
my $dm = decode_pdu($deliver_alpha, 0, 'SM', 2) or die "deliver decode failed";
die "alpha addr mismatch: $dm->{addr}" unless $dm->{addr} eq 'JM-TEST';
die "deliver text mismatch: $dm->{text}" unless $dm->{text} eq 'Hello';
print "[+] 3GPP SMS PDU codec smoke test passed (GSM-7, ext, multipart, UCS-2/surrogate, alpha sender)\n";
'''
    with tempfile.NamedTemporaryFile("w", suffix=".pl", encoding="utf-8", delete=False) as tf:
        tf.write(test_pl)
        tp = tf.name
    try:
        r = subprocess.run(["perl", "-Mstrict", "-Mwarnings", tp], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0 or r.stderr.strip():
            raise RuntimeError(f"PDU smoke test failed:\n{r.stderr}")
    finally:
        pathlib.Path(tp).unlink(missing_ok=True)


def uninstall_smoke(cgi_path: pathlib.Path) -> None:
    import os
    raw = cgi_path.read_text(encoding="utf-8")
    body = b'{"confirm":"CONFIRM_UNINSTALL"}'
    with tempfile.TemporaryDirectory() as td:
        td_p = pathlib.Path(td)
        # Case 1: without .bak -> cleanly removes CGI file
        t1 = td_p / "status1.sh"
        t1.write_text(raw, encoding="utf-8")
        t1.chmod(0o755)
        env = os.environ.copy()
        env.update({
            "REQUEST_METHOD": "POST",
            "QUERY_STRING": "action=uninstall",
            "CONTENT_LENGTH": str(len(body)),
            "SCRIPT_FILENAME": str(t1),
        })
        r1 = subprocess.run(["perl", str(t1)], input=body, env=env, capture_output=True)
        if r1.returncode != 0:
            raise RuntimeError(f"Uninstall smoke test 1 failed:\n{r1.stderr.decode()}")
        j1 = json.loads(r1.stdout.decode().split("\r\n\r\n", 1)[1])
        assert j1["ok"] and j1["outcome"] == "removed" and not t1.exists()

        # Case 2: with .bak -> restores backup cleanly
        t2 = td_p / "status2.sh"
        bak2 = td_p / "status2.sh.bak"
        t2.write_text(raw, encoding="utf-8")
        t2.chmod(0o755)
        bak2.write_text("#!/bin/sh\necho ORIGINAL\n", encoding="utf-8")
        bak2.chmod(0o755)
        env["SCRIPT_FILENAME"] = str(t2)
        r2 = subprocess.run(["perl", str(t2)], input=body, env=env, capture_output=True)
        if r2.returncode != 0:
            raise RuntimeError(f"Uninstall smoke test 2 failed:\n{r2.stderr.decode()}")
        j2 = json.loads(r2.stdout.decode().split("\r\n\r\n", 1)[1])
        assert j2["ok"] and j2["outcome"] == "restored" and t2.exists() and not bak2.exists()
    print("[+] Uninstall action smoke test passed (clean removal + .bak restore)")


def ims_helper_smoke() -> None:
    import re

    assert profile_needs_ims(ROOT, "jodu52040") is True
    assert profile_needs_ims(ROOT, "template_custom") is False

    hook_sh = build_ims_setup_script(force_restart=True)
    with tempfile.TemporaryDirectory() as td:
        td_p = pathlib.Path(td)
        hp = td_p / "jm_ims_hook.sh"
        hp.write_text(hook_sh, encoding="utf-8")
        r = subprocess.run(["sh", "-n", str(hp)], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"ims_helper shell syntax check failed:\n{r.stderr}")

        # Exercise the exact embedded Perl boot_restore & boot_guard patchers against toolkit sample files
        br = td_p / "boot_restore.sh"
        br.write_text(
            "#!/bin/sh\n# toolkit recovery\necho hi\n"
            "# 7. Root Telnet on port 23 (via busybox telnetd + tel_auth.pl) & backup :8023\n"
            "if ! netstat -tlnp 2>/dev/null | grep ':23 ' | grep -q 'busybox'; then\n"
            "  busybox telnetd -l /data/data_persist/tel_auth.pl -p 23 2>/dev/null\nfi\n"
            "if ! netstat -tlnp 2>/dev/null | grep ':8023 ' | grep -q 'busybox'; then\n"
            "  busybox telnetd -l /bin/sh -p 8023 2>/dev/null\nfi\n"
            "# 8. Custom root SSH server on port 22\n"
            "    /usr/sbin/sshd -f /data/data_persist/sshd/sshd_config\n"
            "# 9. Ensure lighttpd CGI\ntouch /tmp/boot_restore_done\n",
            encoding="utf-8",
        )
        bg = td_p / "boot_guard.sh"
        bg.write_text(
            '#!/bin/sh\nPIDF=/tmp/boot_guard.pid\necho $$ > "$PIDF"\nTICK=0\nwhile true; do\n  NEED_RESTORE=0\n'
            "  if ! netstat -tlnp 2>/dev/null | grep ':23 ' | grep -q 'busybox'; then\n    NEED_RESTORE=1\n"
            "  elif ! netstat -tln 2>/dev/null | grep -q ':8023 '; then\n    NEED_RESTORE=1\n  fi\n\n"
            '  if [ "$NEED_RESTORE" -eq 1 ]; then\n    sh /data/data_persist/boot_restore.sh\n  fi\n'
            '  if [ $((TICK % 2)) -eq 0 ]; then\n'
            '    if echo "$T_STAT" | grep -q \'"Status":"ok"\'; then\n'
            '      if false; then :; elif uci_restful -r /restful/engtool/ssh_enb GET 2>/dev/null | grep -q \'"enable":"0"\'; then\n'
            '        uci_restful -r /restful/engtool/ssh_enb PUT \'{"enable":"1"}\' >/dev/null 2>&1\n'
            "      fi\n    fi\n  fi\n  sleep 15\ndone\n",
            encoding="utf-8",
        )

        # Extract the two `/usr/bin/perl - "$B[RG]" <<'EOF...'` heredocs and run twice (idempotency!)
        m_br = re.search(r"/usr/bin/perl - \"\$BR\" <<'EOFPERL'\n(.*?)\nEOFPERL\n", hook_sh, flags=re.S)
        m_bg = re.search(r"/usr/bin/perl - \"\$BG\" <<'EOFBG'\n(.*?)\nEOFBG\n", hook_sh, flags=re.S)
        assert m_br and m_bg, "Expected EOFPERL and EOFBG heredocs in ims helper script"
        br_pl, bg_pl = m_br.group(1), m_bg.group(1)
        for _ in range(2):
            p1 = subprocess.run(["perl", "-", str(br)], input=br_pl, capture_output=True, text=True)
            assert p1.returncode == 0, p1.stderr
            p2 = subprocess.run(["perl", "-", str(bg)], input=bg_pl, capture_output=True, text=True)
            assert p2.returncode == 0, p2.stderr

        br_txt = br.read_text(encoding="utf-8")
        bg_txt = bg.read_text(encoding="utf-8")
        assert br_txt.count("JM_BOOT_ELEVATED") == 2 and br_txt.count("/data/data_persist/ims/jodu-ims") == 4
        assert "custom-telnetd23" in br_txt and "custom-telnetd8023" in br_txt and "custom-sshd" in br_txt
        assert "JM_GUARD_ELEVATED" in bg_txt and "jodu-boot-guard" in bg_txt and "netstat -tlnp" not in bg_txt
        assert bg_txt.count(":8781 ") == 1 and bg_txt.count("sshd_config") == 1 and bg_txt.count("# CLAT_HEAL:") == 1
        assert subprocess.run(["sh", "-n", str(br)], capture_output=True).returncode == 0
        assert subprocess.run(["sh", "-n", str(bg)], capture_output=True).returncode == 0
    print("[+] IMS helper & boot-hook idempotency smoke test passed")


def main() -> int:
    audit_tree()
    out_jodu = ROOT / "dist" / "jmanager.cgi"
    build("jodu52040", out_jodu, check_syntax=True)
    print(f"[+] Profile 'jodu52040' build & syntax OK ({out_jodu.stat().st_size} bytes)")
    with tempfile.TemporaryDirectory() as td:
        out_tpl = pathlib.Path(td) / "custom.cgi"
        build("template_custom", out_tpl, check_syntax=True)
        print(f"[+] Profile 'template_custom' build & syntax OK ({out_tpl.stat().st_size} bytes)")
    dom_smoke(out_jodu)
    pdu_smoke(out_jodu)
    uninstall_smoke(out_jodu)
    ims_helper_smoke()
    return 0


if __name__ == "__main__":
    sys.exit(main())
