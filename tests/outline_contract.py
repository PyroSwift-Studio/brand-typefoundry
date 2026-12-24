"""Sample quadratic boundaries of a built static font; detect crossed/touching rings.

Each quadratic span is subdivided at 16 equal parameters. This is a
sampling check, not a proof of exact Bezier intersection freedom.
"""
from fontTools.pens.basePen import BasePen


class SamplePen(BasePen):
    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.rings = []

    def _moveTo(self, p):
        self.rings.append([p])

    def _lineTo(self, p):
        self.rings[-1].append(p)

    def _qCurveToOne(self, c, p):
        a = self.rings[-1][-1]
        for i in range(1, 17):
            t = i / 16
            self._lineTo(tuple((1-t)**2*x + 2*t*(1-t)*y + t*t*z for x,y,z in zip(a,c,p)))

    def _closePath(self):
        ring = self.rings[-1]
        if ring[-1] == ring[0]:
            ring.pop()

    def _endPath(self):
        raise ValueError("open contour")


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def edges(ring):
    return list(zip(ring, ring[1:] + ring[:1]))


def touches(a,b,c,d):
    if (max(a[0],b[0]) < min(c[0],d[0]) or max(c[0],d[0]) < min(a[0],b[0]) or
        max(a[1],b[1]) < min(c[1],d[1]) or max(c[1],d[1]) < min(a[1],b[1])):
        return False
    return cross(a,b,c)*cross(a,b,d) <= 0 and cross(c,d,a)*cross(c,d,b) <= 0


def contains(ring,p):
    x,y = p
    return sum((a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
               for a,b in edges(ring)) % 2


def outline_errors(font, name):
    glyphset = font.getGlyphSet()
    pen = SamplePen(glyphset)
    glyphset[name].draw(pen)
    rings = pen.rings
    for i,ring in enumerate(rings):
        if len(ring)<3 or len(set(ring)) != len(ring):
            yield f"{name}: degenerate or repeated contour vertex"
            continue
        es = edges(ring)
        for j,(a,b) in enumerate(es):
            for k,(c,d) in enumerate(es[j+2:],j+2):
                if j==0 and k==len(es)-1:
                    continue
                if touches(a,b,c,d):
                    yield f"{name}: self-touching or crossing contour"
                    break
        for other in rings[i+1:]:
            if any(touches(a,b,c,d) for a,b in es for c,d in edges(other)):
                yield f"{name}: crossing or touching contours"
        depth = sum(contains(other,ring[0]) for other in rings if other is not ring)
        area = sum(a[0]*b[1]-a[1]*b[0] for a,b in es)
        if not area or (area>0) != bool(depth%2):
            yield f"{name}: winding inconsistent with nesting"
