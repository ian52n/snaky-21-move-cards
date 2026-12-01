"""Find which shapes of combined_bases.csv are h = 2 cards (or inline expressions) of Appendix D.

Run it from this folder. It writes shapes.js, the data that index.html draws:

    python3 match.py

Appendix D is read from ../flat, where every inline expression has its own line and a label:
'357.2' is the 2nd child of card 357, written in parentheses there.

An h = 2 card combines two bases. It says: Maker owns A, and it is his turn to take the pivot p.
After that he owns A and p, and the cells of T that are left are the ones he needs. So the card's
shape is (A ∪ {p}, T \\ A \\ {p}). Cards with the same shape differ only in which cell is p.
"""
import ast
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'study')]
sys.dont_write_bytecode = True  # don't leave a __pycache__ in those folders
from combine_bases import R, standard_position
from cards import base, combine


def read_shapes():
    """The rows of combined_bases.csv, in order."""
    with open(ROOT / 'combined_bases.csv', newline='') as file:
        return [(frozenset(ast.literal_eval(row['shape[0]'])), frozenset(ast.literal_eval(row['shape[1]'])))
                for row in csv.DictReader(file)]


def read_h2_cards():
    """(label, shape) for every h = 2 card and inline expression: the lines that use only bases 0-5."""
    labels = [line.split()[1] for line in (ROOT / 'flat' / 'labels.txt').read_text().splitlines()]
    bases = [base(j) for j in range(6)]
    found = []
    for line in (ROOT / 'flat' / 'certificate-flat.txt').read_text().splitlines():
        number, pivot, *children = line.split()
        if all(int(word.split(':')[0]) < 6 for word in children):
            card = combine(int(number), line, bases)  # Lemma 3, rule (2)
            assert card['h'] == 2
            owned = frozenset(card['A'] | {card['pivot']})
            found.append((labels[int(number)], (owned, frozenset(card['T']) - owned)))
    return found


def main():
    shapes = read_shapes()

    # row_of[shape] is the row that holds the shape, for every orientation of every row.
    row_of = {}
    for row, shape in enumerate(shapes):
        for s in range(8):
            assert row_of.setdefault(standard_position(R(s, shape)), row) == row  # no two rows are copies

    cards = read_h2_cards()
    labels_of = [[] for shape in shapes]
    missing = []
    for label, shape in cards:
        row = row_of.get(standard_position(shape))
        if row is None:
            missing.append(label)
        else:
            labels_of[row].append(label)

    out = [{'row': row + 1, 'owned': sorted(shape[0]), 'needed': sorted(shape[1]), 'cards': labels_of[row]}
           for row, shape in enumerate(shapes)]
    (HERE / 'shapes.js').write_text('const SHAPES = ' + json.dumps(out, separators=(',', ':')) + ';\n')

    print(len(shapes), 'shapes in combined_bases.csv')
    print(len(cards), 'h = 2 cards and inline expressions in Appendix D')
    print(sum(1 for labels in labels_of if labels), 'shapes are one of them')
    print('not in combined_bases.csv:', ', '.join(missing) or 'none')


if __name__ == '__main__':
    main()
