"""Download Advent of Code puzzles, check solutions against known answers, submit answers.

    uv run aoc.py get YEAR DAY      download the statement, input, examples and known answers
    uv run aoc.py test YEAR DAY     run the solution on every file listed in answers.txt
    uv run aoc.py submit YEAR DAY   send the answer for the first unsolved part

Downloads go to puzzles/YEAR/DAY/, which git ignores. The login cookie is read from
~/.config/aocd/token. A solution lives in YEAR/dayDAY.py, takes the input file path as
its only argument, and prints one line starting "Part 1:" and one starting "Part 2:".
"""
import re
import subprocess
import sys
from pathlib import Path

import aocd
from aocd.models import Puzzle
from bs4 import BeautifulSoup
from markdownify import markdownify

ROOT = Path(__file__).parent

NEW_SOLUTION = """# https://adventofcode.com/YEAR/day/DAY
import sys

file = sys.argv[1]

# all lines from file
def lines():
    with open(file) as f:
        return [x.strip('\\n') for x in f.readlines()]

print('Part 1:', None)
print('Part 2:', None)
"""


def puzzle_folder(year, day):
    return ROOT / f'puzzles/{year}/{day:02}'


def solution_file(year, day):
    return ROOT / f'{year}/day{day:02}.py'


def read_answers(path):
    """One line per input file: file name, expected part 1, expected part 2. '-' means unknown."""
    if not path.exists():
        return {}
    return {name: [one, two] for name, one, two in map(str.split, path.read_text().splitlines())}


def printed_parts(output):
    """
    >>> printed_parts('some debug line\\nPart 1: 142\\nPart 2:  a,b \\n')
    {'1': '142', '2': 'a,b'}
    """
    return dict(re.findall(r'^Part ([12]): *(.*?) *$', output, re.M))


def run(year, day, input_file):
    result = subprocess.run([sys.executable, solution_file(year, day), input_file], capture_output=True, text=True)
    print(result.stdout + result.stderr, end='')
    return printed_parts(result.stdout)


def get(year, day):
    puzzle = Puzzle(year, day)
    folder = puzzle_folder(year, day)
    folder.mkdir(parents=True, exist_ok=True)

    if not (folder / 'input.txt').exists():
        (folder / 'input.txt').write_text(puzzle.input_data + '\n')

    # Ask for the accepted answers before anything else: while a part is unsolved this makes the
    # package download the puzzle page again, so the statement and examples below include part 2
    # as soon as it is unlocked.
    accepted = [getattr(puzzle, 'answer_a', None), getattr(puzzle, 'answer_b', None)]

    found = {}
    for number, example in enumerate(puzzle.examples, 1):
        name = f'example{number}.txt'
        found[name] = [example.answer_a, example.answer_b]
        if not (folder / name).exists():
            (folder / name).write_text(example.input_data + '\n')
    found['input.txt'] = accepted

    # _get_prose is the package's only way to get the page it saved; it has no public one.
    parts = BeautifulSoup(puzzle._get_prose(), 'html.parser').select('article.day-desc')
    (folder / 'statement.md').write_text('\n'.join(markdownify(str(part), heading_style='ATX') for part in parts))

    # Values already in answers.txt may have been corrected by hand, so only unknown ones are filled in.
    answers = read_answers(folder / 'answers.txt')
    for name, values in found.items():
        old = answers.get(name, ['-', '-'])
        answers[name] = [o if o != '-' else (v or '-') for o, v in zip(old, values)]
    (folder / 'answers.txt').write_text(''.join(f'{name} {one} {two}\n' for name, (one, two) in answers.items()))

    solution = solution_file(year, day)
    if not solution.exists():
        solution.parent.mkdir(exist_ok=True)
        solution.write_text(NEW_SOLUTION.replace('YEAR', str(year)).replace('DAY', str(day)))


def test(year, day):
    """Returns True if any printed answer differs from a known expected answer."""
    folder = puzzle_folder(year, day)
    failed = False
    for name, expected in read_answers(folder / 'answers.txt').items():
        print(f'--- {name}')
        printed = run(year, day, folder / name)
        for part, want in zip('12', expected):
            if want == '-':
                continue
            if printed.get(part) == want:
                print(f'    part {part} correct')
            else:
                failed = True
                print(f'    part {part} WRONG: expected {want}, printed {printed.get(part)}')
    return failed


def submit(year, day):
    part = '2' if getattr(Puzzle(year, day), 'answer_a', None) else '1'
    answer = run(year, day, puzzle_folder(year, day) / 'input.txt').get(part)
    if answer in (None, 'None'):
        sys.exit(f'The solution printed no answer for part {part}.')
    aocd.submit(answer, part=part, day=day, year=year, reopen=False)
    get(year, day)


if __name__ == '__main__':
    commands = {'get': get, 'test': test, 'submit': submit}
    if len(sys.argv) != 4 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    sys.exit(commands[sys.argv[1]](int(sys.argv[2]), int(sys.argv[3])))
