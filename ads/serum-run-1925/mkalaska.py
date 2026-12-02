"""Alaska map data for the serum-run video, from Natural Earth (public domain) via world-atlas 50m."""
import json, math, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src)); sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
arcs = []
for a in d['arcs']:
    x = y = 0; pts = []
    for dx, dy in a: x += dx; y += dy; pts.append((x*sx+tx, y*sy+ty))
    arcs.append(pts)
LON0, LON1, LAT0, LAT1 = -172, -138, 57.5, 71.5
my = lambda lat: math.log(math.tan(math.pi/4 + math.radians(lat)/2))
# map units: x 0..1 across, y up from 0, Mercator
def P(lon, lat): return (round((lon-LON0)/(LON1-LON0), 4), round((my(lat)-my(LAT0))/math.radians(LON1-LON0), 4))
def ring(idx):
    pts = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts += a[1:] if pts else a
    return pts
polys = []
for g in d['objects']['countries']['geometries']:
    name = g['properties']['name']
    if name not in ('United States of America','Canada','Russia'): continue
    ps = [g['arcs']] if g['type']=='Polygon' else g['arcs']
    for poly in ps:
        r = ring(poly[0]); lons = [p[0] for p in r]; lats = [p[1] for p in r]
        if max(lons) < LON0-8 or min(lons) > LON1+8 or max(lats) < LAT0-3 or min(lats) > LAT1+3: continue
        if any(abs(lons[i+1]-lons[i]) > 180 for i in range(len(lons)-1)): continue
        xy = [P(*p) for p in r]; keep = [xy[0]]
        for q in xy[1:]:
            if math.hypot(q[0]-keep[-1][0], q[1]-keep[-1][1]) > .003: keep.append(q)
        if len(keep) >= 4: polys.append({'ak': name=='United States of America', 'p': keep})
pts = {k: P(lo, la) for k,(la,lo) in {
 'anchorage':(61.22,-149.90),'nenana':(64.56,-149.09),'tanana':(65.17,-152.08),'ruby':(64.74,-155.49),'nulato':(64.72,-158.10),
 'kaltag':(64.33,-158.72),'unalakleet':(63.87,-160.79),'shaktoolik':(64.36,-161.15),'golovin':(64.54,-163.03),'bluff':(64.43,-163.75),'nome':(64.50,-165.41),
 'fairbanks':(64.84,-147.72)}.items()}
js = '// Alaska from Natural Earth (public domain), world-atlas 50m, Mercator lon -172..-138, lat 57.5..71.5; made by mkalaska.py\nconst AK = ' + json.dumps({'polys':polys,'pts':pts,'h':P(LON1,LAT1)[1]}) + ';\n'
open(out,'w').write(js); print(len(js), 'bytes', len(polys), 'polys')
