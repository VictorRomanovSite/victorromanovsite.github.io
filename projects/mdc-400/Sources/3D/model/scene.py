# 3D scene of the MDC-400 for the interactive viewer (three.js): writes scene.json with all objects of the five modules,
# the site objects of the project (m=0) and the Customer's scope (cust). Geometry: mc_model.py; service zones: zones.py.
# Usage: python3 scene.py scene.json
# -*- coding: utf-8 -*-
# Module axes: x along 0…12.72; y across 0…2.5 within its module; z up from the bottom of the corner fitting. Site: y from the south side of the MDC, 0…12.5.
# Heights of equipment without a data sheet are nominal. Site, foundation, incomers: Book MDC-400-TI.
import json, sys, mc_model as M
L,B,HM,NM,W=M.L,M.BM,M.H_MOD,M.NM,M.W
ZF=M.H_FLOOR; ZT=ZF+M.HF; ZC=ZT+M.H; TW=M.TW
FW,FL,FH=0.178,0.162,0.118
pos40=(L-12.192)/2
HT={'ups':1.970,'board':2.0,'weak':2.0,'zip':2.0,'bat':2.0,'gas':1.5,'vent':0.6,'split':0.3,'gzsh':0.4}
MODS={1:'M1: airlock vestibule, switchroom (part), battery room (part: cabinets BAT-A1, A2; GFES modules G7, G8), FACP group; 18.4 t during transport',
      2:'M2: switchroom (part), MDB, distribution boards, battery room (part: cabinets BAT-B1, B2); GFES modules G5, G6, G9, G10; 19.9 t',
      3:'M3: data hall, row B: 10 racks, 7 air conditioners (with AC14); 16.4 t',
      4:'M4: data hall, row A: 10 racks, 7 air conditioners, hot aisle; 16.8 t',
      5:'M5: data hall, GFES modules G1–G4, supply air unit S1, gas exhaust fan GE1; 13.6 t'}
O=[]
OPEN={1:('n',),2:('s',),3:('s','n'),4:('s','n'),5:('s',)}   # open long sides of the modules (no wall)
def add(m,**k): k['m']=m; O.append(k)
def cut_xy(b,holes):
    """Box b minus plan openings (x0, y0, x1, y1): list of boxes."""
    out=[list(b)]
    for (hx0,hy0,hx1,hy1) in holes:
        nxt=[]
        for (x0,y0,z0,x1,y1,z1) in out:
            if hx1<=x0 or hx0>=x1 or hy1<=y0 or hy0>=y1: nxt.append([x0,y0,z0,x1,y1,z1]); continue
            if hx0>x0: nxt.append([x0,y0,z0,hx0,y1,z1])
            if hx1<x1: nxt.append([hx1,y0,z0,x1,y1,z1])
            a,c=max(x0,hx0),min(x1,hx1)
            if hy0>y0: nxt.append([a,y0,z0,c,hy0,z1])
            if hy1<y1: nxt.append([a,hy1,z0,c,y1,z1])
        out=nxt
    return out
def cut_wall(x0,y0,x1,y1,z0,z1,holes):
    """Wall minus openings (x0, y0, x1, y1, bottom, top) through the full thickness; openings may overlap along the wall
    (tray PT-DB penetration above door D4): split at opening edges, in each interval keep the pieces outside the openings by height,
    merge neighbouring intervals with the same pieces."""
    ax=(x1-x0)>=(y1-y0); out=[]; c0=x0 if ax else y0; e=x1 if ax else y1
    hs=[h for h in holes if (h[0]<x1 and h[2]>x0 and h[1]<y1 and h[3]>y0)]
    span=lambda h:(max(h[0],c0),min(h[2],e)) if ax else (max(h[1],c0),min(h[3],e))
    cuts=sorted(set([c0,e]+[v for h in hs for v in span(h)]))
    mk=lambda a,b_,za,zb: out.append([a,y0,za,b_,y1,zb] if ax else [x0,a,za,x1,b_,zb])
    runs=[]
    for a,b_ in zip(cuts,cuts[1:]):
        zs=sorted((h[4],h[5]) for h in hs if span(h)[0]<=a+1e-12 and span(h)[1]>=b_-1e-12)
        pcs=[]; z=z0
        for za,zb in zs:
            if za>z: pcs.append((z,za))
            z=max(z,zb)
        if z<z1: pcs.append((z,z1))
        if runs and runs[-1][2]==pcs and runs[-1][1]==a: runs[-1][1]=b_
        else: runs.append([a,b_,pcs])
    for a,b_,pcs in runs:
        for za,zb in pcs: mk(a,b_,za,zb)
    return out
