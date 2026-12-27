# Sheet 03(13), INTACH and Reminiscences of Imperial Delhi. Post-registration world coordinates.
section('28  ·  Shah Burj | emperor’s tower')
roofslate=mat('Burnished roof plaster','655952',6,2.17,.47)
def ring_floor(z,R,r,h,mt):
 for i in range(8):
  def p(k,d,e):return d*cos((k+.5)*pi/4),d*sin((k+.5)*pi/4),z+e
  for e in [0,h]:face(mt,p(i,R,e),p(i+1,R,e),p(i+1,r,e),p(i,r,e))
  for d in [r,R]:face(mt,p(i,d,0),p(i+1,d,0),p(i+1,d,h),p(i,d,h))
def lotuspost(x,y,z,H,scale):
 def stack(m,prof,n=32,fold=0):
  lat(m,x,y,z,[(r*scale,h*H) for r,h in prof],n,fold)
 stack(w,[(0,0),(.42,0),(.42,.042),(.34,.061),(.33,.091),(.38,.11),(.31,.124),(.24,.152)],16)
 stack(pearl,[(.24,.15),(.245,.176),(.331,.219),(.373,.31),(.35,.402),(.291,.502),(.203,.652),(.181,.84),(.202,.865)],48,.062)
 stack(w,[(.22,.84),(.256,.85),(.235,.887),(.37,.941),(.42,.96),(.42,1),(0,1)],16)
 for hh,rr in [(.12,.35),(.169,.276),(.84,.24),(.874,.26),(.949,.407)]:
  stack(iv,[(rr,hh-.012),(rr+.024,hh),(rr,hh+.012)],24)
