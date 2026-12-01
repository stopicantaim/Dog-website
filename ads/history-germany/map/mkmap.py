"""Turn Natural Earth (public domain) country outlines into small SVG paths for the map scene."""
import json, math, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src)); sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
arcs = []
for a in d['arcs']:
    x = y = 0; pts = []
    for dx, dy in a: x += dx; y += dy; pts.append((x*sx+tx, y*sy+ty))
    arcs.append(pts)
# Mercator, fitted into the map panel (x 20..980, y 120..920) for lon -108..32, lat 12..68
LON0, LON1, LAT0, LAT1 = -108, 32, 12, 68
my = lambda lat: math.log(math.tan(math.pi/4 + math.radians(lat)/2))
W, H, X0, Y0 = 960, 800, 20, 120
k = min(W/math.radians(LON1-LON0), H/(my(LAT1)-my(LAT0)))
cx = X0 + (W - k*math.radians(LON1-LON0))/2; cy = Y0 + (H - k*(my(LAT1)-my(LAT0)))/2
def P(lon, lat):
    lat = max(-85, min(85, lat))
    return (cx + k*math.radians(lon-LON0), cy + k*(my(LAT1)-my(lat)))
def ring(idx):
    pts = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts += a[1:] if pts else a
    return pts
def path(geom):
    polys = [geom['arcs']] if geom['type'] == 'Polygon' else geom['arcs'] if geom['type'] == 'MultiPolygon' else []
    s = []
    for poly in polys:
        for r in poly:
            ll = ring(r)
            lons = [p[0] for p in ll]; lats = [p[1] for p in ll]
            if any(abs(lons[i+1]-lons[i]) > 180 for i in range(len(lons)-1)): continue   # wraps round the globe
            if max(lons) < LON0-5 or min(lons) > LON1+5 or max(lats) < LAT0-5 or min(lats) > LAT1+5: continue
            xy = [P(*p) for p in ll]; keep = [xy[0]]
            for q in xy[1:]:
                if math.hypot(q[0]-keep[-1][0], q[1]-keep[-1][1]) > 2.4: keep.append(q)
            if len(keep) < 4: continue
            s.append('M' + 'L'.join('%.0f,%.0f' % q for q in keep) + 'Z')
    return ''.join(s)
hi = {'Germany': '#c98a5a', 'United States of America': '#cfae7a'}
parts = []
for g in d['objects']['countries']['geometries']:
    pth = path(g)
    if pth: parts.append((g['properties']['name'], pth))
body = ''.join('<path d="%s" fill="%s"/>' % (p, hi.get(n, '#d8c08e')) for n, p in parts)
ham, ny, de, us, atl = P(9.99, 53.55), P(-74.0, 40.7), P(10.4, 51.0), P(-98, 38.5), P(-42, 33)
js = ('// Natural Earth country outlines (public domain), Mercator, lon -108..32, lat 12..68, made by mkmap.py\n'
      'const MAP = {land: %s, hamburg: [%.0f,%.0f], newyork: [%.0f,%.0f], germany: [%.0f,%.0f], usa: [%.0f,%.0f], atlantic: [%.0f,%.0f]};\n'
      % (json.dumps(body), *ham, *ny, *de, *us, *atl))
open(out, 'w').write(js); print(len(js), 'bytes', 'hamburg', ham, 'ny', ny, 'de', de)