def seg(m,y0,y1):  # intersection of segment y (MDC coordinates) with module m, in module coordinates
    a,b=max(y0,(m-1)*B),min(y1,m*B)
    return (a-(m-1)*B,b-(m-1)*B) if b>a+1e-9 else None
for m in range(1,NM+1):
    for y0,y1 in ((0,0.065),(B-0.065,B)):
        add(m,k='steel',layer='frame',lab='Lower longitudinal beam, channel 16P',b=[0,y0,0,L,y1,0.16])
        add(m,k='steel',layer='frame',lab='Upper longitudinal beam, channel 16P',b=[0,y0,HM-0.16,L,y1,HM])
    for x0,x1 in ((0,0.16),(L-0.16,L)):
        add(m,k='steel',layer='frame',lab='End beam, channel 16P',b=[x0,0,0,x1,B,0.16])
        add(m,k='steel',layer='frame',lab='End beam, channel 16P',b=[x0,0,HM-0.16,x1,B,HM])
    for y,sd in ((0,'s'),(B-0.15,'n')):
        for x in ((0.0,L-0.15) if sd in OPEN[m] else (0.0,L/4,L/2,3*L/4,L-0.15)):   # on an open side only the corner posts in the end walls
            add(m,k='steel',layer='frame',lab='Frame post, tube 150 × 150 × 6 (mass calculation assumption)',b=[x,y,0.16,x+0.15,y+0.15,HM-0.16])
    for x in (0,pos40,L-pos40-FW,L-FW):
        for y in (0,B-FL):
            for z in (0,HM-FH):
                add(m,k='fitting',layer='frame',lab=('ISO 1161 corner' if x in (0,L-FW) else 'Intermediate (40-foot position) ISO 1161')+' fitting, 178 × 162 × 118 mm',b=[x,y,z,x+FW,y+FL,z+FH])
    add(m,k='floorbase',layer='floor',lab='Module floor: sheathing 2 mm, cross members 16P with basalt 150 mm, deck 4 mm; total 181 mm',b=[0.16,0.065,0.02,L-0.16,B-0.065,ZF])
    HO=[(f[2],f[3]-(m-1)*B,f[4],f[5]-(m-1)*B) for f in M.FRAMES if f[0].startswith('IC') and (m-1)*B<f[3]<m*B]   # raised floor openings under the UPS
    for bb in cut_xy([0.16,0.0,ZT-M.PANEL,L-0.16,B,ZT],HO): add(m,k='rf',layer='raised',lab='Raised floor 200 mm: panels 600 × 600 NORTEC power 38.5 mm on pedestals',b=bb)
    for bb in cut_xy([0.16,0.0,ZF,L-0.16,B,ZT-M.PANEL],HO): add(m,k='pedestals',layer='raised',lab='Raised floor pedestals',b=bb)
    add(m,k='ceiling',layer='roof',lab='Ceiling: panel 1.6 mm; level 2 400 mm above the finished floor',b=[0.16,0,ZC,L-0.16,B,ZC+0.02])
    add(m,k='roof',layer='roof',lab='Roof: insulation 150 mm, roofing 2 mm; from the ceiling to the fitting top 214.6 mm',b=[0.16,0.065,ZC+0.02,L-0.16,B-0.065,HM-0.004])
    for x0,x1 in ((0,TW),(L-TW,L)):
        add(m,k='wall',layer='walls',lab='End wall: steel 2 mm, basalt 150 mm, panel; 160 mm',b=[x0,0,ZF,x1,B,ZC])
    add(m,k='mod',layer='labels',lab=MODS[m],b=[L/2,B/2,HM+0.35,L/2,B/2,HM+0.35])
