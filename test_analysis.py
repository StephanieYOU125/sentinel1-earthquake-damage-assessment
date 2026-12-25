import unittest
from analyze import exact, flags, summarize, ROOT


class Analysis(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(summarize(), (ROOT / "results/summary.md").read_text(encoding="utf-8"))

    def test_overlap_and_boundary(self):
        a, b, ids = flags([dict(site="X", vv="-2", vh="2")], 2)
        self.assertEqual(a & b, {"X"})
        self.assertEqual(a | b, ids)

    def test_invalid(self):
        row = dict(site="X", vv=0, vh=1)
        for data in ([row, row], [dict(row, vv="nan")], []):
            with self.assertRaises(ValueError):
                flags(data, 1)

    def test_paired(self):
        self.assertEqual(exact(2, 6), 74/256)
        self.assertEqual(exact(0, 0), 1)


class V4(unittest.TestCase):
    def test_grid(self):
        from v4 import report, rows
        data = rows(ROOT / "data/v4.csv")
        self.assertEqual(report(data), (ROOT / "results/v4.md").read_text(encoding="utf-8"))
        for invalid in (data[:-1], data + data[:1]):
            with self.assertRaises(ValueError):
                report(invalid)
