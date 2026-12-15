"""Bit-parallel degree queries on an induced XOR graph, with no dependencies."""

__all__ = ["XorSpace", "indices"]


def _integer(value):
    if type(value) is not int:
        raise TypeError("plain integers required")
    if value < 0:
        raise ValueError("negative values are not supported")
    return value


def indices(bits):
    """Iterate set-bit positions in increasing order."""
    bits = _integer(bits)
    while bits:
        low = bits & -bits
        yield low.bit_length() - 1
        bits ^= low


class XorSpace:
    """An immutable bit width with lazily cached XOR permutation masks.

    Vertices are words from 0 through 2**width-1. A set of words is packed
    into one nonnegative integer: bit x records membership of word x.
    """

    __slots__ = ("_width", "_lower")
    MAX_WIDTH = 22

    def __init__(self, width):
        width = _integer(width)
        if width > self.MAX_WIDTH:
            raise ValueError(f"width exceeds {self.MAX_WIDTH}")
        self._width = width
        self._lower = {}

    @property
    def width(self):
        return self._width

    def _word(self, x):
        if _integer(x).bit_length() > self._width:
            raise ValueError("word outside space")
        return x

    def _bits(self, bits):
        if _integer(bits).bit_length() > (1 << self._width):
            raise ValueError("set outside space")
        return bits

    def pack(self, words):
        """Build a packed set. Duplicate words have no effect."""
        data = bytearray(((1 << self._width) + 7) // 8)
        for x in words:
            self._word(x)
            data[x >> 3] |= 1 << (x & 7)
        return int.from_bytes(data, "little")

    def _mask(self, j):
        # Start with a run of 2**j ones; each doubling copies a pair
        # of runs. This avoids large-integer division by a long divisor.
        if j not in self._lower:
            m = (1 << (1 << j)) - 1
            for k in range(j + 1, self._width):
                m |= m << (1 << k)
            self._lower[j] = m
        return self._lower[j]

    def translate(self, bits, delta):
        """Return {x XOR delta : x in bits}, in packed form."""
        self._bits(bits)
        for j in indices(self._word(delta)):
            stride = 1 << j
            lo = self._mask(j)
            bits = ((bits & lo) << stride) | ((bits >> stride) & lo)
        return bits

    def _neighborhoods(self, bits, deltas):
        self._bits(bits)
        seen = set()
        for d in deltas:
            if not self._word(d):
                raise ValueError("zero delta would add loops")
            if d not in seen:
                seen.add(d)
                yield bits & self.translate(bits, d)

    def isolated(self, bits, deltas):
        """Keep just the vertices without a distinct neighbor in bits."""
        out = bits
        for neighbors in self._neighborhoods(bits, deltas):
            out &= ~neighbors
        return out

    def degree_planes(self, bits, deltas):
        """Binary digit planes, low first. Nonmembers are always zero.

        A graph without edges produces (). For a degree d at word x,
        plane j contains x iff bit j of d is 1.
        """
        planes = []
        for carry in self._neighborhoods(bits, deltas):
            j = 0
            while carry and j < len(planes):
                carry, planes[j] = planes[j] & carry, planes[j] ^ carry
                j += 1
            if carry:
                planes.append(carry)
        return tuple(planes)

    def by_degree(self, bits, deltas):
        """Map each attained degree to the packed set of its vertices."""
        planes = self.degree_planes(bits, deltas)
        bins = {0: bits} if bits else {}
        for j, plane in enumerate(planes):
            new = {}
            for degree, words in bins.items():
                high, low = words & plane, words & ~plane
                if low:
                    new[degree] = low
                if high:
                    new[degree + (1 << j)] = high
            bins = new
        return bins