def tray_parts(name,z,a,b):
    """Parts of a tray segment (start, end, bottom level at start, level at end or None): step over DB-A, DB-B (M.STEP), fibre at node T (M.DIP_SEG) and inclined S-offsets."""
    hor=abs(a[1]-b[1])<1e-9; lo,hi=sorted((a[0],b[0]) if hor else (a[1],b[1])); ov=[]
    for (nm,xs,y0,y1,zz) in M.STEP:
        if nm==name and not hor and abs(a[0]-xs)<1e-6: ov.append((y0,y1,zz,None))
    for (nm,ax,u0,u1,zz,tr) in M.DIP_SEG:
        if nm!=name or (ax=='x')!=hor: continue
        if tr==() and not (abs(lo-u0)<1e-6 and abs(hi-u1)<1e-6): continue
        ov.append((u0,u1,zz,None))
        for t in ((tr if isinstance(tr[0],tuple) else (tr,)) if tr else ()): ov.append((t[0],t[1],z,zz) if t[1]<=u0+1e-9 else (t[0],t[1],zz,z))
    cuts=sorted(set([lo,hi]+[min(max(v,lo),hi) for o in ov for v in o[:2]]))
    out=[]
    for c0,c1 in zip(cuts,cuts[1:]):
        if c1-c0<1e-6: continue
        zc=z; ze=None; mid=(c0+c1)/2
        for (u0,u1,za,zb) in ov:
            if u0-1e-9<=mid<=u1+1e-9: zc,ze=za,zb
        out.append((c0,c1,zc,ze))
    return hor,out
def tray_holes(x,y,w,h):
    """Tray penetrations through a wall (x, y, w, h): boxes (x0, y0, x1, y1, bottom, top) with a 30 mm clearance; penetrations overlapping along the wall are merged."""
    hz=w>=h; out=[]
    for name,sysn,z,wd,pts in M.TRAYS:
        th=M.TRAY_H[M.tray_kind(name)]; hw=wd/2000+0.03
        for a,b in zip(pts,pts[1:]):
            hor,parts=tray_parts(name,z,a,b)
            for (c0,c1,zc,ze) in parts:
                z0_=ZT+min(zc,ze if ze is not None else zc)-0.03; z1_=ZT+max(zc,ze if ze is not None else zc)+th+0.03
                if hz and not hor and x<a[0]<x+w and c0<y+h and c1>y: out.append([a[0]-hw,y,a[0]+hw,y+h,z0_,z1_,name])
                if (not hz) and hor and y<a[1]<y+h and c0<x+w and c1>x: out.append([x,a[1]-hw,x+w,a[1]+hw,z0_,z1_,name])
    out.sort(key=lambda r:r[0] if hz else r[1]); mg=[]
    for r in out:
        k0,k1=(0,2) if hz else (1,3)
        if mg and r[k0]<mg[-1][k1]:
            q=mg[-1]; q[k1]=max(q[k1],r[k1]); q[4]=min(q[4],r[4]); q[5]=max(q[5],r[5]); q[6]+=', '+r[6]
        else: mg.append(list(r))
    return mg
NH=[0]; TH=[]
# walls and partitions from the model (external long walls and room partitions)
for (x,y,w,h) in M.WALLS:
    if w>=L-1e-6 or h>=W-1e-6:
        if w>=L-1e-6 and abs(y)<1e-9: lab='South external wall: steel 2 mm, basalt 150 mm, panel; 160 mm'
        elif w>=L-1e-6 and y>1: lab='North external wall: steel 2 mm, basalt 150 mm, panel; 160 mm'
        else: continue                                    # end walls are given per module above
    else: lab='Room partition'
    z0w=ZT if lab.startswith('Room partition') else ZF
    HD=[]
    for (i,o,dx,dy,dw,dh,_,_) in M.DOORS:   # door opening only in the wall where the door stands
        if o=='h' and w>=h and y-0.05<=dy<=y+h+0.05 and x-1e-6<=dx and dx+dw<=x+w+1e-6: HD.append((dx,y,dx+dw,y+h,ZT,ZT+dh)); NH[0]+=1
        if o=='v' and h>w and x-0.05<=dx<=x+w+0.05 and y-1e-6<=dy and dy+dw<=y+h+1e-6: HD.append((x,dy,x+w,dy+dw,ZT,ZT+dh)); NH[0]+=1
    for t_ in tray_holes(x,y,w,h): HD.append(tuple(t_[:6])); TH.append((lab,[round(v,3) for v in t_[:6]],t_[6]))
    for (px0,py0,pz0,px1,py1,pz1) in cut_wall(x,y,x+w,y+h,z0w,ZC,HD):
        for m in range(1,NM+1):
            s=seg(m,py0,py1)
            if s: add(m,k='part' if lab.startswith('Room partition') else 'wall',layer='walls',lab=lab,b=[px0,s[0],pz0,px1,s[1],pz1])
