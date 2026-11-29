# Geometry model of the MDC-400 (mobile modular data centre, 400 kW IT load): five modules 12 720 × 2 500 × 3 000 mm.
# Rooms, doors, equipment, cable trays (power PT, SCS copper CuT, SCS fibre OT, low-voltage LVT), routes and line lengths,
# raised floor, lighting, CCTV cameras, outdoor condensers. All drawings, the cable schedule, calculations and the 3D scene use this file.
# Coordinates: x along the module 0…12.72 m (west to east); y across the MDC 0…12.5 m (south to north); module joints at y = 2.5; 5.0; 7.5; 10.0.
# Later blocks redefine or extend earlier ones (tray routes, tray kinds, lights); the final state is what the 3D scene uses.
# -*- coding: utf-8 -*-
"""Single model of the 400 kW MDC: rooms, doors, equipment, cable trays, routes and line lengths.
All plans, the cable schedule and the calculations take their geometry from here. Dimensions in metres."""
from math import ceil
# Height and layers: height budget calculation. Width and passages: fit into standard containers calculation
L=12.72; BM=2.5; NM=5; W=BM*NM   # module length, module width, number of modules, overall 12 720 × 12 500
JOINTS=[BM*k for k in range(1,NM)] # module joints: y = 2.5; 5.0; 7.5; 10.0
TW=0.16                 # external wall: steel 2 mm, basalt 150 mm, panel (estimate)
H_MOD=3.0; H_FLOOR=0.181; H_ROOFC=0.2146; PANEL=0.0385   # height budget: module height, floor, roof, raised floor panel
H=2.4; HF=0.2           # finished floor to ceiling per ToR cl.8.4; raised floor 200 mm
PLINTH=0.1              # plinth only under the boards (the UPS stands on the deck without a plinth)
H_RACK=1.991            # data sheet NetShelter SX AR3300 and AR3380B2
H_ROOF=2.0              # hot aisle roof
WALLS=[(0,0,L,TW),(0,W-TW,L,TW),(0,0,TW,W),(L-TW,0,TW,W),(TW,4.8,L-2*TW,0.2),(1.96,TW,0.1,4.8-TW),(9.24,TW,0.1,4.8-TW)]
ROOMS=[(1,'Data hall',TW,5.0,L-TW,W-TW),(2,'Switchroom',2.06,TW,9.24,4.8),(3,'Battery room',9.34,TW,L-TW,4.8),(4,'Airlock vestibule',TW,TW,1.96,4.8)]
def area(r): return (r[4]-r[2])*(r[5]-r[3])
DOORS=[('D1','h',0.5,0.0,1.3,2.2,'outside – airlock vestibule','outward, double-leaf, insulated, anti-pry: ToR cl.8.5'),
       ('D2','h',0.5,4.8,1.3,2.2,'airlock vestibule – data hall','outward from the hall, no threshold: ToR cl.8.5'),
       ('D3','v',1.96,0.9,1.2,2.2,'airlock vestibule – switchroom','entirely within module 1'),
       ('D4','v',9.24,2.75,1.2,2.2,'switchroom – battery room','entirely within module 2')]
EQ=[]
def eq(i,t,room,x,y,w,h,lab=None): EQ.append(dict(id=i,t=t,room=room,x=x,y=y,w=w,h=h,lab=lab or i))
seqA=['N','C','R','R','C','R','C','R','R','C','R','C','R','R','C','R','C']
seqB=list(seqA)   # row B units at the same positions as in row A
X_ROW0=TW+1.0         # start of the rows: end passage 1.0 m
YA,YB=8.7,6.3           # row A in module 4, row B in module 3 (next to joint 7.5)
def _row(seq,y,pref,c0):
    x=X_ROW0; nr=0; nc=c0
    for s_ in seq:
        w=0.8 if s_=='N' else 0.6
        if s_ in ('N','R'): nr+=1; eq(f'{pref}{nr:02d}','rack800' if s_=='N' else 'rack',1,x,y,w,1.2)
        elif s_=='C': nc+=1; eq(f'AC{nc:02d}','inrow',1,x,y,w,1.2)
        else: eq('Z','filler',1,x,y,w,1.2)
        x+=w
    return nc
_n=_row(seqA,YA,'A',0); _row(seqB,YB,'B',_n)
ROW_Y={'A':(YA,YA+1.2),'B':(YB,YB+1.2)}; ROW_X=(X_ROW0,X_ROW0+10.4)
HOT=(YB+1.2,YA)         # hot aisle 7.5–8.7 in module 4
for k,x in enumerate((9.0,9.46,9.92,10.38)): eq(f'G{k+1}','gas',1,x,W-TW-0.36,0.36,0.36)   # shifted west, at least 1 m from the S1 heater (SP RK 2.02-102-2022, cl.5.4.1.46); at the north wall of the row A cold aisle
eq('S1','vent',1,L-TW-0.6,10.3,0.35,0.6); eq('GE1','vent',1,L-TW-0.6,11.1,0.35,0.4)   # S1 supply 220 m³/h, GE1 gas removal 950 m³/h (ventilation calculation)
eq('Spare parts','zip',4,0.3,2.9,0.8,0.5)
eq('SS1','split',2,2.15,TW,0.75,0.3)
UPS_Y=TW+0.5            # UPS rear face 0.50 m from the wall (rear clearance UPS5000-H 500 mm, Galaxy VL 200 mm)
eq('UPS-A','ups',2,3.0,UPS_Y,0.85,0.925); eq('SBB-A','board',2,4.25,TW,0.6,0.6)   # BEC: Galaxy VL bottom entry cabinet GVBEC 400 × 850 (Schneider 990-91377J)
eq('LVC','weak',2,4.9,TW,0.6,0.6); eq('ELB','board',2,5.55,TW,0.4,0.2)
eq('SS2','split',2,8.0,TW,0.75,0.3)
eq('UPS-B','ups',2,6.05,UPS_Y,0.85,0.925); eq('SBB-B','board',2,7.3,TW,0.6,0.6)
eq('SS3','split',2,8.94,1.3,0.3,0.75)   # on the partition at the battery room
YP=4.2                  # line of boards at the partition, module 2
eq('MDB-1','board',2,2.6,YP,1.2,0.6); eq('DB-A','board',2,3.8,YP,0.8,0.6); eq('ACDB-1','board',2,4.6,YP,0.6,0.6)
eq('AUX','board',2,5.3,YP,0.6,0.6)
eq('MDB-2','board',2,6.0,YP,1.2,0.6); eq('DB-B','board',2,7.2,YP,0.8,0.6); eq('ACDB-2','board',2,8.0,YP,0.6,0.6)
eq('MEB','gzsh',2,2.07,3.3,0.06,0.5)
eq('G5','gas',2,2.2,3.0,0.36,0.36); eq('G6','gas',2,2.2,3.45,0.36,0.36)   # switchroom, MPTKh-S (65-80-50) duty and reserve
eq('G7','gas',3,9.45,1.55,0.36,0.36); eq('G8','gas',3,9.45,2.05,0.36,0.36)   # battery room, (65-50-50)
eq('G9','gas',4,0.24,3.62,0.22,0.22); eq('G10','gas',4,0.24,3.98,0.22,0.22)   # vestibule, (150-32-12)
eq('GE2','vent',2,5.55,1.3,0.4,0.4)   # gas removal of the service rooms 350 m³/h, under the ceiling of the switchroom passage, discharge through the roof
for k in range(2):   # Ampace 10S 600 × 1000 mm, 2 per side (battery calculation); SmartLi 600 × 850 at the same places
    eq(f'BAT-A{k+1}','bat',3,10.2+0.6*k,TW,0.6,1.0,f'A{k+1}'); eq(f'BAT-B{k+1}','bat',3,10.2+0.6*k,4.8-1.0,0.6,1.0,f'B{k+1}')
