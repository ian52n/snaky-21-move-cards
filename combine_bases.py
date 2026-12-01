"""Find every double threat made by combining two of the six bases from Lemma 4 (repeats allowed).

Run it from this folder. It writes combined_bases.csv, one row per shape:

    python3 combine_bases.py

A point is a tuple (x, y).
A shape is a pair (shape[0], shape[1]) of sets of points:
    shape[0]: the points Maker owns
    shape[1]: the points Maker needs (claiming one completes a copy of Snaky)

The script works in two steps, shown in main() at the bottom:
    1. Generate every shape, with no checks.
    2. Check the shapes, and remove the ones we don't want.
"""
import csv

SNAKY = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (4, 1)]  # S, with points s_0, ..., s_5

# Lemma 4: base j is (S \ {s_j}, {s_j}).
bases = [(frozenset(SNAKY) - {s_j}, frozenset({s_j})) for s_j in SNAKY]


# ---------------------------------------------------------------- Moving shapes

def R_point(s, point):
    """Apply R_s to one point, as defined at the bottom of page 4 and top of page 5."""
    x, y = point
    if s & 2:  # s has the bit of weight 2
        x = -x
    if s & 4:  # s has the bit of weight 4
        y = -y
    if s & 1:  # s has the bit of weight 1
        x, y = y, x
    return (x, y)


def R(s, shape):
    """Apply R_s to every point of a shape."""
    return (frozenset(R_point(s, point) for point in shape[0]),
            frozenset(R_point(s, point) for point in shape[1]))


def shift(shape, j, k):
    """Add (j, k) to every point of a shape."""
    return (frozenset((x + j, y + k) for x, y in shape[0]),
            frozenset((x + j, y + k) for x, y in shape[1]))


def standard_position(shape):
    """Shift a shape so that min_x = min_y = 0 over all of its points."""
    points = shape[0] | shape[1]
    min_x = min(x for x, y in points)
    min_y = min(y for x, y in points)
    return shift(shape, -min_x, -min_y)


# ---------------------------------------------------------------- Step 1: generate

def generate_shapes():
    """Combine b1 with every placement P of b2, for every pair of bases."""
    shapes = []
    for b1 in bases:
        for b2 in bases:
            for s in range(8):
                for j in range(-4, 9):
                    for k in range(-4, 9):
                        P = shift(R(s, b2), j, k)
                        shape = (b1[0] | P[0], b1[1] | P[1])
                        shapes.append(standard_position(shape))
    return shapes


# ---------------------------------------------------------------- Step 2: check and remove

# Each check returns True if the shape has that problem.

def no_shared_point(shape):
    """The two bases have no owned point in common.

    Each base owns 5 points, so their union has 10 points exactly when they share none."""
    return len(shape[0]) == 10


def contradictory(shape):
    """Maker owns a point that he also needs."""
    return len(shape[0] & shape[1]) > 0


def already_won(shape):
    """Maker owns a complete copy of Snaky. It may be a third copy, not one of the two bases."""
    for s in range(8):
        transformed_snaky = [R_point(s, point) for point in SNAKY]
        # s_0 = (0, 0), so shifting by (j, k) puts s_0 at (j, k). Try every owned point as s_0.
        for j, k in shape[0]:
            copy = {(x + j, y + k) for x, y in transformed_snaky}
            if copy <= shape[0]:  # copy is a subset of shape[0]
                return True
    return False


def one_move_stops_both(shape):
    """Both bases need the same point, so Breaker stops both of them by claiming it."""
    return len(shape[1]) == 1


def remove(shapes, problem):
    """Remove every shape that has the problem."""
    return [shape for shape in shapes if not problem(shape)]


def deduplicate(shapes):
    """Keep the first copy of each shape. Two shapes are copies if some R_s maps one to the other."""
    unique = []
    for shape in shapes:
        copies = [standard_position(R(s, shape)) for s in range(8)]
        if not any(copy in unique for copy in copies):
            unique.append(shape)
    return unique


# ---------------------------------------------------------------- Output

def write_csv(shapes, filename):
    """Write one row per shape: shape[0] in the first column, shape[1] in the second."""
    with open(filename, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['shape[0]', 'shape[1]'])
        for shape in shapes:
            writer.writerow([sorted(shape[0]), sorted(shape[1])])


def main():
    # Step 1: generate every shape.
    shapes = generate_shapes()
    print(len(shapes), 'generated')

    # Step 2: check the shapes, and remove the ones we don't want.
    shapes = remove(shapes, no_shared_point)
    print(len(shapes), 'left after removing no_shared_point')

    shapes = remove(shapes, contradictory)
    print(len(shapes), 'left after removing contradictory')

    shapes = remove(shapes, already_won)
    print(len(shapes), 'left after removing already_won')

    shapes = remove(shapes, one_move_stops_both)
    print(len(shapes), 'left after removing one_move_stops_both')

    shapes = deduplicate(shapes)
    print(len(shapes), 'left after removing duplicates')

    write_csv(shapes, 'combined_bases.csv')


if __name__ == '__main__':
    main()
