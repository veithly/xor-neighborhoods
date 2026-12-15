import random
import unittest
from xor_neighborhoods import XorSpace, indices


class XorTests(unittest.TestCase):
    def compare(self, space, words, deltas):
        bits = space.pack(words)
        words, deltas = set(words), set(deltas)
        bins = {}
        for x in words:
            d = sum((x ^ y) in deltas for y in words)
            bins[d] = bins.get(d, 0) | (1 << x)
        self.assertEqual(space.by_degree(bits, iter(deltas)), bins)
        self.assertEqual(space.isolated(bits, deltas), bins.get(0, 0))
        self.assertEqual(list(indices(bits)), sorted(words))

    def test_all_three_bit_graphs(self):
        space = XorSpace(3)
        for b in range(256):
            for a in range(128):
                self.compare(space, list(indices(b)), list(indices(2*a)))

    def test_translation(self):
        space = XorSpace(7)
        for d in range(128):
            for x in range(128):
                self.assertEqual(space.translate(1 << x, d), 1 << (x ^ d))

    def test_seeded_graphs(self):
        rng = random.Random(52841)
        for w in range(1, 11):
            space = XorSpace(w)
            for _ in range(12):
                words = rng.sample(range(1 << w), rng.randrange((1 << w) + 1))
                deltas = rng.sample(range(1, 1 << w), rng.randrange(min(1 << w, 75)))
                self.compare(space, words, deltas)

    def test_binary_carries_and_duplicates(self):
        space = XorSpace(5)
        bits = space.pack(list(range(32))*2)
        self.assertEqual(space.degree_planes(bits, list(range(1, 17))*3), (0, 0, 0, 0, bits))
        self.assertEqual(space.by_degree(bits, [1,1,2,2]), {2: bits})
        self.assertEqual(space.by_degree(1, []), {0: 1})
        self.assertEqual(space.by_degree(0, []), {})

    def test_empty_word(self):
        space = XorSpace(0)
        self.assertEqual(space.translate(1, 0), 1)
        self.assertEqual(space.isolated(1, []), 1)

    def test_validation(self):
        s = XorSpace(2)
        for fn, args in ((XorSpace, (-1,)), (XorSpace, (23,)), (s.pack, ([4],)),
                         (s.translate, (16, 0)), (s.translate, (0, 4)),
                         (s.isolated, (0, [0])), (s.by_degree, (0, [-1])),
                         (s.degree_planes, (-1, []))):
            with self.assertRaises(ValueError):
                fn(*args)
        for value in (True, 1.2, None):
            with self.assertRaises(TypeError):
                s.pack([value])
        with self.assertRaises(ValueError):
            list(indices(-1))


if __name__ == "__main__":
    unittest.main()
