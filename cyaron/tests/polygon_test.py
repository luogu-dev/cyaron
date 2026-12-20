import random
import unittest
from cyaron import Polygon, Vector


class TestPolygon(unittest.TestCase):

    def test_convex_hull(self):
        hull = Polygon.convex_hull(300,
                                   fx=lambda x: int(x * 100000),
                                   fy=lambda x: int(x * 100000))
        points = hull.points
        points = sorted(points)
        # unique
        tmp = []
        for i in range(0, len(points)):
            if i == 0 or points[i - 1] != points[i]:
                tmp.append(points[i])
        points = tmp
        st = []  # stack
        for i in range(0, len(points)):
            while len(st) >= 2:
                a = st[len(st) - 1]
                b = points[i]
                o = st[len(st) - 2]
                if (a[0] - o[0]) * (b[1] - o[1]) - \
                        (a[1] - o[1]) * (b[0] - o[0]) >= 0:
                    break
                st.pop()
            st.append(points[i])
        g = len(st) + 1
        for i in range(0, len(points) - 1)[::-1]:
            while len(st) >= g:
                a = st[len(st) - 1]
                b = points[i]
                o = st[len(st) - 2]
                if (a[0] - o[0]) * (b[1] - o[1]) - \
                        (a[1] - o[1]) * (b[0] - o[0]) >= 0:
                    break
                st.pop()
            st.append(points[i])
        st.pop()
        self.assertEqual(len(st), len(hull.points))

    def test_perimeter_area(self):
        poly = Polygon([[0, 0], [0, 1], [1, 1], [1, 0]])
        self.assertEqual(poly.perimeter(), 4)
        self.assertEqual(poly.area(), 1)

    def _assert_simple(self, poly, expected):
        points = poly.points
        self.assertEqual(sorted(points), sorted(expected))

        def orient(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        def on_segment(a, b, p):
            return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and
                    min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))

        def intersects(a, b, c, d):
            o1 = orient(a, b, c)
            o2 = orient(a, b, d)
            o3 = orient(c, d, a)
            o4 = orient(c, d, b)
            if ((o1 > 0) != (o2 > 0)) and ((o3 > 0) != (o4 > 0)) and \
                    o1 != 0 and o2 != 0 and o3 != 0 and o4 != 0:
                return True
            return ((o1 == 0 and on_segment(a, b, c)) or
                    (o2 == 0 and on_segment(a, b, d)) or
                    (o3 == 0 and on_segment(c, d, a)) or
                    (o4 == 0 and on_segment(c, d, b)))

        for i in range(0, len(points)):
            for j in range(i + 2, len(points)):
                if j == len(points) - 1 and i == 0:
                    continue
                a = points[i]
                b = points[(i + 1) % len(points)]
                c = points[j]
                d = points[(j + 1) % len(points)]
                self.assertFalse(intersects(a, b, c, d))

    def test_simple_polygon(self):
        points = Vector.random(300, [1000, 1000], 2)
        self._assert_simple(Polygon.simple_polygon(points), points)

    def test_simple_polygon_with_collinear_points(self):
        random.seed(0)
        points = [(0, 0), (1, 0), (2, 0), (0, 1)]
        self._assert_simple(Polygon.simple_polygon(points), points)

    def test_simple_polygon_collinear_prefix(self):
        random.seed(1)
        points = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1)]
        self._assert_simple(Polygon.simple_polygon(points), points)

    def test_simple_polygon_large_coordinates(self):
        random.seed(1)
        m = 10 ** 18
        points = [(m, m), (m + 1, m), (m + 1, m + 1), (m, m + 1)]
        self._assert_simple(Polygon.simple_polygon(points), points)

    def test_simple_polygon_rejects_collinear_points(self):
        with self.assertRaises(ValueError):
            Polygon.simple_polygon([(0, 0), (1, 0), (2, 0), (3, 0)])