def crown():
 start('Shah Burj | drum and vaulted gallery')
 # octagonal brick and stone shaft, deep openings, segmented terrace cornices
 R=8.54;edge=R*cos(pi/8);span=2*R*sin(pi/8)
 for floor,(z,Z) in enumerate([(.96,6.48),(6.48,11.92),(11.92,16.88)]):
  H=Z-z
  for i in range(8):
   mark=len(F)
   if floor<2:
    angle=i*pi/4
    doorway(w if floor else b,0,-edge+.34,z,span+.11,H-.22,2.74,2.33,1.48,.88,0,True)
    if not (i==0 and floor==0):
     box(w,0,-edge+.21,z,2.91,.35,.58)
     for k in range(10):cyl(iv,(k-4.5)*.276,-edge+.21,z+.58,.048,.52,8)
     box(w,0,-edge+.21,z+1.1,2.81,.42,.084)
    for s in (-1,1):
     frame(iv if floor else c,2.28*s,-edge-.153,z+.24,1.31,H-.93,.08,.106)
     frame(w,2.28*s,-edge+.81,z+.29,1.26,H-.96,.074,.19)
    if i in [1,3,5,7]:
     for s in [-1,1]:
      box(w,s*2.44,-5.79,z,1.56,2.29,H-.23)
      frame(iv,s*2.51,-4.621,z+.27,1.23,3.73,.065,.121)
   else:
    for side in [-1,1]:
     x=side*span/4
     arch(w,x,-edge,z,span/2-.47,2.76,1.26,H-.29,.45,7,iv)
     box(w,x,-edge,z,span/2,.34,.63)
     frame(iv,x,-edge-.195,z+.092,2.59,.43,.046,.077)
     box(w,x,-edge,z+.61,span/2,.47,.11)
    for x in (-span/2,0):
     lotuspost(x,-edge,z,2.79,.742)
     box(w,x,-edge,z+2.76,.49,.49,H-3.03)
    for k in range(8):
     x=(k-3.5)*span/8
     rod(w,(x,-edge,z+3.98),(x,-edge-.83,Z-.29),.093,.062,6)
   rot(mark,r=i*pi/4)
  for h0,rad,t,m in [(-.49,8.75,.163,iv),(-.336,9.18,.159,w),(-.177,9.25,.119,pearl),(-.058,8.66,.062,w)]:
   ring_floor(Z+h0,rad,2.04,t,m)
  for k in range(32):
   j=len(F);step=H/32
   box(rd if floor==0 else ma,1.069,0,z+k*step,1.93,.394,step)
   rot(j,r=k*tau/32)
  for k in range(27):
   def pt(j,h):return 2.21*cos(j*tau/32),2.21*sin(j*tau/32),Z+h
   rod(w,pt(k+2,0),pt(k+2,.86),.053,n=6)
   rod(w,pt(k+2,.86),pt(k+3,.86),.062,n=8)
  for i in (1,3,5,7):
   put('Floor cushions',501+4.19*cos(i*pi/4),323+4.19*sin(i*pi/4),z+.017,i*pi/4-D,.75)
   if floor<2:put('Pendant | glass and brass',501+3.39*cos(i*pi/4),323+3.39*sin(i*pi/4),Z-2.32)
 cyl(w,0,0,.96,.33,16.14,24)
 for i in range(8):
  j=len(F)
  box(w,0,-7.82,16.87,6.56,.37,.91)
  box(iv,0,-7.82,17.78,6.67,.44,.103)
  for k in [-1,1]:
   frame(iv,k*1.57,-8.031,17.04,2.97,.55,.056,.081)
  rot(j,r=i*pi/4)
 # Link from terrace to projecting east range, and real threshold over the river walk.
 box(a,0,-9.76,-.36,5.14,4.39,1.231)
 box(ma,0,-9.76,.871,5.17,4.39,.092)
 stepcourt(0,-11.81,.96,4.28,5)
 put('Shah Burj | drum and vaulted gallery',501,323)
 start('Shah Burj | open cupola')
 for i in range(8):
  j=len(F);s=5.53*tan(pi/8)
  for k in [-1,1]:
   arch(w,k*s*.5,-5.53,0,s-.374,2.54,1.06,4.04,.317,7,iv)
  for x in [-s,0]:
   lotuspost(x,-5.53,0,2.56,.69)
   box(w,x,-5.53,2.48,.39,.427,1.56)
  rot(j,r=i*pi/4)
 for z,r,h,mt in [(3.92,6.17,.19,w),(4.11,6.65,.138,iv),(4.248,6.72,.11,w),(4.358,5.97,.66,rose),(5.018,5.99,.14,b)]:
  ring_floor(z,r,4.73,h,mt)
 # Parabolic section with a low shoulder and continuous soffit.
 for rad,height,mt in [(5.441,4.38,w),(5.187,4.11,pearl)]:
  i=len(F)
  lat(mt,0,0,5.145,[(rad*cos(j*pi/56),height*sin(j*pi/56)) for j in range(29)],96)
  smooth[id(F)].append((i,len(F)))
 lat(pearl,0,0,4.2,[(4.31,0),(4.67,.31),(5.21,.93),(5.46,.93)],80)
 lat(iv,0,0,9.231,[(1.88,0),(1.27,.21),(.49,.42),(.37,.56)],48,.117)
 fin(0,0,9.68,1.97)
 for fi,poly in enumerate(F):
  F[fi]=tuple((u,v,z+1.18*min(1,max(0,z/2.56))) for u,v,z in poly)
 put('Shah Burj | open cupola',501,323,16.88)
def roofskins():
 start('Headworks | whaleback roofs and brackets')
 for sign in [-1,1]:
  X=486+sign*8.97
  box(w,X,305.21,6.603,6.39,8.47,.997)
  for i in range(3):
   box(w if i!=1 else iv,X,305.21,7.6+.125*i,6.47+.12*i,8.55+.12*i,.127)
  def curve(u,v):
   return X+3.14*u,305.21+4.16*v,7.971+1.536*((1-u*u)*(1-v*v))**.625
  j=len(F)
  for u in range(-22,22):
   for v in range(-24,24):face(roofslate,curve(u/22,v/24),curve((u+1)/22,v/24),curve((u+1)/22,(v+1)/24),curve(u/22,(v+1)/24))
  smooth[id(F)].append((j,len(F)))
  for i in range(3):
   x=486+sign*(2.32+i*4.64)
   lotuspost(x,300.59,1,2.4,1.06)
   for s in [-1,1]:
    if 2.12<abs(x+s*.834-486)<11.27:frame(iv,x+s*.834,300.244,4.83,1.07,.727,.044,.101)
  for i in range(19):
   x=486+sign*(.324+i*.631)
   if x<489.15 and x>482.85:continue
   rod(w,(x,300.33,5.61),(x,299.24,5.91),.081,.041,6)
 # Projecting edge and drip bands are lofted with the cornice.
 put('Headworks | whaleback roofs and brackets')
crown()
roofskins()
