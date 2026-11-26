# advent-of-code
Python solutions for problems in the [Advent of Code](http://adventofcode.com)
(Work In Progress)

## Setup

1. Install [uv](https://docs.astral.sh/uv/) and run `uv sync`.
2. Log in to adventofcode.com in a browser, copy the value of the `session` cookie, and save it in `~/.config/aocd/token`.

## Working on a puzzle

```
uv run aoc.py get 2026 1       # download the puzzle, create 2026/day01.py if missing
uv run aoc.py test 2026 1      # run the solution and compare with the expected answers
uv run aoc.py submit 2026 1    # send the answer for the first unsolved part
```

`get` saves these files in `puzzles/2026/01/`, which git ignores:

| File | Contents |
|---|---|
| `statement.md` | The puzzle text. Part 2 appears after part 1 is accepted. |
| `input.txt` | Your puzzle input. |
| `example1.txt`, `example2.txt`, ... | Example inputs taken from the statement. |
| `answers.txt` | Expected answers: one line per input file with the file name, part 1 and part 2. `-` means unknown. |

The expected answers for the examples are extracted automatically and can be wrong. Correct them in `answers.txt`; later downloads keep your values.

## Solutions

A solution lives in `YEAR/dayDD.py`, takes the input file path as its only argument, and prints one line starting with `Part 1:` and one starting with `Part 2:`.

```
uv run 2023/day09.py puzzles/2023/09/input.txt
```
