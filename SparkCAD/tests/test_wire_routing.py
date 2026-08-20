import unittest

from app.wire import build_orthogonal_points


class WireRoutingTests(unittest.TestCase):
    def test_straight_segment_when_same_row_or_column(self):
        self.assertEqual(build_orthogonal_points((0, 0), (100, 0)), [(0, 0), (100, 0)])
        self.assertEqual(build_orthogonal_points((40, 10), (40, 80)), [(40, 10), (40, 80)])

    def test_single_bend_for_diagonal_connections(self):
        points = build_orthogonal_points((10, 20), (100, 80))
        self.assertEqual(points[0], (10, 20))
        self.assertEqual(points[1], (55.0, 20))
        self.assertEqual(points[2], (55.0, 80))
        self.assertEqual(points[3], (100, 80))


if __name__ == "__main__":
    unittest.main()
