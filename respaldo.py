import datetime
import os
import pathlib
import re
import subprocess
import sys
import tempfile

root = pathlib.Path(sys.argv[1])
state = pathlib.Path(__file__).parent
url = "https://gitlab.com/ict-group9343751/ICT-project.git"
branch = "refs/heads/respaldo/pc"
ref = "refs/ict4/backup"
env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")


def git(*args):
    result = subprocess.run(
        [r"C:\Program Files\Git\cmd\git.exe", "-c", "credential.interactive=false", *args],
        cwd=root, env=env, capture_output=True, timeout=100,
        creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise RuntimeError(args[0] + " " + result.stderr.decode(errors="replace")[-400:])
    return result.stdout.decode().strip()


def backup():
    if not (root / ".git").is_dir() or git("remote", "get-url", "origin") != url:
        raise RuntimeError("Repositorio inesperado")
    if git("ls-files", "-u"):
        raise RuntimeError("Conflictos pendientes")
    with tempfile.TemporaryDirectory(dir=state) as tmp:
        env["GIT_INDEX_FILE"] = str(pathlib.Path(tmp) / "index")
        git("read-tree", "HEAD")
        git("add", "-u", "--", ".")
        patterns = ["*.py", "*.md", "*.cmd", "*.ps1", "*.bat", "*.mq5", "*.mqh",
                    "*.toml", "*.rst", "*.txt", "*.js", "*.ts", "*.css", "*.html",
                    ".gitignore", ".gitattributes"]
        # Only pass patterns that match new, non-ignored files.
        files = git("ls-files", "--others", "--exclude-standard", "-z", "--", *patterns)
        for name in files.rstrip("\0").split("\0"):
            if name and not re.search(r"(?i)(secret|password|credencial|credential|token|private.key|contrase|^\.|/\.)", name):
                git("--literal-pathspecs", "add", "--", name)
        tree = git("write-tree")
    env.pop("GIT_INDEX_FILE")
    old = git("for-each-ref", "--format=%(objectname)", ref)
    parent = old or git("rev-parse", "HEAD")
    if tree != git("rev-parse", parent + "^{tree}") or not old:
        sha = git("commit-tree", tree, "-p", parent, "-m", "Respaldo ICT 4.0 " + datetime.datetime.now().isoformat(timespec="seconds"))
        git("update-ref", ref, sha, old or "0"*40)
    else:
        sha = old
    git("push", url, ref + ":" + branch)
    if git("ls-remote", url, branch).split()[0] != sha:
        raise RuntimeError("Verificacion remota fallida")
    return sha


if __name__ == "__main__":
    try:
        result = "OK " + backup()
    except Exception as exc:
        result = "ERROR " + str(exc)
    with (state / "backup.log").open("a", encoding="utf-8") as log:
        log.write(datetime.datetime.now().isoformat(timespec="seconds") + " " + result + "\n")
    sys.exit(int(result.startswith("ERROR")))
