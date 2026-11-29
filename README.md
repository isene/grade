# grade

An energy label for a running Linux program, from A to G.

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

## The grades

| Grade | Power | Example on the author's laptop |
|---|---|---|
| A | under 1 mW | a window manager at rest |
| B | under 3 mW | a status bar that updates each second |
| C | under 10 mW | |
| D | under 30 mW | |
| E | under 100 mW | a terminal dashboard with a chat pane |
| F | under 300 mW | Claude Code sessions |
| G | 300 mW or more | a browser tab playing a game |

Each step allows about three times the power of the one before it.

## How it prices

Each millisecond of processor time a second costs 4.1 mW. That figure
was measured on a Dell XPS 14 in 2026; other laptops land near it. A
process that ends while grade watches is not counted.

## Build

grade is written in [Simpler](https://github.com/isene/simpler):

```
simpler build grade.smplr -o grade
```

It may read only `/proc/`, and nothing else (`simpler what grade.smplr`).

## Licence

Public domain ([Unlicense](LICENSE)).