for k,y in enumerate((1.6,2.1,2.6)): eq(f'SB{k+1}','split',3,L-TW-0.3,y,0.3,0.3)
# ---------------- outdoor units: condensers ACCD75232, 230 V, 1 ph., 50 Hz
CD_W=1.11; CD_L=2.225; CD_H=1.2485   # width, length, height: data sheet ACCD75232 (111 × 222.5 × 124.85 cm; 990-5801A-001, p.55)
CD_GAP_SIDE=CD_W     # gap between neighbouring condensers not less than the unit width W: InRow Air Cooled Condensers manual, p.13
CD_GAP_END=1.2       # end clearance: same source, 1.2 m
CD_WALL=CD_W         # to a wall or obstacle not less than W: same source
CD_N_ROW=7; CD_ROWS=2
CD_X0=0.0            # west edge of the zone = west end of the MDC
CD_Y0=W+CD_WALL      # south edge of the first row
OUT=[]
for r_ in range(CD_ROWS):
    for k in range(CD_N_ROW):
        OUT.append(dict(id=f'OU{r_*CD_N_ROW+k+1:02d}',x=CD_X0+k*(CD_W+CD_GAP_SIDE),y=CD_Y0+r_*(CD_L+CD_GAP_END),w=CD_W,h=CD_L))
OUT_FRAME=(CD_X0,CD_Y0,CD_N_ROW*CD_W+(CD_N_ROW-1)*CD_GAP_SIDE,CD_ROWS*CD_L+(CD_ROWS-1)*CD_GAP_END)   # outdoor unit zone (no frame)
DGU=(14.6,0.4,3.0,9.0)
def module_of(y0,y1):
    """Module number 1…5 if the segment [y0, y1] lies entirely within one module, otherwise None."""
    for k in range(NM):
        if y0>=k*BM-1e-9 and y1<=(k+1)*BM+1e-9: return k+1
    return None
E={e['id']:e for e in EQ}
def cx(i): return E[i]['x']+E[i]['w']/2
def cy(i): return E[i]['y']+E[i]['h']/2
RACKS=[e['id'] for e in EQ if e['t'] in ('rack','rack800')]
BLOCKS=[e['id'] for e in EQ if e['t']=='inrow']
def row_of(i): return 'A' if abs(E[i]['y']-YA)<1e-6 else 'B'

# ---------------- cable trays
Z_P=2.05     # bottom of the power trays above the racks, m above the raised floor: rack 1.991 m plus entry margin
Z_S=2.20     # bottom of the low-voltage and SCS trays: level above the power trays
PASS={'A':4.2,'B':7.6,'S':5.25}          # partition passages: at DB-A, at DB-B, low-voltage
TRAY_Y={('A','A'):YA+0.9,('A','B'):YA+0.3,('B','A'):YB+0.3,('B','B'):YB+0.9}   # (row, line): power tray axis. Line A is closer to the cold aisle
Y_PART=4.9                               # axis of the data hall – switchroom partition
Y_EP=4.5                                 # axis of the boards at the partition
TRAYS=[]   # name, system, level, width mm, [(x,y),...]
# Cross power trays go round the rows through the end passages: line A at the west end (x=1.4), line B at the east end (x=12.8).
# So the line A and line B power trays in the hall cross neither each other nor their rows.
XE={'A':TW+0.5,'B':L-TW-0.5}; YH={'A':5.2,'B':5.5}   # end riser and horizontal run at the partition in the row B cold aisle
def route(ln_):
    return [(PASS[ln_],Y_EP),(PASS[ln_],YH[ln_]),(XE[ln_],YH[ln_]),(XE[ln_],max(TRAY_Y[(r,ln_)] for r in ('A','B')))]
for ln_ in ('A','B'):
    TRAYS.append((f'PT-{ln_}0','power '+ln_,Z_P,300,route(ln_)))
    for r in ('A','B'):
        x0,x1=(XE['A'],ROW_X[1]) if ln_=='A' else (ROW_X[0],XE['B'])
        TRAYS.append((f'PT-{ln_}{r}','power '+ln_,Z_P,300,[(x0,TRAY_Y[(r,ln_)]),(x1,TRAY_Y[(r,ln_)])]))
SL_Y={'A':YA+0.6,'B':YB+0.6}
TRAYS.append(('LVT-0','low-voltage, SCS',Z_S,300,[(PASS['S'],0.8),(PASS['S'],SL_Y['A'])]))
for r in ('A','B'): TRAYS.append((f'LVT-{r}','low-voltage, SCS',Z_S,300,[(ROW_X[0],SL_Y[r]),(ROW_X[1],SL_Y[r])]))
TRAYS.append(('LVT-1','low-voltage, SCS',Z_S,300,[(X_ROW0+0.4,SL_Y['B']),(X_ROW0+0.4,SL_Y['A'])]))   # link between cross-connects A01 and B01
def tray_len(t): return sum(abs(a[0]-b[0])+abs(a[1]-b[1]) for a,b in zip(t[4],t[4][1:]))

# ---------------- line lengths (from the plan)
V_PANEL=1.5   # from the device in the board to the tray, m: assumption
V_DROP=1.0    # drop from the tray to the rack socket or unit entry, m: assumption
K_RES=1.10    # margin for termination and obstacles: assumption
UF=HF+PLINTH+0.5    # drop under the raised floor and rise through the plinth into the cabinet; under the switchroom raised floor: drop and rise, m per end: assumption
def L_tray(panel,line,target):
    """Line along the trays: board in the switchroom -> passage -> cross tray -> row tray -> rack or unit."""
    xp=PASS[line]; yt=TRAY_Y[(row_of(target),line)]
    hor=abs(cx(panel)-xp)+abs(YH[line]-Y_EP)+abs(xp-XE[line])+abs(yt-YH[line])+abs(cx(target)-XE[line])
    return ceil((V_PANEL+hor+V_DROP)*K_RES)
def L_floor(a,b):
    """Line under the switchroom raised floor between two cabinets."""
    hor=abs(cx(a)-cx(b))+abs(cy(a)-cy(b))
    return ceil((hor+2*UF)*K_RES)
def L_top(a,b):
    """Line to the UPS from above along the switchroom tray: rise from the board, path along the tray, drop into the UPS."""
    hor=abs(cx(a)-cx(b))+abs(cy(a)-cy(b))
    return ceil((V_PANEL+hor+V_DROP)*K_RES)
LEN={'MDB-1–UPS-A':L_top('MDB-1','UPS-A'),'UPS-A–SBB-A':L_top('UPS-A','SBB-A'),'SBB-A–DB-A':L_floor('SBB-A','DB-A'),
     'MDB-1–SBB-A':L_floor('MDB-1','SBB-A'),'MDB-1–ACDB-1':L_floor('MDB-1','ACDB-1'),'MDB-1–AUX':L_floor('MDB-1','AUX'),'MDB-2–AUX':L_floor('MDB-2','AUX'),
     'MDB-2–UPS-B':L_top('MDB-2','UPS-B'),'UPS-B–SBB-B':L_top('UPS-B','SBB-B'),'SBB-B–DB-B':L_floor('SBB-B','DB-B'),'MDB-2–ACDB-2':L_floor('MDB-2','ACDB-2'),
     'UPS-A–BAT-A':None,'AUX–ELB':L_floor('AUX','ELB')}
PDU_LEN={(ln_,r):L_tray('DB-'+ln_,ln_,r) for ln_ in ('A','B') for r in RACKS}
BLK_LEN={(ln_,b):L_tray('ACDB-1' if ln_=='A' else 'ACDB-2',ln_,b) for ln_ in ('A','B') for b in BLOCKS}
# ---------------- refrigerant and drain routes
OUT_OF={}   # unit -> condenser: row A (closer to the north wall) to the first row, row B to the second, in x order
for row_,r_ in (('A',0),('B',1)):
    bl=sorted([b for b in BLOCKS if row_of(b)==row_],key=cx)
    for k,b in enumerate(bl): OUT_OF[b]=OUT[r_*CD_N_ROW+k]['id']
O={o['id']:o for o in OUT}
V_UNIT=0.5     # from the unit connections to the underfloor space (bottom pipe entry): assumption
V_OUT=1.0      # outside: from the wall penetration to the condenser connections in height: assumption
def ref_gap(b):
    """Axis of the first-row gap through which the route to a second-row condenser runs (None for the first row)."""
    o=O[OUT_OF[b]]
    if o['y']<CD_Y0+CD_L: return None
    cc=o['x']+o['w']/2
    gaps=[CD_X0+CD_W+CD_GAP_SIDE/2+k*(CD_W+CD_GAP_SIDE) for k in range(CD_N_ROW-1)]
    return min(gaps,key=lambda g: abs(cx(b)-g)+abs(g-cc))
