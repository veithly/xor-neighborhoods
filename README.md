# xor-neighborhoods

Count neighbors of many fixed-width words at once. For example, consider a
set of valid codewords and a list of bit flips a noisy channel can cause.
Which codewords are isolated? Which have multiple possible confusions?

Requires Python 3.10+ and no third-party packages. Copy
`xor_neighborhoods.py` next to your code.

    >>> from xor_neighborhoods import XorSpace, indices
    >>> s = XorSpace(4)
    >>> valid = s.pack([0, 1, 2, 7, 15])
    >>> flips = [1, 2, 4, 8]
    >>> {k: list(indices(v)) for k, v in sorted(s.by_degree(valid, flips).items())}
    {1: [1, 2, 7, 15], 2: [0]}
    >>> list(indices(s.isolated(valid, [1, 2, 4])))
    [7, 15]
    >>> list(indices(s.translate(valid, 6)))
    [1, 4, 6, 7, 9]
    >>> planes = s.degree_planes(valid, flips)
    >>> def degree(word):
    ...     return sum(((plane >> word) & 1) << j for j, plane in enumerate(planes))
    >>> degree(0), degree(15)
    (2, 1)

## Representation and limits

Bit x of a Python integer represents vertex x. Each nonzero delta adds
undirected edges between occupied vertices x and x XOR delta. Repeated
words and repeated deltas are ignored. The translation method also accepts
zero as the identity. All inputs must be nonnegative plain integers (not
booleans), width 0 through 22. Width zero has one available vertex.

This is intended for **dense** sets. For width w a full plane uses 2^w
bits before Python overhead; a sparse hash set is usually better at large
widths. The space caches one swap mask per bit position used. Each set bit
of a delta swaps adjacent blocks with a handful of big-integer operations.
Degree counting adds neighbor sets in parallel using binary carry planes;
`by_degree` then splits vertices by these planes. Request `isolated` to
skip all counting. A single edgeless graph has no nonzero degree planes;
an empty graph has no histogram entries.

## Tests

    python -B -m unittest -q
    python -B -m doctest README.md

The tests include every support and every simple XOR generator set on
three-bit words, plus independent seeded comparisons and input checks.

MIT licensed.
