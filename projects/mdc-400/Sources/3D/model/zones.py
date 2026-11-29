# -*- coding: utf-8 -*-
"""Service zones of the UPS, SBB and boards, door swing zones D1–D4, escape routes; overlap check.
Geometry: mc_model (run folder). Used by the layout sheet and the 3D scene.
Zone sources: Galaxy VL data sheet 990-91377K, p.64 (front 1 000, rear 200, top 500 mm);
the UPS stands 500 mm from the wall; boards: PUE RK cl.1266 1) passage at least 0.8 m, adopted 1.0 m.
Run the check: python3 zones.py (in the folder with mc_model.py)."""
from math import pi, cos, sin, hypot
import mc_model as M
E={e['id']:e for e in M.EQ}
SVC=[]
for u in ('UPS-A','UPS-B'):
    e=E[u]; SVC.append((u,'front 1 000 mm',e['x'],e['y']+e['h'],e['x']+e['w'],e['y']+e['h']+1.0))
    SVC.append((u,'rear 500 mm (data sheet: at least 200)',e['x'],M.TW,e['x']+e['w'],e['y']))
for b in ('SBB-A','SBB-B'):
    e=E[b]; SVC.append((b,'front 1 000 mm',e['x'],e['y']+e['h'],e['x']+e['w'],e['y']+e['h']+1.0))
_r=[E[b] for b in ('MDB-1','DB-A','ACDB-1','AUX','MDB-2','DB-B','ACDB-2')]
SVC.append(('MDB, DB, ACDB, AUX','front 1 000 mm',min(e['x'] for e in _r),_r[0]['y']-1.0,max(e['x']+e['w'] for e in _r),_r[0]['y']))
# door swing zones: the same hinges and directions as on the layout plan
DSEC=[]
for (mk,o,x,y,w,h,ft,note) in M.DOORS:
    if o=='h': DSEC.append((mk,x,y+0.1,w,-pi/2,0.0))
    else: DSEC.append((mk,x+0.05,y,w,pi,pi/2))
def in_sector(p,s):
    mk,hx,hy,r,a0,a1=s; dx,dy=p[0]-hx,p[1]-hy; d=hypot(dx,dy)
    if d>r or d<1e-9: return False
    from math import atan2
    a=atan2(dy,dx); lo,hi=min(a0,a1),max(a0,a1)
    return lo-1e-9<=a<=hi+1e-9 or lo-1e-9<=a+2*pi<=hi+1e-9 or lo-1e-9<=a-2*pi<=hi+1e-9
def sector_poly(s,n=12):
    mk,hx,hy,r,a0,a1=s
    return [(hx,hy)]+[(hx+r*cos(a0+(a1-a0)*i/n),hy+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
# escape routes (to exit D1), polylines through: the hall (row B and row A), the switchroom, the battery room
EVAC=[('from the data hall, cold aisle of row A',[(11.9,10.6),(0.9,10.6),(0.9,5.3),(1.3,5.3)]),
      ('from the data hall, cold aisle of row B',[(11.9,5.3),(1.3,5.3),(1.3,4.9),(1.3,0.0),(1.3,-1.0)]),
      ('from the switchroom',[(8.9,2.9),(2.4,2.9),(2.4,1.5),(1.3,1.5)]),
      ('from the battery room',[(12.0,3.1),(8.9,3.1),(8.9,2.9)])]
LOW=('rack','rack800','inrow','filler','ups','board','weak','zip','bat','gas')   # floor-standing; splits, GE2, MEB on the wall or under the ceiling
OBS=[(e['id'],e['x'],e['y'],e['x']+e['w'],e['y']+e['h']) for e in M.EQ if e['t'] in LOW]
def in_rect(p,r,eps=1e-9): return r[1]+eps<p[0]<r[3]-eps and r[2]+eps<p[1]<r[4]-eps
def area_overlap_rect_sector(r,s,st=0.01):
    n=0; x=r[1]+st/2
    while x<r[3]:
        y=r[2]+st/2
        while y<r[4]:
            if in_sector((x,y),s): n+=1
            y+=st
        x+=st
    return n*st*st
def free(p):
    """The point is free: inside a room or a door opening and not in floor-standing equipment."""
    inroom=any(x0<=p[0]<=x1 and y0<=p[1]<=y1 for (_,_,x0,y0,x1,y1) in M.ROOMS)
    indoor=False
    for (mk,o,x,y,w,h,ft,note) in M.DOORS:
        if o=='h' and x<=p[0]<=x+w and y-0.01<=p[1]<=y+0.21: indoor=True
        if o=='v' and x-0.01<=p[0]<=x+0.11 and y<=p[1]<=y+w: indoor=True
    return (inroom or indoor) and not any(in_rect(p,r) for r in OBS)
def width_at(p,d):
    nx,ny=-d[1],d[0]; w=0.0
    for sg in (1,-1):
        t=0.0
        while t<3.0 and free((p[0]+sg*nx*(t+0.005),p[1]+sg*ny*(t+0.005))): t+=0.005
        w+=t
    return w
def check(verbose=True):
    F=[]
    for r in OBS:
        for z in SVC:
            ov=max(0,min(r[3],z[4])-max(r[1],z[2]))*max(0,min(r[4],z[5])-max(r[2],z[3]))
            if ov>1e-6: F.append(('service zone – equipment',z[0]+' '+z[1],r[0],round(ov,3)))
        for s in DSEC:
            a=area_overlap_rect_sector(r,s)
            if a>1e-4: F.append(('door swing – equipment',s[0],r[0],round(a,3)))
    DZ=[]
    for z in SVC:
        for s in DSEC:
            a=area_overlap_rect_sector(('',z[2],z[3],z[4],z[5]),s)
            if a>1e-4: DZ.append((s[0],z[0]+' '+z[1],round(a,2)))
    EV=[]
    for nm,pts in EVAC:
        wmin=9; at=None; bad=0
        for a,b in zip(pts,pts[1:]):
            L=hypot(b[0]-a[0],b[1]-a[1]); d=((b[0]-a[0])/L,(b[1]-a[1])/L); k=0
            while k*0.05<=L:
                p=(a[0]+d[0]*k*0.05,a[1]+d[1]*k*0.05); k+=1
                if p[1]<0: continue
                if not free(p): bad+=1; continue
                w=width_at(p,d)
                if w<wmin: wmin,at=w,p
        EV.append((nm,bad,round(wmin,2),(round(at[0],2),round(at[1],2)) if at else None))
        if bad: F.append(('escape route – equipment or wall',nm,bad,''))
    if verbose:
        print('Overlaps (must be 0):',len(F)); [print(' ',f) for f in F]
        print('Door swings within service zones:'); [print(' ',d) for d in DZ]
        print('Escape routes: points in an obstacle, least clear width, m, where:'); [print(' ',e) for e in EV]
    return F,DZ,EV
if __name__=='__main__': check()