# doors
DL={'D1':'Door D1, street – airlock vestibule: outward-opening, double-leaf, insulated, anti-jemmy (ToR cl.8.5)','D2':'Door D2, airlock vestibule – data hall: without threshold (ToR cl.8.5)',
    'D3':'Door D3, airlock vestibule – switchroom','D4':'Door D4, switchroom – battery room'}
for (i,o,x,y,w,h,_,_) in M.DOORS:
    if o=='h':   # leaf in the opening at the outer face (D1 — street, D2 — vestibule)
        m=int((y+0.01)//B)+1; yl=y-(m-1)*B
        add(m,k='door',layer='walls',lab=DL[i],b=[x,yl,ZT,x+w,yl+0.04,ZT+h])
    else:        # leaf in the opening on the partition axis
        for m in range(1,NM+1):
            s=seg(m,y,y+w)
            if s: add(m,k='door',layer='walls',lab=DL[i],b=[x+0.03,s[0],ZT,x+0.07,s[1],ZT+h])
# transport closures: only the open long sides (no wall)
for m,sides in OPEN.items():
    for sd in sides:
        y0,y1=((-0.01,0.0) if sd=='s' else (B,B+0.01))
        add(m,k='closure',layer='closure',lab='Transport closure of the open side of the module: removed during assembly on site',b=[0.16,y0,0.16,L-0.16,y1,HM-0.16])
# equipment
INFO={'rack':'Rack {id}: APC NetShelter SX AR3300B2, 600 × 1 200 × 1 991 mm, 42U; two PDUs AP8886',
      'rack800':'Rack {id}: APC NetShelter SX AR3380B2, 800 × 1 200 × 1 991 mm, 42U; two PDU AP8886',
      'inrow':'Air conditioner {id}: Uniflair InRow RD ACRD602P, 600 × 1 070 × 1 991 mm','filler':'Row blanking panel',
      'ups':'UPS {id}: Schneider Electric Galaxy VL 450 kW (8+1 modules of 50 kW), 850 × 925 × 1 970 mm, on the module deck in a raised floor opening, top cable entry; above the UPS to the tray bottom 530 mm (data sheet: at least 500 mm)',
      'board':'Board {id}: 0.4 kV switchroom board, on a 100 mm plinth (devices: MDC-400-PS); height 2.0 m nominal',
      'weak':'{id} cabinet: low-voltage systems cabinet; height 2.0 m nominal','zip':'Spare parts cabinet; dimensions nominal',
      'bat':'Battery cabinet {id}: Ampace LFP 10S for Galaxy VL, 600 × 1 000 mm, 800 kg with modules (battery calculation); height 2.0 m nominal',
      'gas':'GFES module {id}: HFC-227ea (ToR cl.16); MPTKh example, GFES calculation; height nominal',
      'vent':'{id}: ventilation and gas removal after fire extinguishing (ventilation calculation); dimensions nominal',
      'split':'Room air conditioner {id}: indoor unit; dimensions nominal','gzsh':'Main earthing busbar MEB'}
SPEC={'MDB-1':'Board MDB-1: main distribution board, incomer 1 from the TS; incomer device MasterPacT MTZ1 16 H1, 1 600 A, setting 1 450 A, 42 kA',
      'MDB-2':'Board MDB-2: main distribution board, incomer 2 from the TS; incomer device MasterPacT MTZ1 16 H1, 1 600 A, setting 1 450 A, 42 kA',
      'PV':'PV: supply air unit; dimensions nominal','GE':'GE: gas removal after fire extinguishing; dimensions nominal'}
for e in M.EQ:
    t=e['t']; m=M.module_of(e['y'],e['y']+(1.07 if t=='inrow' else e['h']))
    if m is None: m=int(e['y']//B)+1
    y0=e['y']-(m-1)*B
    lab=SPEC.get(e['id'],INFO[t].format(id=e['id']))
    if t=='gas': lab=f"GFES module {e['id']} ({M.GAS_ROLE[e['id']]}): {M.GAS_TYPE[M.GAS_ROOM[e['id']]]}, HFC-227ea (ToR cl.16); example, GFES calculation; height nominal"
    if t in ('rack','rack800','inrow','filler'):
        d=1.07 if t=='inrow' else e['h']
        add(m,k=t,layer='cool' if t=='inrow' else 'racks',id=e['id'],lab=lab,b=[e['x'],y0,ZT,e['x']+e['w'],y0+d,ZT+M.H_RACK]); continue
    z=ZT; h=HT[t]
    if t=='ups': z=ZF   # the UPS stands on the module deck without a plinth
    if t in ('board','weak') and e['room']==2:
        add(m,k='plinth',layer='equip',lab='100 mm plinth under the boards (height calculation)',b=[e['x'],y0,ZT,e['x']+e['w'],y0+e['h'],ZT+M.PLINTH]); z=ZT+M.PLINTH
    if t=='split': z=ZC-0.55
    if t=='vent': z=ZC-0.9
    if t=='gzsh': z=ZT+0.4
    add(m,k=t,layer='equip',id=e['id'],lab=lab,b=[e['x'],y0,z,e['x']+e['w'],y0+e['h'],z+h])
# convector heater EK1 of the vestibule (model HEAT)
for e in M.HEAT:
    m=M.module_of(e['y'],e['y']+e['h']); y0=e['y']-(m-1)*B
    add(m,k='heat',layer='equip',id=e['id'],lab=f"Convector heater {e['id']}: {e['model']}, 450 × 426 × 100 mm, near the floor (bottom +0.10 m); {e['group']}; keeps the vestibule not below +10 °C",b=[e['x'],y0,ZT+e['z0'],e['x']+e['w'],y0+e['h'],ZT+e['z1']])
# hot aisle: roof and end doors
x0,x1=M.ROW_X; ya,yb=M.HOT
for m in range(1,NM+1):
    s=seg(m,ya,yb)
    if s:
        add(m,k='hot',layer='racks',lab='Hot aisle roof, level 2.0 m above the finished floor',b=[x0,s[0],ZT+M.H_ROOF-0.02,x1,s[1],ZT+M.H_ROOF])
        for xx in (x0-0.04,x1): add(m,k='hot',layer='racks',lab='Hot aisle door',b=[xx,s[0],ZT,xx+0.04,s[1],ZT+M.H_ROOF])
# trays per module
for name,sysn,z,w,pts in [(t[0],M.SYS_NAME[t[1]] if t[1].startswith('BAT') else t[1])+tuple(t[2:]) for t in M.TRAYS]:
    th=M.TRAY_H[M.tray_kind(name)]; hw=w/2000; sy=('power' if sysn.startswith('power') or sysn.startswith('BAT') else 'opt' if sysn.startswith('SCS fibre') else 'low')
    for a,b in zip(pts,pts[1:]):
        hor,parts=tray_parts(name,z,a,b)
        for (c0,c1,zc,ze) in parts:
            zz=ZT+zc; mesh='galvanised mesh' if sysn.startswith('UPS-') else 'galvanized wire mesh'; lab=f'Tray {name}: {sysn}, {mesh} {w} × {round(th*1000)} mm; bottom +{zc:.3f} m above the finished floor'
            for m in range(1,NM+1):
                if hor:
                    if not ((m-1)*B<=a[1]<=m*B): continue
                    yy=a[1]-(m-1)*B; box=[c0,yy-hw,zz,c1,yy+hw,zz+th]
                else:
                    s=seg(m,c0,c1)
                    if not s: continue
                    box=[a[0]-hw,s[0],zz,a[0]+hw,s[1],zz+th]
                if ze is None: add(m,k='tray',layer='trays',sys=sy,lab=lab,b=box)
                else: add(m,k='tray',layer='trays',sys=sy,lab=f'Tray {name}: {sysn}, '+('galvanized wire mesh' if name in ('OT-0','OT-1') else 'galvanised mesh')+f' {w} × {round(th*1000)} mm; '+('S-transition' if name in ('OT-0','OT-1') else 'S-offset')+f': bottom from +{zc:.3f} to +{ze:.3f} m',b=box,dz=[ZT+zc,ZT+ze])
                if hor: break

# lighting, “Exit” signs, CCTV cameras, FACP group and indication unit: MDC coordinates → module
def modl(y): return min(NM,max(1,int(y//B)+1))
for l in M.LIGHTS:
    x,y,z=l['x'],l['y'],l['z']; m=modl(y if y<W else W-1e-6); yl=y-(m-1)*B
    if l['kind']=='exit':
        vert=l['mnt'] in ('above D3','above D4'); hx,hy=(0.025,0.175) if vert else (0.175,0.025)
        add(m,k='exit',layer='light',id=l['id'],lab=f"“Exit” sign {l['id']} {l['mnt']}: bottom +2.250 m above the finished floor (MDC-400-EL)",b=[x-hx,yl-hy,ZT+z,x+hx,yl+hy,ZT+z+0.15]); continue
    if l['kind']=='out':
        add(m,k='lumout',layer='light',id=l['id'],lab=f"Outdoor luminaire {l['id']} above D1, IP65 (ToR cl.10.13; MDC-400-EL)",b=[x-0.15,-0.15,ZT+z-0.08,x+0.15,0.0,ZT+z]); continue
    if l['mnt'] in ('wall W','wall E'):
        b=[x-l['d']/2,yl-l['w']/2,ZT+z-0.10,x+l['d']/2,yl+l['w']/2,ZT+z]; ml='wall, top +2.000 m'
    else:
        b=[x-l['w']/2,yl-l['d']/2,ZT+z-0.05,x+l['w']/2,yl+l['d']/2,ZT+z-0.002]; ml='ceiling' if l['mnt']=='ceiling' else 'under the hot aisle roof, +2.000 m'
    add(m,k='lum',layer='light',id=l['id'],lab=f"Luminaire {l['id']}: LED, {round(l['w']*1000)} × {round(l['d']*1000)} mm; mounting: {ml} (MDC-400-EL)",b=b)
for c in M.CAMS:
    x,y,z=c['x'],c['y'],c['z']; m=modl(y if y<W else W-1e-6); yl=y-(m-1)*B; mdl=(M.CAM_IN if c['typ']=='in' else M.CAM_OUT)['model']
    if c['typ']=='out': x=min(max(x,0.12),L-0.12); yl=min(max(yl,0.12),B-0.12) if m not in (1,NM) else (-0.12 if y<1 else B+0.12) ; z0=ZT+z-0.18
    else: x=min(max(x,0.25),L-0.25); z0=ZT+z-0.14
    add(m,k='cam',layer='cctv',id=c['id'],lab=f"Camera {c['id']}: {mdl}; {c['task']} (MDC-400-CCTV)",b=[x-0.07,yl-0.07,z0,x+0.07,yl+0.07,z0+0.12])
# FACP group and indication unit positions (switchroom east wall, entrance D1)
x,y,w,h=(9.00,0.20,0.24,1.05)
add(1,k='ppku',layer='equip',id='FACP',lab='FAS and GFES control panel group: 4 panels “S2000-ASPT”, console “S2000M”, controller “S2000-KDL-2I ver.01”, converter “C2000-Ethernet”, power supply “RIP-24 ver.06” with battery; example Orion ISS; about 74 kg; on the east wall of the switchroom; height and level conventional (MDC-400-FP)',b=[x,y,ZT+0.9,x+w,y+h,ZT+1.9])
bx,by=(0.30,1.65)
add(1,k='ppku',layer='equip',id='DU',lab='Indication unit IU “S2000-FP 2RS485” at entrance D1: 340 × 170 × 27 mm, 0.6 kg; level conventional (MDC-400-FP)',b=[TW,by-0.17,ZT+1.3,TW+0.03,by+0.17,ZT+1.47])
# site: MDC project (m=0, MDC coordinates)
fx,fy,fw,fh=M.OUT_FRAME
ZB=0.15   # top of the condenser base (Customer): height nominal
for u in M.OUT: add(0,k='outunit',layer='outdoor',id=u['id'],lab=f"Condenser {u['id']} Schneider ACCD75232 for unit AC{u['id'][2:]}: 1 110 × 2 225 × 1 249 mm, 144 kg, on the ground at the north wall (data sheet 990-5801A-001); the base is provided by the Customer",b=[u['x'],u['y'],ZB,u['x']+u['w'],u['y']+u['h'],ZB+M.CD_H])
x,y,w,h=M.DGU
add(0,k='dgu',layer='outdoor',id='DGS',lab='DGS in a container (supplied as part of the MDC): requirement — at least 992.8 kW without time limit at +50 °C (MDC-400-CA, CA-7, sheet “Loads by form”, row 42), example C1250 D5A 900 kW is less [SH-3]; model not approved; dimensions and location conventional',b=[x,y,0,x+w,y+h,2.9])
add(0,k='step',layer='outdoor',lab='Entrance porch D1, south side (dimensions nominal)',b=[0.3,-1.2,0,2.0,0,0.35+ZT-0.17])
# site: Customer (m=-1). Site size 19.6 × 22.46 m: MDC, condenser zone, DGS, porch and 1.0 m passage
PX0,PX1=-1.0,x+w+1.0; PY0,PY1=-1.2-1.0,fy+fh+1.0
C=[]
def cust(**k): C.append(k)
cust(k='pad',lab=f'Customer’s site {PX1-PX0:.1f} × {PY1-PY0:.1f} m: base preparation, water drainage, levels above snow cover and flooding (Book MDC-400-TI, section 3)',b=[PX0,PY0,0,PX1,PY1,0.04])
cust(k='fence',lab='Site fencing: per the Customer’s requirements (Book TI, section 3); height and route nominal',poly=[[PX0-0.6,PY0-0.6],[PX1+0.6,PY0-0.6],[PX1+0.6,PY1+0.6],[PX0-0.6,PY1+0.6]],gate=[PY0+5.0,PY0+9.0],h=2.0)
cust(k='box',lab='Security post at the gate: per the Customer’s decision; the MDC intrusion alarm and video surveillance are brought to the Customer’s 24-hour security console (UR RK cl.157, 158); dimensions and location nominal',b=[PX0-4.2,PY0+1.5,0,PX0-1.8,PY0+3.9,2.6],tag='Security post')
for u in M.OUT: cust(k='box',lab=f"Base of condenser {u['id']} (Customer): at the level of the MDC supports, load 144 kg; height nominal (Book MDC-400-LC)",b=[u['x']-0.05,u['y']-0.05,0,u['x']+u['w']+0.05,u['y']+u['h']+0.05,ZB])
cust(k='box',lab='Customer’s TS: two independent 0.4 kV incomers, a transformer per incomer of at least 989.2 kVA in the Europe version and at least 1 148.3 kVA in the China version (standard 1 250 kVA); TS data for the SC current calculation (Book TI, section 6); location conventional',b=[-12.0,1.5,0,-8.5,7.5,2.8],tag='Customer’s TS')
for n,(yy,xg,g) in enumerate(((4.35,3.2,'MDB-1'),(4.65,6.6,'MDB-2')),1):
    cust(k='cable',lab=f'Incomer {n} from the TS to {g} (Customer): 0.4 kV; with the second incomer off and battery charging: Europe version 1 411.0 A at 400 V and 1 427.8 A at 380 V, China version 1 606.2 A at 400 V and 1 657.4 A at 380 V (Book TI, section 6); route conventional, incomer location to be specified',pts=[[-8.5,yy,0.05],[xg,yy,0.05],[xg,yy,0.35]],tag=f'Incomer {n} → {g}')
cust(k='loop',lab='Site earthing loop (Customer); functional earthing separate from protective earthing (UR RK cl.162); route nominal',pts=[[-0.6,-0.6,0.02],[L+0.6,-0.6,0.02],[L+0.6,W+0.6,0.02],[-0.6,W+0.6,0.02],[-0.6,-0.6,0.02]],link=[[-0.6,3.55,0.02],[2.3,3.55,0.02],[2.3,3.55,0.35]],tag='Earthing loop')
cust(k='cable',lab='Operator communication entry (Customer): the route and number of entries are set by the Customer (Book TI, section 7); entry point nominal',pts=[[5.5,PY0-0.6,0.05],[5.5,0.4,0.05],[5.5,0.4,0.35]],tag='Communication entry',thin=True)
for nm,yc,mods in (('south',-6.0,'M1, M2, M3'),('north',W+6.0,'M4, M5')):
    cust(k='crane',lab=f'Mobile crane stand, {nm} (the Customer prepares the base for the outriggers): slewing axis about 6 m from the long side of the MDC (assumption); installation of {mods}; governing points 21.4 t at 9.75 m radius and 17.9 t at 12.25 m radius (MDC-400-CA, CA-4, sheet “Crane”); the north stand is used before the condensers are installed: they are set after the modules',c=[L/2,yc],tag=f'Crane position, {nm}')
cust(k='road',lab='Access for the vehicle combination and mobile crane, turning area or through passage (Customer, Book TI, section 3); route and width nominal',b=[-15.0,-8.5,0,L+9.0,-3.6,0.03],tag='Access road')
cust(k='road',lab='Access for the vehicle combination and mobile crane (Customer); route and width nominal',b=[-15.0,PY1+1.2,0,L+9.0,PY1+6.1,0.03])
cust(k='road',lab='Access for the vehicle combination and mobile crane (Customer); route and width nominal',b=[-15.0,-8.5,0,-13.0+0.0,PY1+6.1,0.03])
cust(k='note',lab='Water to the humidifiers of the hall air conditioners: supply not adopted, the Customer’s decision (UR RK cl.145, question in the EN)',p=[L*0.75,W+0.4,3.4],tag='Water for humidifiers: Customer’s decision')
cust(k='note',lab='DGS fuel: refuelling and reserve per the data sheet of the selected DGS model (Book TI, section 7)',p=[x+w/2,y+h/2,3.3],tag='DGS fuel: Customer')
# “Exit” signs on the wall face, not embedded in the wall (overlap check by script)
for e_ in [o for o in O if o['k']=='exit']:
    for w_ in [o for o in O if o['k'] in ('wall','part') and o['m']==e_['m']]:
        b_,c_=e_['b'],w_['b']
        if all(min(b_[i+3],c_[i+3])-max(b_[i],c_[i])>1e-6 for i in range(3)):
            ax=0 if (b_[3]-b_[0])<(b_[4]-b_[1]) else 1; d_=b_[ax+3]-b_[ax]
            if (b_[ax]+b_[ax+3])/2>(c_[ax]+c_[ax+3])/2: b_[ax]=c_[ax+3]; b_[ax+3]=c_[ax+3]+d_
            else: b_[ax+3]=c_[ax]; b_[ax]=c_[ax]-d_
# tray penetrations through the module end walls (fibre entry OT-0): cut-out at the tray position
for w_ in [o for o in O if o['k']=='wall' and o['lab'].startswith('End wall')]:
    hs_=[(w_['b'][0],t_['b'][1]-0.03,w_['b'][3],t_['b'][4]+0.03,t_['b'][2]-0.03,t_['b'][5]+0.03) for t_ in O if t_['k']=='tray' and t_['m']==w_['m'] and all(min(t_['b'][i+3],w_['b'][i+3])-max(t_['b'][i],w_['b'][i])>0.005 for i in range(3))]
    if hs_:
        O.remove(w_); TH.append((w_['lab'].split(':')[0]+' M'+str(w_['m']),[round(v,3) for v in hs_[0]],'tray'))
        for bb in cut_wall(w_['b'][0],w_['b'][1],w_['b'][3],w_['b'][4],w_['b'][2],w_['b'][5],hs_): add(w_['m'],k='wall',layer='walls',lab=w_['lab'],b=bb)
import zones as Z   # service zones per Galaxy VL data sheet 990-91377K, p.64 and PUE RK cl.1266
for (id_,t_,x0,y0,x1,y1) in Z.SVC:
    for m in range(1,NM+1):
        s_=seg(m,y0,y1)
        if s_: add(m,k='svc',layer='svc',lab=(f'{id_} service zone' if ',' not in id_ else f'Service zone of {id_}')+f': {t_} (Galaxy VL data sheet 990-91377K, p.64; PUE RK cl.1266; MDC-400-AR, sheet 1)',b=[x0,s_[0],ZT+0.003,x1,s_[1],ZT+0.013])
assert NH[0]==len(M.DOORS),('door openings',NH[0])
print('door openings',NH[0],'tray penetrations',len(TH)); [print(' ',t) for t in TH]
json.dump(dict(L=L,B=B,W=W,NM=NM,H=HM,ZF=ZF,ZT=ZT,ZC=ZC,pos40=pos40,FW=FW,FL=FL,pad=[PX0,PY0,PX1,PY1],objs=O,cust=C),open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print('ok',len(O),len(C),'pad',round(PX1-PX0,3),round(PY1-PY0,3))