def ref_parts(b):
    o=O[OUT_OF[b]]
    under=(W-TW)-cy(b)                 # under the raised floor to the north wall along the unit axis
    cc=o['x']+o['w']/2
    g=ref_gap(b)
    dx=abs(cx(b)-cc) if g is None else abs(cx(b)-g)+abs(g-cc)    # outside along the wall and through the first-row gap
    dy=o['y']-W                        # outside from the wall to the south end of the condenser
    return dict(V_UNIT=V_UNIT,under=under,wall=TW,V_OUT=V_OUT,dx=dx,dy=dy)
def L_ref(b): return sum(ref_parts(b).values())
def L_drain(b):
    """Unit pump drain: under the raised floor to the north wall and outside to the discharge point at the wall (1.0 m: assumption)."""
    return V_UNIT+(W-TW)-cy(b)+TW+1.0
if __name__=='__main__':
    for r in ROOMS: print(r[0],r[1],round(area(r),2),'m²')
    print('racks',len(RACKS),'units',len(BLOCKS))
    for k,v in LEN.items(): print(k,v)
    print('PDU A: min',min(v for (l,r),v in PDU_LEN.items() if l=='A'),'max',max(v for (l,r),v in PDU_LEN.items() if l=='A'),'sum',sum(v for (l,r),v in PDU_LEN.items() if l=='A'))
    print('PDU B: min',min(v for (l,r),v in PDU_LEN.items() if l=='B'),'max',max(v for (l,r),v in PDU_LEN.items() if l=='B'),'sum',sum(v for (l,r),v in PDU_LEN.items() if l=='B'))
    print('units A: max',max(v for (l,r),v in BLK_LEN.items() if l=='A'),'sum',sum(v for (l,r),v in BLK_LEN.items() if l=='A'))
    print('units B: max',max(v for (l,r),v in BLK_LEN.items() if l=='B'),'sum',sum(v for (l,r),v in BLK_LEN.items() if l=='B'))
    for t in TRAYS: print(t[0],t[1],t[3],round(tray_len(t),2))
    for b in BLOCKS: print(b,row_of(b),OUT_OF[b],'refrigerant',round(L_ref(b),2),'drain',round(L_drain(b),2),'cable',BLK_LEN[('A',b)],BLK_LEN[('B',b)])
    print('OU zone',[round(v,3) for v in OUT_FRAME])

# ---------------- GFES, ventilation
GAS_ROLE={'G1':'duty','G2':'duty','G3':'reserve','G4':'reserve','G5':'duty','G6':'reserve','G7':'duty','G8':'reserve','G9':'duty','G10':'reserve'}
GAS_ROOM={'G1':1,'G2':1,'G3':1,'G4':1,'G5':2,'G6':2,'G7':3,'G8':3,'G9':4,'G10':4}
GAS_TYPE={1:'MPTKh-S (65-100-50) EM-ECM',2:'MPTKh-S (65-80-50) EM-ECM',3:'MPTKh-S (65-50-50) EM-ECM',4:'MPTKh (150-32-12)'}
# overpressure relief vents (external wall, upper zone): x, y, wall
KSD=[('PRV1',1,L-TW,9.3,'e'),('PRV2',2,3.1,0.0,'s'),('PRV3',3,11.0,0.0,'s'),('PRV4',4,0.0,1.2,'w')]
# ventilation fire dampers
DAMP=[('SV1',1,L-TW,10.6),('SV2',1,L-TW,9.8),('GV1',1,L-TW,11.3),('GV2',1,L-TW,11.8),('GV3',2,6.3,2.5),('GV4',3,9.29,2.5),('GV5',4,2.01,2.5),('CV1',2,9.0,0.0),('CV2',3,L,3.4),('CV3',4,0.0,2.6)]

# ================= three tray systems per ToR cl.20.4
# Power PT at +2.050;
# copper CuT and fibre OT 100 × 50 at +2.200 side by side, fibre always on the hot aisle side; one unavoidable crossing (node T):
# fibre passes under copper outside the power trays, top not above +2.200; operator entry through the west wall of the vestibule
# and the vestibule – hall wall; LVT-0 for FAS, GFES and boards only, along the hall perimeter without crossing CuT and OT.
# Width of PT-A0 and PT-B0 400 mm per the tray fill calculation.
TRAY_H={'PT':0.10,'CuT':0.05,'OT':0.05,'LVT':0.05}          # tray side height, m
def tray_kind(nm): return nm.split('-')[0]
W_TRUNK={'PT-A0':400,'PT-B0':400}
TRAYS=[(nm,s,z,W_TRUNK.get(nm,w),p) for (nm,s,z,w,p) in TRAYS if not nm.startswith('LVT')]
YC={'A':9.37,'B':6.83}; YO={'A':9.23,'B':6.97}             # copper and fibre axes above the rows: fibre on the hot aisle side
XL_C,XL_O=1.49,1.63                                          # row link above A01 and B01
YT_C,YT_O=8.03,8.17                                          # trunk above the hot aisle (above its roof +2.000)
XT_C,XT_O=0.35,0.23                                          # trunk at the west wall of the hall and vestibule
Y_IN=4.55                                                    # telecom operator entry: west wall of the vestibule
Y_EL=3.10; X_EL=4.95                                         # copper to the switchroom: through the vestibule – switchroom wall, to the LVC
Y_SL=5.15; X_SL=11.70; Y_SLN=12.20; X_SLW=9.00               # LVT-0: along the partition, east end passage, north wall
Z_DIP=2.13                                                   # fibre bottom at node T (top +2.180 under copper +2.200)
for r in ('A','B'):
    TRAYS.append((f'CuT-{r}','SCS copper',Z_S,100,[(XL_C,YC[r]),(ROW_X[1],YC[r])]))
    TRAYS.append((f'OT-{r}','SCS fibre',Z_S,100,[(XL_O,YO[r]),(ROW_X[1],YO[r])]))
TRAYS.append(('CuT-1','SCS copper',Z_S,100,[(XL_C,YC['B']),(XL_C,YC['A'])]))
TRAYS.append(('OT-1','SCS fibre',Z_S,100,[(XL_O,YO['B']),(XL_O,YO['A'])]))
TRAYS.append(('CuT-0','SCS copper',Z_S,100,[(XL_C,YT_C),(XT_C,YT_C),(XT_C,Y_EL),(X_EL,Y_EL),(X_EL,0.80)]))
TRAYS.append(('OT-0','SCS fibre',Z_S,100,[(XL_O,YT_O),(XT_O,YT_O),(XT_O,Y_IN),(0.0,Y_IN)]))
TRAYS.append(('LVT-0','low-voltage',Z_S,100,[(PASS['S'],0.80),(PASS['S'],Y_SL),(X_SL,Y_SL),(X_SL,Y_SLN),(X_SLW,Y_SLN)]))
DIP=[('OT-0',(XL_C,YT_O),Z_DIP,'fibre under copper CuT-1, outside the power trays')]
SYS_NAME={'power A':'power lines of line A','power B':'power lines of line B','SCS copper':'SCS: Cat.6A copper lines','SCS fibre':'SCS: optical lines','low-voltage':'FAS, GFES, boards'}
def segs(t):
    nm,s,z,w,p=t
    for a,b in zip(p,p[1:]): yield (nm,s,z,w/1000,a,b)
def foot(sg):
    nm,s,z,w,a,b=sg
    if abs(a[0]-b[0])<1e-9: return (a[0]-w/2,min(a[1],b[1])-(w/2 if 0 else 0),a[0]+w/2,max(a[1],b[1]))
    return (min(a[0],b[0]),a[1]-w/2,max(a[0],b[0]),a[1]+w/2)
def _ov(f,g,eps=1e-6): return min(f[2],g[2])-max(f[0],g[0])>eps and min(f[3],g[3])-max(f[1],g[1])>eps
def crossings():
    """Tray crossings in plan. Returns (tray 1, tray 2, x, y, bottom 1, bottom 2, on different levels)."""
    S=[sg for t in TRAYS for sg in segs(t)]; out=[]
    for i,a in enumerate(S):
        for b in S[i+1:]:
            if a[0]==b[0]: continue
            fa,fb=foot(a),foot(b)
            if not _ov(fa,fb): continue
            x=(max(fa[0],fb[0])+min(fa[2],fb[2]))/2; y=(max(fa[1],fb[1])+min(fa[3],fb[3]))/2
            za,zb=a[2],b[2]
            for (nm,(dx,dy),zd,_) in DIP:
                if abs(x-dx)<0.12 and abs(y-dy)<0.12:
                    if a[0]==nm: za=zd
                    if b[0]==nm: zb=zd
            ha,hb=TRAY_H[tray_kind(a[0])],TRAY_H[tray_kind(b[0])]
            sep=(za+ha<=zb+1e-9) or (zb+hb<=za+1e-9)
            same_net=a[0][:-1]==b[0][:-1] and a[1]==b[1]
            if a[1]==b[1]: continue   # joints of one system (connection nodes), not crossings
            out.append((a[0],b[0],round(x,2),round(y,2),za,zb,sep))
    return out
