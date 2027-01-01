#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build a self-contained single-file JManager CGI executable from:
  profiles/<profile>.pl + src/core.pl + src/frontend.html -> dist/jmanager.cgi
"""

import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build(profile_name: str, out_path: pathlib.Path, check_syntax: bool = True) -> pathlib.Path:
    prof_file = ROOT / "profiles" / f"{profile_name}.pl"
    core_file = ROOT / "src" / "core.pl"
    html_file = ROOT / "src" / "frontend.html"

    for p in (prof_file, core_file, html_file):
        if not p.is_file():
            raise FileNotFoundError(f"Required source file missing: {p}")

    prof_src = prof_file.read_text(encoding="utf-8")
    core_src = core_file.read_text(encoding="utf-8")
    html_src = html_file.read_text(encoding="utf-8")

    # Verify all $('id') in JS match id="..." in HTML
    html_only = html_src.split("<script>", 1)[0]
    js_only = html_src.split("<script>", 1)[1].rsplit("</script>", 1)[0]
    ids_html = set(re.findall(r'id="([^"]+)"', html_only))
    ids_js = set(re.findall(r"\$\('([^']+)'\)", js_only))
    missing = sorted(ids_js - ids_html)
    if missing:
        raise ValueError(f"HTML missing DOM IDs referenced by JS: {missing}")

    bundle = (
        "#!/usr/bin/perl\n"
        "use strict;\n"
        "use warnings;\n"
        "$| = 1;\n\n"
        f"# Built by scripts/build.py --profile {profile_name}\n\n"
        + prof_src.rstrip()
        + "\n\n"
        + core_src.rstrip()
        + "\n\n__DATA__\n"
        + html_src.lstrip()
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(bundle, encoding="utf-8", newline="\n")
    os.chmod(out_path, 0o755)

    if check_syntax:
        if shutil.which("perl"):
            r = subprocess.run(["perl", "-c", str(out_path)], capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"perl -c failed:\n{r.stdout}\n{r.stderr}")
        if shutil.which("node"):
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
                tf.write(js_only)
                js_tmp = tf.name
            try:
                r = subprocess.run(["node", "--check", js_tmp], capture_output=True, text=True)
                if r.returncode != 0:
                    raise RuntimeError(f"node --check failed:\n{r.stdout}\n{r.stderr}")
            finally:
                if os.path.exists(js_tmp):
                    os.unlink(js_tmp)

    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Build standalone JManager CGI executable")
    ap.add_argument("--profile", default="jodu52040", help="Profile name under profiles/ (default: jodu52040)")
    ap.add_argument("--out", default=str(ROOT / "dist" / "jmanager.cgi"), help="Output path (default: dist/jmanager.cgi)")
    ap.add_argument("--no-check", action="store_true", help="Skip local perl/node syntax checks")
    args = ap.parse_args()

    out = build(args.profile, pathlib.Path(args.out), check_syntax=not args.no_check)
    print(f"[+] Built {out} ({out.stat().st_size} bytes) using profile '{args.profile}'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
