# If the previous word ends in y, is q more likely?

[Topics](../README.md) · [Counts by page and spelling](strata.csv) · [Summary](odds.csv) · [Code](pairing.py)

[Emma May Smith and Marco Ponzi (2018), pp. 5–7](https://agnosticvoynich.wordpress.com/wp-content/uploads/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf) described the preference for `y.q` across spaces. We ask how much remains if we compare **the same right-hand spelling with and without q on the same page**. For instance, compare `qol` with `ol` immediately following a word ending in `y` versus a different ending.

| Section and attributed hand | ZL odds ratio | IT odds ratio | ZL / IT informative pairs |
|---|---:|---:|---:|
| Herbal 1 | 5.38 | 5.30 | 41 / 84 |
| Herbal 2 | 1.98 | 1.82 | 73 / 89 |
| Bathing 2 | 10.11 | 10.97 | 862 / 1,221 |
| Stars 3 | 4.50 | 4.58 | 1,435 / 1,805 |

A ratio above one means higher odds of the q version after y in these comparisons. This is especially striking in the bathing pages. It measures odds, not a fold increase in probability. Position, adjacent formulae, section, scribal hand and the choice of word can still matter. These are exploratory point estimates. Sparse herbal counts deserve particular caution. Two readings give a sensitivity check on one book.

## How to check it

`python3 corpus/pairing.py` recomputes all eight outcomes from the distributed cell counts. To regenerate from text see [inputs](../SOURCES.md).

Use adjacent clean lowercase tokens in a P0 row. Keep row edges but never cross a drawing break, skipped token or row boundary. This earlier test does not require the complete paragraphs used for the other studies. Omit the prior pilot leaf 26. Assign each leaf to the first group in H1, H2, B2, S3 order where it has qualifying rows, retaining only those rows. This prevents a shared numbered leaf across groups. Inline metadata can change the hand assignment.

Restrict right words to `qo…` or `o…`. Group by reading, section and hand, page and right spelling after removing one optional q. The four counts are `a,b,c,d` in the order y with q, y without q, other ending with q, other ending without q. Keep informative strata where `ad+bc > 0`. The Mantel–Haenszel odds ratio is `sum(ad/n) / sum(bc/n)` with `n=a+b+c+d` in each stratum. A few rows can contribute many overlapping pairs. A written convention, a choice among related words and a sound-conditioned change can all produce this association.