def joints_crossed(t):
    """How many times a tray crosses module joints (y = 2.5; 5.0; 7.5; 10.0)."""
    n=0
    for (nm,s,z,w,a,b) in segs(t):
        if abs(a[0]-b[0])<1e-9:
            lo,hi=sorted((a[1],b[1])); n+=sum(1 for j in JOINTS if lo<j<hi)
    return n
# Tray earthing chain, ToR cl.9.1, 10.10: bonding jumpers at every section joint and module joint; each system to the switchroom MEB.
GZSH=(cx('MEB'),cy('MEB'))
BOND=[('PT-A0',(PASS['A'],Y_EP),'conductor along PT-A0 to the MEB'),('PT-B0',(PASS['B'],Y_EP),'conductor along PT-B0 to the MEB'),
      ('CuT-0',(2.06,Y_EL),'conductor from CuT-0 at the airlock vestibule wall to the MEB'),
      ('OT-0',(XT_O,Y_IN+0.3),'OT-0 – CuT-0 jumper in the airlock vestibule'),('OT-1',(XL_O,YT_O),'OT – CuT jumper at node T'),
      ('LVT-0',(PASS['S'],0.80),'LVT-0 – CuT-0 jumper above the LVC')]
Z_P_EL=2.15   # bottom of PT-A0, PT-B0 above the switchroom boards: board top 2.000 + plinth 0.100 = +2.100, clearance 0.05
STEP=[(f'PT-{l}0',PASS[l],Y_EP,4.8,Z_P_EL) for l in ('A','B')]   # tray, x, y from, y to, bottom; transition to +2.050 at the partition in the hall
S_LEN=0.17   # length of the fibre S-offset for 0.07 m in height at radius 111 mm (OM4 15 D): 2·√(R·h − h²/4) = 0.162 m
# Fibre parts at +2.130 at node T: OT-0 from the tee to x 1.28 (offset to x 1.11), OT-1 from y 7.90 to 8.45 (offsets 7.73–7.90 and 8.45–8.62).
DIP_SEG=[('OT-0','x',1.28,XL_O,Z_DIP,(1.28-S_LEN,1.28)),('OT-1','y',7.90,8.45,Z_DIP,((7.90-S_LEN,7.90),(8.45,8.45+S_LEN)))]
def bond_len(b):
    nm,(x,y),_=b
    if nm.startswith('OT'): return 0.3
    if nm=='LVT-0': return round(abs(PASS['S']-X_EL)+0.3,2)
    return round(abs(x-GZSH[0])+abs(y-GZSH[1])+Z_P+0.3,2)
if __name__=='__main__':
    print('--- trays')
    for t in TRAYS: print(t[0],t[1],t[3],round(tray_len(t),2),'module joints',joints_crossed(t))
    for c in crossings(): print('crossing',c)
    for b in BOND: print('earthing',b[0],bond_len(b),b[2])
def near_items(r=0.30):
    """Dampers, split systems, ventilation units and modules under the ceiling or on walls closer than r to a tray in plan."""
    pts=[(k,x,y) for (k,rm,x,y,*_) in KSD]+[(k,x,y) for (k,rm,x,y) in DAMP]
    pts+=[(e['id'],cx(e['id']),cy(e['id'])) for e in EQ if e['t'] in ('split','vent')]
    out=[]
    for t in TRAYS:
        for sg in segs(t):
            f=foot(sg)
            for (k,x,y) in pts:
                d=max(f[0]-x,0,x-f[2])+0; d=(max(f[0]-x,0,x-f[2])**2+max(f[1]-y,0,y-f[3])**2)**0.5
                if d<r: out.append((t[0],k,round(d,2)))
    return sorted(set(out))
if __name__=='__main__':
    for n in near_items(): print('close',n)

# ================= raised floor. Panel 600 × 600, Lindner NORTEC power 38.5 mm, class 6A per EN 12825.
# Layout: equal cut at the edges, not less than 0.2 m. Heavy equipment on support frames down to the module deck, panels around the frames are cut.
FP=0.6; FP_CUT_MIN=0.2
def fp_lines(a,b,anchor=None):
    if anchor is not None:   # grid from the reference line (start of the hall rows); edge strips not less than FP_CUT_MIN
        k0=-int((anchor-a)/FP+1e-9); xs=[round(anchor+FP*k,4) for k in range(k0,int((b-anchor)/FP+1e-9)+1)]
        xs=[x for x in xs if x-a>=FP_CUT_MIN-1e-9 and b-x>=FP_CUT_MIN-1e-9 or abs(x-a)<1e-9 or abs(x-b)<1e-9]
        return sorted(set([round(a,4)]+xs+[round(b,4)]))
    L_=b-a; n=int(L_/FP+1e-9); rem=L_-n*FP
    if rem<1e-6: return [round(a+FP*k,4) for k in range(n+1)]
    if rem/2<FP_CUT_MIN: n-=1; rem+=FP
    c=rem/2; return [round(a,4)]+[round(a+c+FP*k,4) for k in range(n+1)]+[round(b,4)]
FP_ROOMS={r[0]:(r[1],fp_lines(r[2],r[4],ROW_X[0] if r[0]==1 else None),fp_lines(r[3],r[5])) for r in ROOMS}   # hall: x grid from the start of the rows
FRAMES=[('RA','row A: racks and units',ROW_X[0],YA,ROW_X[1],YA+1.2,1),('RB','row B: racks and units',ROW_X[0],YB,ROW_X[1],YB+1.2,1)]
def _fr(fid,lab,ids,room):
    xs=[E[i]['x'] for i in ids]; ys=[E[i]['y'] for i in ids]
    FRAMES.append((fid,lab,min(xs),min(ys),max(E[i]['x']+E[i]['w'] for i in ids),max(E[i]['y']+E[i]['h'] for i in ids),room))
_fr('RIA','SBB-A',['SBB-A'],2); _fr('RIB','SBB-B',['SBB-B'],2)
for _a,_x in (('A',3.0),('B',6.05)):   # raised floor openings under the UPS without a frame, for the larger of the two versions 0.85 × 1.00 m
    FRAMES.append(('IC'+_a,f'raised floor opening under UPS-{_a}: the UPS stands on the deck without a frame',_x,UPS_Y,_x+0.85,UPS_Y+1.0,2))
_fr('RSB','MDB-1, DB-A, ACDB-1, AUX, MDB-2, DB-B, ACDB-2',['MDB-1','DB-A','ACDB-1','AUX','MDB-2','DB-B','ACDB-2'],2)
_fr('RAA','cabinets BAT-A1, A2',['BAT-A1','BAT-A2'],3); _fr('RAB','cabinets BAT-B1, B2',['BAT-B1','BAT-B2'],3)
for g in ('G1','G2','G3','G4'): pass
_fr('RG1','GFES modules G1–G4',['G1','G2','G3','G4'],1); _fr('RG2','GFES modules G5, G6',['G5','G6'],2)
_fr('RG3','GFES modules G7, G8',['G7','G8'],3); _fr('RG4','GFES modules G9, G10',['G9','G10'],4)
def fp_cells(room):
    nm,xs,ys=FP_ROOMS[room]; out=[]
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            x0,x1,y0,y1=xs[i],xs[i+1],ys[j],ys[j+1]; a=(x1-x0)*(y1-y0)
            cov=sum(max(0,min(x1,f[4])-max(x0,f[2]))*max(0,min(y1,f[5])-max(y0,f[3])) for f in FRAMES if f[6]==room)
            full=abs(x1-x0-FP)<1e-6 and abs(y1-y0-FP)<1e-6
            kind='frame' if cov>=a-1e-6 else ('trimmed at the frame' if cov>1e-6 else ('whole' if full else 'cut at the wall'))
            out.append((x0,y0,x1,y1,kind))
    return out
