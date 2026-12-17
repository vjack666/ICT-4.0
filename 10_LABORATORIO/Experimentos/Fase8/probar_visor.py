"""Run the offline viewer controls against a local browser, without a desktop window."""
import argparse
import os
from pathlib import Path
import re
import subprocess
from shutil import which
from tempfile import TemporaryDirectory

from visor import document


def check(report, browser):
    viewer=document(report)
    script=Path(__file__).with_name("verificar_visor.js").read_text(encoding="utf8")
    if "</script" in script.lower():
        raise ValueError("Unsafe test script.")
    with TemporaryDirectory(prefix="ict4-ui-audit-") as d:
        root=Path(d)
        check_page=root/"check.html"
        html=viewer.read_text(encoding="utf8")
        check_page.write_text(html.replace("</html>", "<script>"+script+"</script></html>"), encoding="utf8")
        result=subprocess.run([str(browser), "--headless=new","--disable-gpu","--no-first-run",
                    "--disable-background-networking", f"--user-data-dir={root/'profile'}",
                    "--virtual-time-budget=6500","--dump-dom",check_page.as_uri()],
                   capture_output=True, timeout=90, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        observed=re.search(rb'<body[^>]*data-phase-audit="([^"]+)"',result.stdout)
        if not observed or observed[1]!=b"PASS":
            raise AssertionError(observed[1].decode(errors="replace") if observed else "Missing viewer verdict.")
        return viewer.name


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    defaults=[Path(os.environ.get("ProgramFiles(x86)", ""))/"Microsoft/Edge/Application/msedge.exe",
              Path(os.environ.get("ProgramFiles", ""))/"Microsoft/Edge/Application/msedge.exe"]
    defaults.extend(Path(x) for p in ("microsoft-edge", "chromium", "google-chrome") if (x:=which(p)))
    parser.add_argument("--browser",type=Path,default=next((p for p in defaults if p.is_file()),None))
    parser.add_argument("reports",nargs="+",type=Path)
    args=parser.parse_args()
    if not args.browser:
        parser.error("Specify a local Chromium-compatible browser.")
    for p in args.reports:
        print("PASS", check(p,args.browser),flush=True)
