from __future__ import absolute_import
from functools import cmp_to_key
from .utils import *
from .consts import *
import random
import math


class Polygon:

    def __init__(self, points=[]):
        if not list_like(points):
            raise Exception("polygon must be constructed by a list of points")
        self.points = points

    def __str__(self):
        buf = []
        for point in self.points:
            buf.append(str(point[0]) + " " + str(point[1]))
        return '\n'.join(buf)

    def perimeter(self):
        ans = 0
        for i in range(0, len(self.points)):
            a = self.points[i]
            b = self.points[(i + 1) % len(self.points)]
            ans = ans + math.sqrt((a[0] - b[0]) * (a[0] - b[0]) +
                                  (a[1] - b[1]) * (a[1] - b[1]))
        return ans

    def area(self):
        ans = 0
        for i in range(0, len(self.points)):
            a = self.points[i]
            b = self.points[(i + 1) % len(self.points)]
            ans = ans + a[0] * b[1] - a[1] * b[0]
        if ans < 0:
            ans = -ans
        ans = ans / 2.0
        return ans

    #generate a convex hull with n points
    #it's possible to have even edges
    @staticmethod
    def convex_hull(n, **kwargs):
        # fx, fy are functions which map [0,1] to int or float
        fx = kwargs.get("fx", lambda x: x)
        fy = kwargs.get("fy", lambda x: x)
        strict = kwargs.get("strict", False)
        sz = n * 2
        result = []
        while len(result) < n:
            points = []
            # about 10 points will be randomized
            randomize_prob = int(sz / 10) + 1
            if randomize_prob < 10:
                randomize_prob = 10
            for i in range(0, sz):
                angle = random.uniform(0, 2 * PI)
                x = 0.5 + math.cos(angle) * 0.48
                y = 0.5 + math.sin(angle) * 0.48
                if random.randint(0, randomize_prob) == 0:
                    x = x + random.uniform(-0.005, 0.005)
                    y = y + random.uniform(-0.005, 0.005)
                points.append([fx(x), fy(y)])
            # compute convex hull for points and store in rst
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
                    tmp = (a[0] - o[0]) * (b[1] - o[1]) - \
                            (a[1] - o[1]) * (b[0] - o[0])
                    if tmp > 0 or (tmp == 0 and not strict):
                        break
                    st.pop()
                st.append(points[i])
            g = len(st) + 1
            for i in range(0, len(points) - 1)[::-1]:
                while len(st) >= g:
                    a = st[len(st) - 1]
                    b = points[i]
                    o = st[len(st) - 2]
                    tmp = (a[0] - o[0]) * (b[1] - o[1]) - \
                            (a[1] - o[1]) * (b[0] - o[0])
                    if tmp > 0 or (tmp == 0 and not strict):
                        break
                    st.pop()
                st.append(points[i])
            st.pop()
            result = st
            sz = int(sz * 1.7) + 3  # if failed, increase size and try again
        ids = [i for i in range(0, len(result))]
        random.shuffle(ids)
        ids = ids[0:n]
        ids = sorted(ids)
        output = [result[ids[i]] for i in range(0, n)]
        poly = Polygon(output)
        return poly

    # find a path from points[0] to points[1] and cross all points in [points]
    @staticmethod
    def __conquer(points):
        if len(points) <= 2:
            return points
        if len(points) == 3:
            (points[1], points[2]) = (points[2], points[1])
            return points
        divide_id = random.randint(2, len(points) - 1)
        divide_point1 = points[divide_id]
        divide_k = random.uniform(0.01, 0.99)
        divide_point2 = [
            divide_k * (points[1][0] - points[0][0]) + points[0][0],
            divide_k * (points[1][1] - points[0][1]) + points[0][1]
        ]
        # path: points[0]->points[divide]->points[1]
        # dividing line in the form Ax+By+C=0
        divide_line = [
            divide_point2[1] - divide_point1[1],
            divide_point1[0] - divide_point2[0],
            -divide_point1[0] * divide_point2[1] +
            divide_point1[1] * divide_point2[0]
        ]
        p0 = (divide_line[0] * points[0][0] + divide_line[1] * points[0][1] +
              divide_line[2] >= 0)
        p1 = (divide_line[0] * points[1][0] + divide_line[1] * points[1][1] +
              divide_line[2] >= 0)
        if p0 == p1:  # the divide point isn't good enough...
            return Polygon.__conquer(points)
        s = [[], []]
        s[p0].append(points[0])
        s[p0].append(divide_point1)
        s[not p0].append(divide_point1)
        s[not p0].append(points[1])
        for i in range(2, len(points)):
            if i == divide_id:
                continue
            pt = (divide_line[0] * points[i][0] +
                  divide_line[1] * points[i][1] + divide_line[2] >= 0)
            s[pt].append(points[i])
        pa = Polygon.__conquer(s[p0])
        pb = Polygon.__conquer(s[not p0])
        pb.pop(0)
        return pa + pb

    # generate simple polygon from given points (int[2] or float[2])
    # O(nlogn)
    @staticmethod
    def simple_polygon(points):
        if not list_like(points):
            raise Exception("source point is not a list")
        if len(points) <= 3:
            return Polygon(points)

        # Sort by angle around the centroid. Work with coordinates scaled by
        # n so integer points keep exact comparisons even at large magnitudes.
        n = len(points)
        center_x = sum(point[0] for point in points)
        center_y = sum(point[1] for point in points)

        def relative(point):
            return (point[0] * n - center_x, point[1] * n - center_y)

        def half(vector):
            x, y = vector
            return 0 if y > 0 or (y == 0 and x > 0) else 1

        def compare(a, b):
            va = relative(a)
            vb = relative(b)
            if va == (0, 0) or vb == (0, 0):
                if va == vb:
                    return 0
                return -1 if va == (0, 0) else 1
            ha = half(va)
            hb = half(vb)
            if ha != hb:
                return -1 if ha < hb else 1
            cross = va[0] * vb[1] - va[1] * vb[0]
            if cross != 0:
                return -1 if cross > 0 else 1
            da = va[0] * va[0] + va[1] * va[1]
            db = vb[0] * vb[0] + vb[1] * vb[1]
            if da < db:
                return -1
            if da > db:
                return 1
            return 0

        ordered = sorted(points, key=cmp_to_key(compare))
        vectors = [relative(point) for point in ordered]
        base = next((vector for vector in vectors if vector != (0, 0)), None)
        if base is None or all(
                base[0] * vector[1] - base[1] * vector[0] == 0
                for vector in vectors):
            raise ValueError(
                "simple_polygon requires points that are not all collinear")
        return Polygon(ordered)