def fp_nodes(room):
    nm,xs,ys=FP_ROOMS[room]
    return [(x,y) for x in xs for y in ys if not any(f[6]==room and f[2]+1e-6<x<f[4]-1e-6 and f[3]+1e-6<y<f[5]-1e-6 for f in FRAMES)]
if __name__=='__main__':
    from collections import Counter
    for r in FP_ROOMS:
        c=Counter(k[4] for k in fp_cells(r)); print('RF',FP_ROOMS[r][0],dict(c),'pedestals',len(fp_nodes(r)),'x',FP_ROOMS[r][1][:3],'y',FP_ROOMS[r][2][:3])
    for f in FRAMES: print('frame',f[0],round(f[4]-f[2],3),round(f[5]-f[3],3),f[6])

# ================= lighting and video surveillance
# Lighting layout per the lighting calculation.
# Combined normal/emergency LED luminaire 40 / 18 W, 4200 / 1800 lm, 600 × 600 mm, built-in battery 1 h (model not selected).
# Layout coordinates are given from the south-west corner of the hall: here in MDC coordinates (x + TW, y + 5.0).
LUM_W=0.6; LUM_P=40; LUM_PE=18; LUM_F=4200; LUM_FE=1800
X0H,Y0H=TW,5.0                                   # south-west corner of the hall in MDC coordinates
LIGHTS=[]   # id, room, x, y, level (housing bottom for ceiling-mounted, top for wall-mounted), mounting, width along the wall or in plan, depth
def lum(i,room,x,y,z,mnt,w=LUM_W,d=LUM_W,kind='lum'): LIGHTS.append(dict(id=i,room=room,x=round(x,3),y=round(y,3),z=z,mnt=mnt,w=w,d=d,kind=kind))
_n=0
def _id(): 
    global _n; _n+=1; return f'S{_n:02d}'
for k in range(7): lum(_id(),1,X0H+1.40+1.60*k,Y0H+1.00,H,'ceiling')            # cold aisle B
for yy in (5.40,6.80):
    for k in range(5): lum(_id(),1,X0H+1.50+2.35*k,Y0H+yy,H,'ceiling')          # cold aisle A
# end passages: 3 wall-mounted each (with two: 489 and 494 lx < 500, ToR cl.18; lighting calculation)
for yy in (6.60,8.10,9.60): lum(_id(),1,TW+0.05,yy,2.00,'wall W',LUM_W,0.10)   # west, under the trays, top +2.000 (y in MDC coordinates)
for yy in (6.60,7.80,8.65): lum(_id(),1,L-TW-0.05,yy,2.00,'wall E',LUM_W,0.10)  # east: top 8.95 below vent PRV1 (y 9.16–9.44)
for xx in (1.70,3.60,5.50,7.40,9.30,11.05): lum(_id(),1,X0H+xx,Y0H+3.10,H_ROOF,'HA roof')   # under the hot aisle roof
for xx in (2.95,4.20,6.40,8.30):                                                   # switchroom: 2 rows of 4 above the passage
    for yy in (1.75,3.65): lum(_id(),2,xx,yy,H,'ceiling')
for xx in (10.35,11.55):                                                           # battery room: 2 × 2 above the passage between the cabinets
    for yy in (1.85,3.15): lum(_id(),3,xx,yy,H,'ceiling')
for yy in (1.30,3.95): lum(_id(),4,1.06,yy,H,'ceiling')                            # airlock vestibule
lum('SN1',0,1.15,0.0,2.35,'facade S',0.30,0.15,'out')                               # outdoor IP65 above D1: ToR cl.10.13
EXIT=[('E1',4,1.15,TW,'D1'),('E2',1,1.15,5.0,'D2'),('E3',2,2.06,1.50,'D3'),('E4',3,9.34,3.35,'D4')]   # “Exit” signs above the doors on the exit side, bottom +2.250
for (i,rm,x,y,d_) in EXIT: lum(i,rm,x,y,2.25,'above '+d_,0.35,0.05,'exit')
# PT-A0 at door D2: a horizontal run at y 5.2 over the D2 opening (x 0.5–1.8) at +2.050 would be below the door height 2.200 (ToR cl.8.5).
# Route: from the partition passage (4.2; 5.2) west to XJ 2.36, north through cold aisle B to row B (6.6), then along row B west to 0.66 and a riser at 0.66 to row A (9.6).
# XJ 2.36: middle of the gap between luminaires S01 (edge 1.86) and S02 (edge 2.86): clearances 0.30 m; from the door edge 1.8 to the tray edge 2.16: 0.36 m.
# The part 0.66–2.36 along row B is shared with PT-AB: it belongs to PT-A0 (400 mm), PT-AB starts at 2.36.
XJ=2.36; YJ=TRAY_Y[('B','A')]-0.05   # axis of the row B part 6.55: north edges of PT-A0 (400) and PT-AB (300) on one line 6.75, 0.03 m to CuT-B (6.78)
def route_A17(): return [(PASS['A'],Y_EP),(PASS['A'],YH['A']),(XJ,YH['A']),(XJ,YJ),(XE['A'],YJ),(XE['A'],TRAY_Y[('A','A')])]
TRAYS=[(nm,s_,z,w,route_A17()) if nm=='PT-A0' else (nm,s_,z,w,[(XJ,p_[0][1]),p_[1]]) if nm=='PT-AB' else (nm,s_,z,w,p_) for (nm,s_,z,w,p_) in TRAYS]
def L_tray(panel,line,target):
    """Line of side A runs through XJ; side B unchanged."""
    if line!='A':
        xp=PASS[line]; yt=TRAY_Y[(row_of(target),line)]
        hor=abs(cx(panel)-xp)+abs(YH[line]-Y_EP)+abs(xp-XE[line])+abs(yt-YH[line])+abs(cx(target)-XE[line])
        return ceil((V_PANEL+hor+V_DROP)*K_RES)
    xp=PASS['A']; hor=abs(cx(panel)-xp)+abs(YH['A']-Y_EP)+abs(xp-XJ)+abs(YJ-YH['A'])
    if row_of(target)=='B': hor+=abs(cx(target)-XJ)
    else: hor+=abs(XJ-XE['A'])+abs(TRAY_Y[('A','A')]-YJ)+abs(cx(target)-XE['A'])
    return ceil((V_PANEL+hor+V_DROP)*K_RES)
PDU_LEN16,BLK_LEN16=PDU_LEN,BLK_LEN
PDU_LEN={(ln_,r):L_tray('DB-'+ln_,ln_,r) for ln_ in ('A','B') for r in RACKS}
BLK_LEN={(ln_,b):L_tray('ACDB-1' if ln_=='A' else 'ACDB-2',ln_,b) for ln_ in ('A','B') for b in BLOCKS}
# Video surveillance layout per the CCTV design.
# Coordinates in the MDC system. Azimuth: 0° east, 90° north. Horizontal field of view: data sheet (P3277-LVE 104–34°, XNO-9082R 114°).
CAM_IN=dict(model='AXIS P3277-LVE',fov=104,res=2592,P=15.4); CAM_OUT=dict(model='Hanwha XNO-9082R',fov=114,res=3840,P=15.4)
CAMS=[]
def cam(i,room,x,y,z,az,typ,task,moved=''): CAMS.append(dict(id=i,room=room,x=x,y=y,z=z,az=az,typ=typ,task=task,moved=moved,r=0.10))
cam('CCTV-01',1,1.00,5.55,H,0,'in','cold aisle B to the east, west end','(0.30; 5.30) under CuT-0, OT-0: moved')
cam('CCTV-02',1,12.40,5.30,H,180,'in','cold aisle B to the west, east end')
cam('CCTV-03',1,0.30,12.20,H,0,'in','cold aisle A to the east')
cam('CCTV-04',1,12.40,12.20,H,180,'in','cold aisle A to the west')
cam('CCTV-05',1,1.30,8.10,H_ROOF,0,'in','hot aisle to the east')
cam('CCTV-06',1,11.40,8.55,H_ROOF,180,'in','hot aisle to the west','(11.40; 8.10) under a hot aisle luminaire: moved to y 8.55')
cam('CCTV-07',2,2.45,2.60,H,0,'in','switchroom, aisle to the east','(2.25; 2.60) 0.14 m from damper GV5: moved to x 2.45')
cam('CCTV-08',2,8.85,2.60,H,180,'in','switchroom, aisle to the west, D4','(9.05; 2.60) 0.14 m from damper GV4: moved to x 8.85')
cam('CCTV-09',3,9.50,4.60,H,-45,'in','battery room, cabinets, D4')
cam('CCTV-10',4,1.85,4.60,H,-110,'in','airlock vestibule: D1 and D3 from inside','(0.30; 4.60) under CuT-0, OT-0: moved to the north-east corner')
cam('CCTV-11',0,0.0,0.0,2.45,-135,'out','south and west facades')
cam('CCTV-12',0,L,0.0,2.45,-45,'out','south facade, access road to the DGS')
cam('CCTV-13',0,L,W,2.45,45,'out','east facade, condenser pad')
cam('CCTV-14',0,0.0,W,2.45,135,'out','north and west facades, condensers')
cam('CCTV-15',0,2.05,0.0,2.45,-110,'out','approach to D1: face identification','(1.15; 0.00) above D1 taken by luminaire SN1: moved to x 2.05')
def lum_foot(l):
    """Plan projection: ceiling-mounted 0.6 × 0.6; wall-mounted along the wall w × d."""
    if l['mnt'] in ('wall W','wall E'): return (l['x']-l['d']/2,l['y']-l['w']/2,l['x']+l['d']/2,l['y']+l['w']/2)
    if l['kind']=='exit':
        vert=l['mnt'] in ('above D3','above D4'); return (l['x']-0.025,l['y']-0.175,l['x']+0.025,l['y']+0.175) if vert else (l['x']-0.175,l['y']-0.025,l['x']+0.175,l['y']+0.025)
    return (l['x']-l['w']/2,l['y']-l['d']/2,l['x']+l['w']/2,l['y']+l['d']/2)

