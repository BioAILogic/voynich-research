"""Small checks of boundaries, reference eligibility and counted outcomes."""
import unittest
from study import split_rows, paragraphs, extract, switches, score, indexes, agreement


def lines(*records):
    return ["<f1r> <! $I=H $H=1 $L=A>", *records]


class Cases(unittest.TestCase):
    def test_two_stems(self):
        raw = lines("<f1r.1,@P0> <%>foo.oly<->daiin.kol<->ytchy",
                    "<f1r.2,+P0> bar<~>baz.?,a<->tt<$>")
        entries = list(extract("A", list(paragraphs(raw)), split_rows(raw)))
        self.assertEqual([(x["kind"], x["left"], x["right"]) for x in entries],
                         [("space","foo","oly"), ("gap","oly","daiin"),
                          ("space","daiin","kol"), ("gap","kol","ytchy"), ("wrap","ytchy","bar")])
        self.assertEqual([x["ordinal"] for x in entries if x["kind"] == "gap"], [1, 2])

    def test_shift(self):
        self.assertIn(("y", "left", ("ol", "ydaiin")), switches("oly", "daiin"))
        self.assertIn(("y", "right", ("chory", "tchor")), switches("chor", "ytchor"))
        self.assertEqual(list(switches("dy", "ol")), [])
        self.assertEqual(list(switches("y", "chor")), [])

    def test_witness(self):
        raw = lines("<f1r.1,@P0> <%>oly<->daiin.ol.ydaiin<$>",
                    "<f2r> <! $I=H $H=1 $L=A>", "<f2r.1,@P0> <%>ol<->ydaiin<$>",
                    "<f3r> <! $I=H $H=1 $L=A>", "<f3r.1,@P0> <%>ol.ydaiin<$>")
        ps = list(paragraphs(raw))
        gap = next(extract("A", ps, split_rows(raw)))
        self.assertFalse(score(gap, *indexes(ps[:2]))["hit"])
        self.assertTrue(score(gap, *indexes(ps))["hit"])
        self.assertNotEqual(agreement(gap), agreement(dict(gap, ordinal=2)))

    def test_paragraphs(self):
        raw = lines("<f1r.1,@P0> <%>ol.ydaiin", "<f1r.2,+Pc> xxx<$>")
        self.assertFalse(list(paragraphs(raw)))
        raw[1] += "<$>"
        self.assertEqual(len(list(paragraphs(raw))), 1)


if __name__ == "__main__":
    unittest.main()
