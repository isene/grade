#!/usr/bin/env python3
"""The energy league: grade the programs in list.tsv, one at a time, at rest.

    league.py install     build the container and install the Flathub apps
    league.py grade       grade every program; results go to results.tsv
    league.py grade 7     grade only row 7 (counted from 1); 61-85 grades a range
    league.py retest      grade again the desktop apps at C or worse, or that did not start, and keep
                          the lower reading: a first start can fill caches (Firefox's first on the
                          graphics chip took 947 ms of processor time a second)
    league.py page        write ../docs/index.html, with the author's own programs from own.tsv

Desktop apps run from Flathub in a Debian container, on a hidden display
(frame :97, in memory only). frame lends them the graphics chip and keeps
them to a refresh rate, as a real screen does. Terminal programs run in tmux in the same container, and the
services named "host" are graded where they already run. Each program is
left alone for 30 seconds, then grade watches it for 30 more.
"""

import html
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "grade-league"
DISPLAY = ":97"
SETTLE, WATCH = 30, 30
USER_ENV = ["-e", f"DISPLAY={DISPLAY}", "-e", "XDG_RUNTIME_DIR=/run/user/1000", "-e", "HOME=/home/user"]
GRADES = "ABCDEFG"


def sh(*cmd: str, check: bool = True, capture: bool = False) -> str:
    r = subprocess.run(cmd, check=check, text=True, capture_output=capture)
    return r.stdout if capture else ""


def rows() -> list[list[str]]:
    lines = (HERE / "list.tsv").read_text().splitlines()
    return [ln.split("\t") for ln in lines if ln and not ln.startswith("#")]