# ================= UPS line trays in the switchroom (top cable entry into the UPS)
# PT-UA (PT-UB): from MDB-1 (MDB-2) to the UPS; PT-UA1 (PT-UB1): from the UPS to the SBB. Cables in one layer, bottom +2.300:
# above the UPS 2.300 − 1.770 = 0.530 m, not less than the 500 mm zone above the UPS (Galaxy VL data sheet 990-91377K-001, p.64: air and service);
# above CuT-0 (top +2.250) 0.05 m; to the ceiling 0.05 m (less than the 0.1 m criterion: exception, cables in one layer).
# In plan the trays are outside the luminaire projections S30–S37: at UPS-B the riser is at x 6.85.
# Line lengths do not change: the tray path is the one used in the cable calculation (7 and 5 m).
_E19={e['id']:e for e in EQ}
Z_UPS=2.30
_tk18=tray_kind
def tray_kind(nm): return 'LSI' if nm.startswith('PT-U') else _tk18(nm)
TRAY_H['LSI']=0.05
UPS_DROP={'A':(cx('UPS-A'),cy('UPS-A')),'B':(6.85,cy('UPS-B'))}   # cable drop point into the UPS
for _a,_g,_s in (('A','MDB-1','SBB-A'),('B','MDB-2','SBB-B')):
    _x,_y=UPS_DROP[_a]
    TRAYS.append((f'PT-U{_a}','power '+_a,Z_UPS,300,[(_x,cy(_g)),(_x,_y)]))   # riser above the MDB: cables from the device inside the board
    TRAYS.append((f'PT-U{_a}1','power '+_a,Z_UPS,300,[(_x,_y),(cx(_s),_y),(cx(_s),_E19[_s]['y']+_E19[_s]['h']+0.15)]))   # to the north face of the SBB: cables drop into the SBB from above
def L_ups_in(a,g):
    x,y=UPS_DROP[a]; return ceil((V_PANEL+abs(x-cx(g))+abs(cy(g)-y)+V_DROP)*K_RES)
def L_ups_out(a,s):
    x,y=UPS_DROP[a]; return ceil((V_DROP+abs(cx(s)-x)+abs(y-cy(s))+V_PANEL)*K_RES)
for _a,_g,_s in (('A','MDB-1','SBB-A'),('B','MDB-2','SBB-B')):
    _l1,_l2=L_ups_in(_a,_g),L_ups_out(_a,_s)
    assert (_l1,_l2)==(LEN[f'{_g}–UPS-{_a}'],LEN[f'UPS-{_a}–SBB-{_a}']),(_a,_l1,_l2)   # lengths of the cable calculation
if __name__=='__main__':
    from collections import Counter
    print('--- lighting', dict(Counter((l['room'],l['kind']) for l in LIGHTS)), 'cameras', len(CAMS))

# ================= bends of the UPS line trays
# A run from the UPS drop point east along y 1.1225 with a turn south to the SBB would leave a last part of 0.213 m
# (PT-UB1: middle part 0.75 m). A bend of a 300 mm tray with an inner radius of 300 mm takes from the corner axis
# R + W/2 = 0.45 m on each leg: such bends do not fit. Therefore the riser continues south above the UPS rear zone to y 0.61
# (north tray edge above the north face of the SBB, y 0.76), then one bend east and a run above the SBB to its axis.
# Bend legs: south of the drop point 0.5125 m and then the straight riser PT-U; east 1.125 m (A) and 0.75 m (B). Cables into the SBB from above.
# UPS – SBB line lengths do not change: L_ups_out counts the path by centre coordinate differences (same path).
# Distance from the overpressure vent PRV2 (x 3.10, south wall) to the edge of tray PT-UA1 in plan 0.49 m.
Y_UPS_TURN={}
for _a,_s in (('A','SBB-A'),('B','SBB-B')):
    _x,_y=UPS_DROP[_a]; _yt=round(_E19[_s]['y']+_E19[_s]['h']-0.15,4); Y_UPS_TURN[_a]=_yt
    TRAYS=[(nm,s_,z,w,[(_x,_y),(_x,_yt),(cx(_s),_yt)]) if nm==f'PT-U{_a}1' else (nm,s_,z,w,p_) for (nm,s_,z,w,p_) in TRAYS]
for _a,_g,_s in (('A','MDB-1','SBB-A'),('B','MDB-2','SBB-B')):
    assert (L_ups_in(_a,_g),L_ups_out(_a,_s))==(LEN[f'{_g}–UPS-{_a}'],LEN[f'UPS-{_a}–SBB-{_a}'])
BEND_R={'PT':0.25,'LSI':0.30,'CuT':0.10,'OT':0.15,'LVT':0.15}   # inner bend radius per the tray fill calculation, sheet “Radii”
def bend_check(rad=BEND_R):
    """Bend legs in plan: the part at a free end not shorter than R + W/2, between two bends not shorter than 2(R + W/2).
    A tray end joining another tray (continuation or tee) is treated as free (margin)."""
    out=[]
    for (nm,s_,z,w,p_) in TRAYS:
        if len(p_)<3: continue
        need=rad[tray_kind(nm)]+w/2000
        L=[abs(a[0]-b[0])+abs(a[1]-b[1]) for a,b in zip(p_,p_[1:])]
        for i,l in enumerate(L):
            nb=(1 if i>0 else 0)+(1 if i<len(L)-1 else 0)
            req=need*nb
            out.append((nm,i+1,round(l,3),round(req,3),l+1e-9>=req))
    return out

# ================= telecom operator entry through the LVC cabinet
# Operator fibre lines:
# from the street into the LVC cabinet through two separate penetrations in the south external wall of the switchroom (P10 — operator 1, P11 — operator 2),
# operator fibre cross-connect in the LVC; from the LVC to the hall two OS2 lines to CORE-1 (OC-A-06) and CORE-2 (OC-B-06) along tray OT-2.
# OT-2: from the OT-0 node at P7 (XT_O, Y_IN) south, along CuT-0 on its south side at 0.14 m between axes (as CuT and OT above the rows),
# through the vestibule – switchroom wall (P9), to x 4.81 and south to the LVC. OT-2 corners wrap the CuT-0 corners outside and inside: no crossings.
# P7 remains only for the DGS fibre line.
Y_O2=round(Y_EL-0.14,2); X_O2=round(X_EL-0.14,2)
TRAYS.append(('OT-2','SCS fibre',Z_S,100,[(XT_O,Y_IN),(XT_O,Y_O2),(X_O2,Y_O2),(X_O2,0.80)]))
P9=(2.01,Y_O2)                                             # OT-2 penetration in the vestibule – switchroom wall
OPS_IN={'P10':(5.00,0.08,'telecom operator No. 1'),'P11':(5.40,0.08,'telecom operator No. 2')}   # under the LVC (x 4.90–5.50), under the raised floor, rise into the LVC from below; spacing 0.4 m
BOND.append(('OT-2',(X_O2,Y_O2),'bonding jumper OT-2 – CuT-0 in the switchroom'))
if __name__=='__main__':
    print('--- OT-2',[t for t in TRAYS if t[0]=='OT-2'][0][4],'length',round(tray_len([t for t in TRAYS if t[0]=='OT-2'][0]),2))
    print('crossings with OT-2',[c for c in crossings() if 'OT-2' in c[:2]])
    print('bends OT-2',[b for b in bend_check() if b[0]=='OT-2'])
    print('close OT-2',[n for n in near_items() if n[0]=='OT-2'])

