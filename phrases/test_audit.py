"""Small executable checks for segmentation, anchoring and scoring."""
import unittest
from audit import Inventory, Row, edit, inline, matches, paragraphs, score, wrap, METRICS
from detail import classify, signs
from challenge import moves


class Cases(unittest.TestCase):
    def test_barriers(self):
        rows = list(paragraphs([
            "<f1r> <! $I=H $H=1 $L=A>",
            "<f1r.1,@P0> <%>ol.da,iin.chy<->sho.chol",
            "<f1r.2,+P0> daiin.?.ol<$>",
            "<f1r.3,+P0> <%>ol.daiin", "<f1r.5,+P0> chy<$>",
            "<f1r.6,+P0> <%>ol", "<f1r.7,=P0> daiin<$>",
            "<f1r.8,+P0> <%>ol", "<f1r.9,+P0> <%>daiin<$>",
        ]))
        self.assertEqual(list(map(len, rows)), [2, 1])
        a, b = rows[0]
        self.assertEqual(list(inline(a, 2)), [(("sho", "chol"), 5)])
        self.assertEqual(wrap(a, b, 2, 1), ("chol", "daiin"))
        self.assertIsNone(wrap(a, b, 3, 1))
        self.assertFalse(list(inline(b, 2)))

    def test_edits(self):
        self.assertEqual(edit(("a", "qod", "a"), ("a", "yod", "a"), 1), ("start", "q>y", 1))
        self.assertEqual(edit(("ar", "b"), ("am", "b"), 1), ("end", "r>m", 1))
        self.assertEqual(edit(("aa", "b"), ("a", "b"), 1), ("end", "drop a", 2))
        self.assertIsNone(edit(("ab", "c"), ("a", "bc"), 1))

    def test_witness(self):
        book = Inventory()
        q = ("okol", "ydaiin")
        for words in [q, ("okoly", "daiin"), ("okol", "daiin"), ("okol", "ydain")]:
            for leaf in [2, 3]:
                row = Row(f"f{leaf}v.1", ("H", "1", "A"), leaf, words)
                book.by_phrase[words].append((row, 1))
        book.index()
        self.assertEqual(len(list(matches(book, q, 1, 2))), 4)
        self.assertIn("shift_y", signs(book, q, 1, 2))
        self.assertEqual(list(moves(q)), [("okoly", "daiin")])
        self.assertEqual(list(score(book, q, 1, 2)), [1, 1, 1, 0, 1, 1, 1])
        self.assertEqual(len(METRICS), 7)

    def test_boundary(self):
        self.assertEqual(classify(["choly", "daiin"], 1, ["chol", "y", "daiin"]), "kept")
        self.assertEqual(classify(["ol", "daiin"], 1, ["oldaiin"]), "deep")
        self.assertEqual(classify(["chory", "tchor"], 1, ["chor", "ytchor"]), "edge_y")


if __name__ == "__main__":
    unittest.main()