def start_container() -> str:
    """Start the hidden display and the container if they are not up; return the container id."""
    if not Path("/tmp/.X11-unix/X97").exists():
        home = Path("/tmp/league/frame-home")
        home.mkdir(parents=True, exist_ok=True)
        subprocess.Popen([os.path.expanduser("~/bin/frame"), DISPLAY[1:], "--fbtest", "--noinput"],
                         env={**os.environ, "HOME": str(home)},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(1)
    cid = sh("docker", "ps", "-q", "--no-trunc", "-f", f"name=^{NAME}$", capture=True).strip()
    if cid:
        return cid
    sh("docker", "rm", "-f", NAME, check=False, capture=True)
    sh("docker", "build", "-q", "-t", NAME, str(HERE), capture=True)
    # Flatpak's sandbox needs to mount /proc and set up its own network: these
    # rights, short of a fully privileged container.
    cid = sh("docker", "run", "-d", "--name", NAME, "--security-opt", "seccomp=unconfined",
             "--security-opt", "apparmor=unconfined", "--security-opt", "systempaths=unconfined",
             "--cap-add", "SYS_ADMIN", "--cap-add", "NET_ADMIN", "--shm-size", "2g", "--device", "/dev/dri",
             "-v", f"{NAME}-flatpak:/var/lib/flatpak", "-v", "/tmp/.X11-unix/X97:/tmp/.X11-unix/X97",
             NAME, capture=True).strip()
    gpu = os.stat("/dev/dri/renderD128").st_gid  # the laptop's render group, so apps may use the chip
    sh("docker", "exec", NAME, "sh", "-c",
       f"groupadd -g {gpu} gpu && usermod -aG gpu user && "
       "mkdir -p /run/user/1000 /run/sshd && chown user:user /run/user/1000 && chmod 700 /run/user/1000"
       " && ssh-keygen -A >/dev/null && mkdir -p /home/user/.newsboat"
       " && echo https://www.debian.org/News/news > /home/user/.newsboat/urls && chown -R user:user /home/user")
    return cid


def install() -> None:
    start_container()
    for kind, target, *_ in rows():
        if kind == "flatpak":
            print("installing", target, flush=True)
            sh("docker", "exec", NAME, "flatpak", "install", "-y", "--noninteractive", "flathub", target, check=False)


def container_pids(cid: str) -> list[int]:
    """Host process ids in the container, oldest first."""
    found = []
    for p in Path("/proc").iterdir():
        if p.name.isdigit():
            try:
                if cid in (p / "cgroup").read_text():
                    found.append((int((p / "stat").read_text().rsplit(")", 1)[1].split()[19]), int(p.name)))
            except OSError:
                pass  # it ended while we looked
    return [pid for _, pid in sorted(found)]


def children(pid: int) -> list[int]:
    """Every process below this one."""
    kids = {}
    for p in Path("/proc").iterdir():
        if p.name.isdigit():
            try:
                kids.setdefault(int((p / "stat").read_text().rsplit(")", 1)[1].split()[1]), []).append(int(p.name))
            except OSError:
                pass
    out, todo = [], [pid]
    while todo:
        for k in kids.get(todo.pop(), []):
            out.append(k)
            todo.append(k)
    return out


def comm(pid: int) -> str:
    try:
        return Path(f"/proc/{pid}/comm").read_text().strip()
    except OSError:
        return ""


def find(cid: str, name: str) -> int | None:
    """The newest process in the container with this name."""
    pids = [p for p in container_pids(cid) if comm(p) == name]
    return pids[-1] if pids else None


def start(kind: str, target: str) -> str:
    """Start one program in the container; return the process name to find it by."""
    ex = ["docker", "exec", "-d", *USER_ENV, "-u", "user", NAME]
    if kind == "flatpak":
        sh(*ex, "dbus-run-session", "--", "flatpak", "run", target)
        return "dbus-run-sessio"
    if kind == "daemon":
        cmd = {"cupsd": ["cupsd", "-f"], "cron": ["cron", "-f"], "sshd": ["/usr/sbin/sshd", "-D"],
               "rsyslogd": ["rsyslogd", "-n"]}[target]
        sh("docker", "exec", "-d", NAME, *cmd)
        return target
    cmd = {"tmux": "bash", "screen": "bash", "less": "less /etc/services", "emacs": "emacs -nw"}.get(target, target)
    if target == "screen":
        sh(*ex, "screen", "-dmS", "s", "bash")
        return "screen"
    sh("docker", "exec", *USER_ENV, "-u", "user", NAME, "tmux", "new-session", "-d", "-x", "120", "-y", "40", cmd)
    return {"tmux": "tmux: server", "nvim": "nvim"}.get(target, target)


def stop() -> None:
    sh("docker", "exec", NAME, "sh", "-c",
       "pkill -u user; pkill -x cupsd; pkill -x cron; pkill -x sshd; pkill -x rsyslogd; sleep 3; pkill -9 -u user",
       check=False, capture=True)


def parse(out: str) -> dict[str, str]:
    out = re.sub(r"\x1b\[[0-9;]*m", "", out)  # grade colours its letter
    num = lambda pat: (m.group(1).replace(",", "") if (m := re.search(pat, out)) else "")
    return {"cpu": num(r"CPU\s+([\d.,]+) ms"), "wakeups": num(r"Wakeups\s+([\d.,]+)"),
            "mw": num(r"Power\s+([\d.,]+) mW"), "grade": num(r"Grade\s+([A-G])")}


def grade_one(i: int, row: list[str], cid: str) -> list[str]:
    kind, target, name, what = row
    print(f"{i:3} {name}", flush=True)
    note = ""
    if kind == "host":
        out = sh(os.path.expanduser("~/bin/grade"), "-o", target, str(WATCH), check=False, capture=True)
    else:
        by = start(kind, target)
        time.sleep(SETTLE)
        pid = find(cid, by)
        if kind == "flatpak" and pid and not any(comm(p) not in ("dbus-daemon", "bwrap") for p in children(pid)):
            pid = None  # only the wrappers are left: the app itself has ended
        out = sh(os.path.expanduser("~/bin/grade"), str(pid), str(WATCH), check=False, capture=True) if pid else ""
        if not pid:
            note = "did not start"
        stop()
    (Path("/tmp/league/raw")).mkdir(parents=True, exist_ok=True)
    Path(f"/tmp/league/raw/{i:03}.txt").write_text(out)
    g = parse(out)
    return [str(i), kind, target, name, what, g["grade"], g["mw"], g["wakeups"], g["cpu"], note]


def lower(old: str, new: str) -> str:
    """Of two result lines for one program, the one that drew less. One-off work
    (a cache filled, an update checked) can only add to a reading at rest."""
    mw = lambda ln: float(ln.split("\t")[6] or "inf")
    return old if mw(old) <= mw(new) else new


def grade(want: set[int], again: bool = False) -> None:
    cid = start_container()
    res = HERE / "results.tsv"
    done = {}
    if res.exists():
        for ln in res.read_text().splitlines()[1:]:
            done[int(ln.split("\t")[0])] = ln
    for i, row in enumerate(rows(), 1):
        if i not in want:
            continue
        new = "\t".join(grade_one(i, row, cid))
        done[i] = lower(done[i], new) if again and i in done else new
        res.write_text("# row\tkind\ttarget\tname\twhat\tgrade\tmW\twakeups\tcpu ms\tnote\n"
                       + "\n".join(done[k] for k in sorted(done)) + "\n")


KINDS = {"flatpak": "Desktop app", "tui": "Terminal", "daemon": "Service", "host": "Service"}


def page() -> None:
    """Write ../docs/index.html from results.tsv: every program, best first, with the
    author's own programs from own.tsv among them. The count and the tally are the league's."""
    res = [ln.split("\t") for ln in (HERE / "results.tsv").read_text().splitlines()[1:]]
    ok = sorted((r for r in res if r[5]), key=lambda r: (float(r[6]), float(r[7])))
    count = {g: sum(r[5] == g for r in ok) for g in GRADES}
    day = time.strftime("%-d %B %Y", time.localtime((HERE / "results.tsv").stat().st_mtime))
    e = html.escape
    own = [ln.split("\t") for ln in (HERE / "own.tsv").read_text().splitlines() if ln and not ln.startswith("#")]
    rows_html = "\n".join(
        f'<tr><td>{n}</td><td class="g {r[5]}">{r[5]}</td><td>{e(r[3])}</td><td>{e(r[4])}</td>'
        f'<td class="k {r[1]}">{e(KINDS.get(r[1], r[2]))}</td><td>{float(r[6]):,.1f}</td><td>{float(r[7]):,.1f}</td></tr>'
        for n, r in enumerate(sorted(ok + own, key=lambda r: (float(r[6]), float(r[7]))), 1))
    missing = [r[3] for r in res if not r[5]]
    tally = " ".join(f'<span class="g {g}">{g} {count[g]}</span>' for g in GRADES)
    out = (HERE / "page.html").read_text()
    logo = (HERE.parent / "logo.svg").read_text().replace('width="256" height="256"', 'width="120" height="120"')
    for k, v in {"{{LOGO}}": logo.strip(), "{{ROWS}}": rows_html, "{{TALLY}}": tally, "{{N}}": str(len(ok)), "{{DAY}}": day,
                 "{{MISSING}}": (f"<p>Did not start here: {e(', '.join(missing))}.</p>" if missing else "")}.items():
        out = out.replace(k, v)
    (HERE.parent / "docs").mkdir(exist_ok=True)
    (HERE.parent / "docs" / "index.html").write_text(out)
    print("wrote docs/index.html:", len(ok), "programs")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "install":
        install()
    elif what == "page":
        page()
    elif what == "grade":
        a, _, b = (sys.argv[2] if len(sys.argv) > 2 else "1-1000").partition("-")
        grade(set(range(int(a), int(b or a) + 1)))
    elif what == "retest":
        res = [ln.split("\t") for ln in (HERE / "results.tsv").read_text().splitlines()[1:]]
        stop()
        grade({int(r[0]) for r in res if r[1] == "flatpak" and (r[5] in ("C", "D", "E", "F", "G") or r[9])}, again=True)
    else:
        print(__doc__)