# ================= rises at tray crossings
# At 10 crossings of power trays (top +2.150) with CuT, OT, LVT
# the upper tray rises to a bottom of +2.250 (top +2.300, 0.10 m free to the ceiling +2.400); clearance between the trays 0.10 m
# (criterion “0.10 m free above the tray”, tray fill calculation).
# Raised part: projection of the lower tray; S-offset on a straight part, outside the bend leg R + W/2 (BEND_R).
# S-offset length for 0.05 m: 2·√(R·h − h²/4): CuT R 0.10 — 0.132 m; OT, LVT R 0.15 — 0.166 m.
# Where the offset does not fit before a bend or the tray end, the rise continues through the bend to the next part (bend at +2.250).
# Format as DIP_SEG: (tray, part axis, from, to, bottom, offsets).
Z_HUMP=2.25; HUMP_H=round(Z_HUMP-Z_S,3)
import math as _m
def s_len(nm,h=HUMP_H): R=BEND_R[tray_kind(nm)]; return round(2*_m.sqrt(R*h-h*h/4),3)
def _tr(nm,u,side): s=s_len(nm); return (round(u-s,3),u) if side<0 else (u,round(u+s,3))
HUMP=[]
def hump(nm,ax,u0,u1,tr_sides):
    trs=tuple(_tr(nm,u0 if sd<0 else u1,sd) for sd in tr_sides)
    HUMP.append((nm,ax,u0,u1,Z_HUMP,trs if len(trs)>1 else trs[0]))
# 1: PT-A0 × CuT-0 (x 0.66; y 8.03): through the bend (0.35; 8.03)
hump('CuT-0','x',0.35,0.86,(+1,)); hump('CuT-0','y',7.88,8.03,(-1,))
# 2: PT-A0 × OT-0 (x 0.66; y 8.17): through the bend (0.23; 8.17)
hump('OT-0','x',0.23,0.86,(+1,)); hump('OT-0','y',7.97,8.17,(-1,))
# 3: PT-B0 × LVT-0 (x 7.60; y 5.15)
hump('LVT-0','x',7.40,7.80,(-1,+1))
# 4: PT-B0 × LVT-0 (x 11.70; y 5.50): through the bend (11.70; 5.15)
hump('LVT-0','y',5.15,5.70,(+1,)); hump('LVT-0','x',11.50,11.70,(-1,))
# 5: PT-BA × CuT-1 (y 9.00): through the bend onto CuT-A (1.49; 9.37)
hump('CuT-1','y',8.85,9.37,(-1,)); hump('CuT-A','x',1.49,1.64,(+1,))
# 6: PT-BA × OT-1 (y 9.00): through the bend onto OT-A (1.63; 9.23)
hump('OT-1','y',8.85,9.23,(-1,)); hump('OT-A','x',1.63,1.83,(+1,))
# 7: PT-BA × LVT-0 (x 11.70; y 9.00)
hump('LVT-0','y',8.85,9.15,(-1,+1))
# 8: PT-BB × CuT-1 (y 7.20): through the bend onto CuT-B (1.49; 6.83)
hump('CuT-1','y',6.83,7.35,(+1,)); hump('CuT-B','x',1.49,1.64,(+1,))
# 9: PT-BB × OT-1 (y 7.20): through the bend onto OT-B (1.63; 6.97)
hump('OT-1','y',6.97,7.35,(+1,)); hump('OT-B','x',1.63,1.83,(+1,))
# 10: PT-BB × LVT-0 (x 11.70; y 7.20)
hump('LVT-0','y',7.05,7.35,(-1,+1))
DIP_SEG=DIP_SEG+HUMP
def z_at(nm,x,y,z0):
    """Bottom level of tray nm at point (x, y) taking DIP_SEG (node T) and HUMP (rises) into account; z0 is the normal level."""
    for (n,ax,u0,u1,zz,tr) in DIP_SEG:
        if n!=nm: continue
        u=x if ax=='x' else y
        t=[p for p in M_SEG_AXIS(nm,ax,x,y)]
        if t and u0-1e-6<=u<=u1+1e-6: return zz
    return z0
def M_SEG_AXIS(nm,ax,x,y):
    """Whether tray nm has a segment along axis ax through point (x, y)."""
    t=[t for t in TRAYS if t[0]==nm][0]
    for a,b in zip(t[4],t[4][1:]):
        if ax=='x' and abs(a[1]-b[1])<1e-9 and abs(a[1]-y)<0.06 and min(a[0],b[0])-1e-6<=x<=max(a[0],b[0])+1e-6: yield (a,b)
        if ax=='y' and abs(a[0]-b[0])<1e-9 and abs(a[0]-x)<0.06 and min(a[1],b[1])-1e-6<=y<=max(a[1],b[1])+1e-6: yield (a,b)
_crossings22=crossings
def crossings():
    """Crossings with bottom levels by z_at (node T and rises at crossings)."""
    out=[]
    for (a,b,x,y,za,zb,_) in _crossings22():
        Ta=[t for t in TRAYS if t[0]==a][0]; Tb=[t for t in TRAYS if t[0]==b][0]
        za=z_at(a,x,y,Ta[2]) if za==Ta[2] else za; zb=z_at(b,x,y,Tb[2]) if zb==Tb[2] else zb
        ha,hb=TRAY_H[tray_kind(a)],TRAY_H[tray_kind(b)]
        sep=(za+ha<=zb+1e-9) or (zb+hb<=za+1e-9)
        out.append((a,b,x,y,za,zb,sep))
    return out
def cross_gap(c):
    """Vertical clearance between crossing trays: bottom of the upper minus top of the lower, m."""
    a,b,x,y,za,zb,_=c; ha,hb=TRAY_H[tray_kind(a)],TRAY_H[tray_kind(b)]
    return round(zb-(za+ha),3) if zb>=za else round(za-(zb+hb),3)
def hump_check():
    """Rise check: the offset lies on a straight part outside the bend legs R + W/2 and outside other DIP_SEG parts of the same tray; top ≤ ceiling − 0.10."""
    out=[]
    for (nm,ax,u0,u1,zz,tr) in HUMP:
        t=[t for t in TRAYS if t[0]==nm][0]; need=BEND_R[tray_kind(nm)]+t[3]/2000
        for (t0,t1) in (tr if isinstance(tr[0],tuple) else (tr,)):
            segs_=[(a,b) for a,b in zip(t[4],t[4][1:]) if (ax=='x')==(abs(a[1]-b[1])<1e-9)]
            ok=False
            for i,(a,b) in enumerate(zip(t[4],t[4][1:])):
                if (ax=='x')!=(abs(a[1]-b[1])<1e-9): continue
                lo,hi=sorted((a[0],b[0]) if ax=='x' else (a[1],b[1]))
                if not (lo-1e-6<=t0 and t1<=hi+1e-6): continue
                # bend legs: vertex-bend at the part ends (not the tray ends)
                lo_b=lo+(need if (i>0 and _is_turn(t[4],i)) else 0); hi_b=hi-(need if (i+2<len(t[4]) and _is_turn(t[4],i+1)) else 0)
                # part end at a tee (start of CuT-0, OT-0 on CuT-1, OT-1): tee leg R + W/2
                ok=(lo_b-1e-6<=t0 and t1<=hi_b+1e-6)
            other=[(d[2],d[3]) for d in DIP_SEG if d[0]==nm and d[1]==ax and d not in HUMP]+[(d[2],d[3]) for d in HUMP if d[0]==nm and d[1]==ax and d[2:4]!=(u0,u1)]
            clash=[o for o in other if t0<o[1]-1e-6 and t1>o[0]+1e-6]
            out.append((nm,ax,(u0,u1),(t0,t1),ok,not clash,round(H-(zz+TRAY_H[tray_kind(nm)]),3)))
    return out
