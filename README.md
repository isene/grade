# grade

<img src="logo.svg" align="left" width="120" height="120" alt="grade logo">

**An energy label for a running Linux program, from A to G.**

[![Written in](https://img.shields.io/badge/written%20in-Simpler-blue)](https://github.com/isene/simpler)
![Reads](https://img.shields.io/badge/reads-only%20%2Fproc-2ea44f)
![Platform](https://img.shields.io/badge/platform-Linux-444)
![License](https://img.shields.io/badge/license-Unlicense-green)
![Stay Amazing](https://img.shields.io/badge/Stay-Amazing-important)

<br clear="left"/>

```
$ grade claude
watching claude for 30 s
claude: 6 processes, 38 threads, 30.0 s
  CPU      56.0 ms a second
  Wakeups  122.3 a second
  Power    229.7 mW, 5.51 Wh a day
  Grade    F   (A under 1 mW, B 3, C 10, D 30, E 100, F 300, G more)
```

It watches the program for 30 seconds, adds up the processor time it
used, and prices it in milliwatts. Leave the program alone while it
watches to see what it costs when idle, the cost that drains a battery.

## Use

```
grade [-o] NAME|PID [SECONDS]
```

- NAME finds the program by its process name or its file name. Every
  copy that runs counts.
- Everything the program started counts too, so a browser's tabs and
  helpers are in its grade. `-o` counts only the processes named; use it
  for a window manager, a terminal or a shell, whose children are
  programs of their own.

## Grades, measured

Graded on the author's Dell XPS 14 on 29 November 2026 (earth on 1
December), with nobody
using the machine: 30 seconds for a program at rest, 20 for a busy one. Each grade allows about three times the
power of the one before it.

The author's own programs, at rest:

| Program | What it is | Grade | mW | Wakeups a second |
|---|---|---|---|---|
| tile `-o` | tiling window manager, in assembly | A | 0.0 | 0.0 |
| bare `-o` | shell, in assembly | A | 0.0 | 0.0 |
| scribe | text editor | A | 0.0 | 0.0 |
| pointer | file manager | A | 0.0 | 0.0 |
| yank | clipboard history | A | 0.0 | 0.0 |
| astro | astronomy app | A | 0.0 | 0.0 |
| earth | the Earth through 4.5 billion years | A | 0.0 | 0.0 |
| torii | login-page finder for café Wi-Fi | A | 0.0 | 0.0 |
| herald | desktop notifications | A | 0.0 | 0.0 |
| roam | Wi-Fi and VPN | A | 0.0 | 0.0 |
| ferry | folder sync through one relay | A | 0.0 | 0.0 |
| deck `-o` | terminal front for Claude Code | A | 0.0 | 0.0 |
| deck | the same, with a Claude Code session waiting inside, paused after a minute | A | 0.0 | 0.0 |
| glass `-o` | terminal, in assembly, 3 windows | A | 0.0 | 0.0 |
| fleet `-o` | Claude Code session overview | A | 0.0 | 0.0 |
| gaze | web browser, with its open tabs | A | 0.2 | 0.1 |
| drain | finds what drains the battery | A | 0.3 | 0.3 |
| gluon `-o` | mail, calendar and tasks, with a Claude pane | A | 0.5 | 0.3 |
| frame | X display server, in assembly | A | 0.6 | 1.2 |
| strip | status bar, with the small programs it runs | C | 6.2 | 1.6 |

Common Linux programs, at rest and busy:

| Program | Doing what | Grade | mW | Wakeups a second |
|---|---|---|---|---|
| pipewire | sound server, at rest | A | 0.0 | 0.0 |
| wireplumber | sound routing, at rest | A | 0.0 | 0.0 |
| systemd-journald | system log, at rest | A | 0.0 | 0.0 |
| dbus-daemon | message bus, at rest | A | 0.6 | 0.5 |
| postgres | database, at rest | B | 2.0 | 0.8 |
| NetworkManager | network, at rest | B | 2.1 | 1.8 |
| upowerd | battery reports, at rest | B | 2.3 | 1.1 |
| thermald | temperature control, at rest | C | 4.0 | 4.0 |
| syncthing | file sync, at rest | C | 8.7 | 40.4 |
| claude | several Claude Code sessions, waiting | G | 396.9 | 198.3 |
| chrome | a page with a spinning box | G | 582.3 | 705.4 |
| mpv | playing a 1080p video, no window | G | 1,075.9 | 350.7 |
| gzip -9 | packing an endless stream | G | 4,099.2 | 8.4 |
| ffmpeg | encoding 1080p video live | G | 11,017.5 | 1,813.7 |

## The energy league

100 of the most-used Linux programs, graded A to G at rest: Flathub's 60 most installed desktop apps,
21 terminal programs and 19 services. The page at <https://isene.org/grade/> shows them beside the
author's own programs above, with a search field. The list, the script and the results are in [league/](league/).

## How it prices

Each millisecond of processor time a second costs 4.1 mW. That figure
was measured on a Dell XPS 14 in 2026; other laptops land near it. A
child that ends while grade watches counts too, for the time it ran
while watched: Linux adds its time to the process that collected it.

## Install

Download `grade-linux-x86_64` from the [latest release](https://github.com/isene/grade/releases/latest),
make it runnable with `chmod +x grade-linux-x86_64`, and run it. It is one file that needs nothing else.

## Build

grade is written in [Simpler](https://github.com/isene/simpler):

```
simpler build grade.smplr -o grade
```

It may read only `/proc/`, and nothing else (`simpler what grade.smplr`).

## Licence

Public domain ([Unlicense](LICENSE)).