def _is_turn(p,i): 
    a,b,c=p[i-1],p[i],p[i+1]; return (abs(a[0]-b[0])<1e-9)!=(abs(b[0]-c[0])<1e-9)
if __name__=='__main__':
    print('--- rises at crossings')
    for c in crossings(): print('crossing',c,'clearance',cross_gap(c))
    for h in hump_check(): print('rise',h)

# convector heater EK1 of the airlock vestibule — Stiebel Eltron CNS 100 Trend M (203640): 1 kW, 230 V, 450 × 426 × 100 mm (stiebel-eltron.com, Technical datasheet).
# East wall of the vestibule (x 1.86–1.96), y 3.65–4.08, bottom +0.10 m, top +0.55 m above the finished floor; at least 1 m to modules G9, G10 (x 0.24–0.46) (MPTKh catalogue).
# Supply: AUX, group 9, line W9.1; heat losses: heat balance calculation, sheet “Vestibule”.
HEAT=[dict(id='EK1',t='heat',room=4,x=1.86,y=3.65,w=0.10,h=0.426,z0=0.10,z1=0.55,lab='EK1',model='Stiebel Eltron CNS 100 Trend M (203640), 1 kW',group='AUX, group 9')]

# ================= UPS line trays 400 mm, DC trays, lights S34, S35
# UPS line trays PT-UA, PT-UA1, PT-UB, PT-UB1 400 × 50 mm (China version: 13 cables 1×185 D 24.2 mm in one layer, 12 · 24.2 + 27 = 317 mm > 300).
# With 400 mm the PT-UA axis 3.425 would overlap S30, S31 (x 2.65–3.25): axis 3.575 (edges 3.375–3.775, 0.125 m to S30 and S32).
# PT-UB on axis 6.85 (edge 6.65) would overlap S34, S35 (x 6.10–6.70): luminaires S34, S35 moved to x 6.25 (5.95–6.55), clearance 0.10 m;
# switchroom luminaire row pitch 2.85 – 4.20 – 6.25 – 8.30 (illuminance: lighting calculation). UPS line lengths do not change (assert below).
W_UPS_TRAY=400
UPS_DROP['A']=(3.575,cy('UPS-A'))
for l in LIGHTS:
    if l['id'] in ('S34','S35'): l['x']=6.25
_T=[]
for (nm,s_,z,w,p_) in TRAYS:
    if nm in ('PT-UA','PT-UA1'):
        _x,_y=UPS_DROP['A']
        p_=[(_x,cy('MDB-1')),(_x,_y)] if nm=='PT-UA' else [(_x,_y),(_x,Y_UPS_TURN['A']),(cx('SBB-A'),Y_UPS_TURN['A'])]
    if nm.startswith('PT-U'): w=W_UPS_TRAY
    _T.append((nm,s_,z,w,p_))
TRAYS=_T
for _a,_g,_s in (('A','MDB-1','SBB-A'),('B','MDB-2','SBB-B')):
    assert (L_ups_in(_a,_g),L_ups_out(_a,_s))==(LEN[f'{_g}–UPS-{_a}'],LEN[f'UPS-{_a}–SBB-{_a}']),_a
# UPS – battery DC trays. Above the UPS only +2.300 (0.50 m zone above the UPS, top +1.770); above the battery cabinets +2.300 (top entry, 0.30 m above the cabinet at radius 216 mm).
# PT-DA: from the west part of UPS-A (x 3.10, outside PT-UA 3.375) south to y 0.29 (between the wall 0.16 and PT-UA1 0.41), east along the south wall,
#   from x 3.807 at +2.150 (under PT-DB), at x 7.80 north to y 1.00, east through the partition (P12) rising to +2.300 (x 8.150–8.507), above cabinets A1, A2.
# PT-DB: from the west part of UPS-B (x 6.15, outside PT-UB1 6.65) south to y 0.29, east above PT-DA (clearance 0.10 m), at x 7.80 north through the switchroom passage
#   to y 2.98 (between S36 and S37), east above door D4 (P13, bottom +2.300 above the door top +2.200), in the battery room at x 9.85 (0.10 m to S39) north to y 4.30, above cabinets B1, B2.
# Width: Europe 7 cables 1×150 (3 per pole and PE), China 8 (+, N, − and PE for each of 2 SmartLi cabinets) D 21.6 mm: 8 · 21.6 = 173 mm < 200.
# Bending radius 1×150: 10 D = 216 mm; tray bend R 250 mm; bend leg R + W/2 = 0.350 m; S-offset for 0.15 m: 2·√(R·h − h²/4) = 0.357 m.
TRAY_H['LSD']=0.05; BEND_R['LSD']=0.25   # inner tray bend radius 250 mm not less than the 1×150 cable bending radius 10 D = 216 mm
_tk24=tray_kind
def tray_kind(nm): return 'LSD' if nm.startswith('PT-D') else _tk24(nm)
Z_DC=2.30; Z_DC_LOW=2.15
Y_DC=0.29; X_DC={'A':3.10,'B':6.15}; X_DCN=7.80; Y_DCA=1.00; Y_DCB=2.98; X_DCB=9.85; Y_DCB2=4.30; X_DC_END=11.30
TRAYS.append(('PT-DA','BAT A',Z_DC,200,[(X_DC['A'],cy('UPS-A')),(X_DC['A'],Y_DC),(X_DCN,Y_DC),(X_DCN,Y_DCA),(X_DC_END,Y_DCA)]))
TRAYS.append(('PT-DB','BAT B',Z_DC,200,[(X_DC['B'],cy('UPS-B')),(X_DC['B'],Y_DC),(X_DCN,Y_DC),(X_DCN,Y_DCB),(X_DCB,Y_DCB),(X_DCB,Y_DCB2),(X_DC_END,Y_DCB2)]))
SYS_NAME.update({'BAT A':'UPS-A – BAT-A DC lines','BAT B':'UPS-B – BAT-B DC lines'})
_SD=s_len('PT-DA',0.15)                     # 0.357 m
_A0=round(X_DC['A']+BEND_R['LSD']+0.10,3)   # start of the downward offset after the bend: 3.450
_A1=round(X_DCN+BEND_R['LSD']+0.10,3)       # start of the upward offset after the bend: 8.150
DC_LOW=[('PT-DA','x',round(_A0+_SD,3),X_DCN,Z_DC_LOW,(_A0,round(_A0+_SD,3))),('PT-DA','y',Y_DC,Y_DCA,Z_DC_LOW,()),('PT-DA','x',X_DCN,_A1,Z_DC_LOW,(_A1,round(_A1+_SD,3)))]
DIP_SEG=DIP_SEG+DC_LOW
# Penetrations of the switchroom – battery room partition (x 9.24–9.34)
PEN=[('P12','PT-DA, DC lines of side A, BMS A',9.29,Y_DCA,Z_DC,'tray 200 × 50'),
     ('P13','PT-DB, DC lines of side B, BMS B (above door D4)',9.29,Y_DCB,Z_DC,'tray 200 × 50'),
     ('P14','under the raised floor: W5.4–W5.6 (splits SB1–SB3)',9.29,0.60,0.05,'sleeves'),
     ('P15','low-voltage: FAS, GFES, IA D4, CCTV-09',9.29,2.30,2.20,'sleeve')]
# PRV2 before the PT-DA bend (tray 0.03 m from the wall at +2.300): vent in the upper wall zone below the tray, top not above +2.200 (free area 0.107 m²).
KSD_Z={'PRV2':(1.87,2.20)}
def L_dc(a,bat):
    """UPS – battery cabinet line along tray PT-D: drop into the UPS, path along the tray to the cabinet axis, drop into the cabinet (V_DROP), margin K_RES."""
    t=[t for t in TRAYS if t[0]=='PT-D'+a][0]; p=t[4]; xb=cx(bat)
    path=sum(abs(u[0]-v[0])+abs(u[1]-v[1]) for u,v in zip(p,p[1:]))-abs(X_DC_END-xb)
    return ceil((V_DROP+path+V_DROP+(Z_DC-Z_DC_LOW)*2*(a=='A'))*K_RES)
DC_LEN={(a,b):L_dc(a,b) for a in ('A','B') for b in (f'BAT-{a}1',f'BAT-{a}2')}
if __name__=='__main__':
    print('--- UPS – battery lines',DC_LEN)
