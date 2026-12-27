section('03  ·  Chhatta Chowk')
start('Bazaar bay')
for sign in [-1,1]:
 y=sign*4.19
 box(iv,0,sign*8.1,0,4.38,.45,8.6);box(rd,0,sign*6,.01,4.38,4.1,.4)
 box(a,-1.97,sign*6,0,.45,4,8.25)
 arch(c,0,y,.4,3.87,2,1.37,4,.57,0,iv)
 box(b,0,y,4.33,4.38,.87,.22);box(iv,0,sign*6,4.54,4.38,4,.22)
 arch(iv,0,y,4.74,3.85,1.13,1.64,3.4,.55,7,b)
 box(b,0,y,4.72,4.35,.5,.51)
 for j in range(13):box(c,j*.3-1.8,y,5.2,.11,.2,.51)
 box(b,0,y,5.65,4.35,.41,.12)
 for row in range(3):
  box(wood,0,sign*7.38,1+row*.72,3.8,.82,.09)
  for k in range(8):
   cyl(pick(silk),k*.45-1.58,sign*7.3,1.09+row*.72,.18,R(.21,.63),8)
 box(wood,0,sign*5.22,.41,3.23,.87,.6)
 for k in range(5):
  x=k*.6-1.2
  for j in range(4):box(pick(silk),x,sign*5.2,1.01+j*.085,.55,.74,.079)
 for k in [-1,1]:
  x=k*1.44
  lat(cu,x,sign*4.49,.41,[(.16,0),(.32,.25),(.36,.5),(.19,.69),(.18,.8),(.22,.84)],12)
arch(sc,-1.97,0,0,8,7.97,3.71,12.18,.45,0,b,True)
pts=path(8.32,3.89)
for (u,v),(U,V) in zip(pts,pts[1:]):face(sc,(-2.19,u,8+v),(2.19,u,8+v),(2.19,U,8+V),(-2.19,U,8+V))
box(a,0,0,12.13,4.38,16,.46)
cyl(g,0,0,7.23,.025,4.8,6);oval(g,0,0,7.1,.21,.21,.41)
for i in range(16):put('Bazaar bay',11+i*4.375+(9 if i>=8 else 0))
start('Axial road')
box(rd,83,0,-.086,150,18,.12);box(rd,168,-29,-.08,32,650,.12)
box(ma,168,0,.04,24,24,.06);box(water,168,0,.101,21,21,.06)
for k in [-1,1]:
 for u in [-1,1]:box(w,168+10.7*k,5.2*u,.1,.4,10.5,.38);box(w,168+5.2*u,10.7*k,.1,10.5,.4,.38)
box(rd,168,0,.19,25,4,.21)
put('Axial road')
start('Arcade')
box(a,-2.65,0,0,.7,.75,5.13);box(b,-2.65,0,0,1,.96,.52)
arch(a,0,0,0,4.67,2.51,1.89,5.13,.65,7,c)
box(b,0,2,5.12,5.37,6,.39);box(iv,0,4.5,0,5.37,.37,5.25)
box(c,0,0,5.5,5.37,.48,.45)
for i in range(7):batt(b,-2.28+i*.76,0,5.92,.69,.69,.32)
def arcade(x,y,u,v):line('Arcade',(x,y),(u,v),5.33)
for k in [-1,1]:
 arcade(181,78*k,353,78*k) if k<0 else arcade(353,78,181,78)
 arcade(181,k*13,181,k*78);arcade(353,k*29,353,k*78)
 arcade(145,k*16,145,k*290);arcade(181,k*83,181,k*281)
 arcade(85,k*78,150,k*78)
section('04  ·  Naubat Khana')
start('Drum house')
for k in [-1,1]:
 box(a,k*8.6,0,0,10.8,13,12)
 for side in [-1,1]:
  for x in [5.5,9.3,12.48]:
   xx=k*x;y=side*6.58;box(b,xx,y,.6,3,.32,11)
   for z in (1,6.3):
    box(dk,xx,y+side*.19,z,2.44,.09,4.51)
    arch(c,xx,y+side*.34,z,2.44,2.73,1.45,4.57,.34,7,iv)
    box(b,xx,y+side*.4,z,2.5,.27,.59)
  for z in [5.73,11.5]:box(c,k*8.6,side*6.9,z,11,1.24,.34)
 box(b,k*3.31,-6.62,0,.69,.65,13.83)
arch(a,0,0,0,6.4,6.2,3.68,13.56,13.4,0,iv)
box(b,0,0,11.97,30,15,.48);box(c,0,0,13.56,7.75,14.55,.35)
for k in range(32):batt(b,k*.86-13.32,-6.58,12.45,.8,.96,.39)
put('Drum house',221,0,0,-D)
def pier(name,m,h,d,rich=False):
 start(name)
 if rich:
  box(w,0,0,0,d,d,h)
  for sign in [-1,1]:
   for side in [0,1]:
    j=len(F)
    for z,H,mt in [(.39,1.48,fl),(2.04,1.25,fl),(3.57,h-3.86,sc)]:
     if H<.1:continue
     box(mt,0,-d*.5-.012,z,d*.83,.035,H,True)
     for off,mt2 in [(0,g),(.066,w),(.119,g)]:frame(mt2,0,-d*.5-.04,z+off,d*.88-off*1.2,H-2*off,.022,.045)
    rot(j,r=side*D+(pi if sign<0 else 0))
  for u in [-1,1]:
   for v in [-1,1]:cyl(w,u*d*.48,v*d*.48,0,.07,h,10)
 else:
  lat(m,0,0,0,[(d*t,h*z) for t,z in [(.63,0),(.63,.065),(.53,.08),(.51,.15),(.47,.17),(.42,.74),(.46,.81),(.55,.85),(.58,.89),(.68,.92),(.7,1)]],12)
 for z,k,H,mt in [(0,1.29,.19,m),(.19,1.2,.095,m),(.295,1.1,.062,g),(.35,1.06,.047,m),(h-.47,1.08,.09,g),(h-.32,1.18,.11,m),(h-.206,1.22,.049,g),(h-.155,1.3,.16,m)]:
  box(mt,0,0,z,d*k,d*k,H)
def hall(name,X,Y,n,q,W,T,H,m,level,royal=False,public=False):
 section(name)
 p=name+' | shaft';d=1.18 if royal else (1.1 if public else .69);h=H*.577
 if royal:detailedPier(p,d,H,h,0)
 else:pier(p,m,h,d,False)
 if not royal:box(m,0,0,h-.005,d+.02,d+.02,H-h+.012)
 box(g if royal else m,0,0,h+.02,d*1.23,d*1.23,.116)
 box(m,0,0,H-.33,d*1.31,d*1.31,.31)
 L=(W-d)/n;B=(T-d)/q
 for t,span in enumerate([L,B]):
  start(name+' | arch '+str(t))
  W0=span-d
  if royal:
   carved(w,W0,d*.91,h,H-h-.58,H,True)
   for sign in [-1,1]:
    for v in [-1,1]:
     xx=v*W0*.336;zz=H-.53
     for r,mt,dep in [(.29,g,.018),(.23,la,.03),(.173,g,.05)]:
      y=sign*(d*.455+dep)
      for k in range(16):
       u=k*pi/8;U=u+pi/8
       face(mt,(xx,y,zz),(xx+cos(u)*r,y,zz+sin(u)*r),(xx+cos(U)*r,y,zz+sin(U)*r))
  elif public:carved(m,W0,d*.78,h,H-h-.55,H,False)
  else:carved(m,W0,d*.76,h,H-h-.49,H,False,9)
  # continuous spring block above the capital
  box(m,0,0,H-.28,span,d,.28)
  for s in [-1,1]:box(g if royal or public else m,0,s*d*.49,H-.36,span,.083,.095)
 for i in range(n+1):
  for j in range(q+1):
   x=X+(j-q/2)*B;y=Y+(i-n/2)*L
   put(p,x,y,level)
   if i<n:put(name+' | arch 0',x,y+L/2,level,D)
   if j<q:put(name+' | arch 1',x+B/2,y,level)
 start(name)
 floor=rd if public else ma
 box(m,X,Y,-.1,T+3,W+3,level+.08);box(floor,X,Y,level-.02,T+3.08,W+3.08,.02)
 for k in range(6):
  box(m,X-T/2-1.51-k*.4,Y,-.09,.81,10-.004*k,.09+level*(6-k)/7)
 roof=level+H
 box(tile if royal or public else iv,X,Y,roof,T+.53,W+.53,.23)
 for j in range(q):
  for i in range(n):
   x=X+(j+.5-q/2)*B;y=Y+(i+.5-n/2)*L
   for u in [-1,1]:
    box(g if royal else c,x+u*(B/2-.19),y,roof-.114,.19,L,.12)
    box(g if royal else c,x,y+u*(L/2-.19),roof-.115,B,.19,.12)
   if royal:
    cyl(si,x,y,roof-.13,.55,.14,16);cyl(g,x,y,roof-.17,.37,.11,16);oval(g,x,y,roof-.21,.18,.18,.16)
 for z,k,hh,mt in [(0,.5,.19,m),(.19,1.46,.23,m),(.42,2.45,.17,m),(.59,2.53,.067,g if royal else m),(.66,.14,.39,m)]:
  box(mt,X,Y,roof+z,T+k,W+k,hh)
 for k in [-1,1]:
  box(m,X+k*T/2,Y,roof+1,.32,W,.62);box(m,X,Y+k*W/2,roof+1,T,.32,.62)
  for v in [-1,1]:
   if royal:kiosk(w,X+k*(T/2-1.2),Y+v*(W/2-1.2),roof+1.04,1.6)
  for i in range(round(W/.81)):
   y=Y-W/2+.38+i*.81
   rod(m,(X+k*(T/2-.09),y,roof-.48),(X+k*(T/2+1.11),y,roof+.46),.118,.086,4)
 if not public:box(water,X,Y,level+.009,1.39,W+3,.024)
 else:box(a,X+T/2,Y,level,.5,W,H)
 put(name)
hall('05  ·  Diwan i Am',344,0,9,3,57,21,7.69,b,1.24,False,True)
start('Bengal throne balcony')
box(w,350.8,0,1.24,6.6,8,2.18);box(w,350,0,3.4,6.96,8.6,.26)
for i in range(-3,4):
 box(w,347.45,i*1.05,1.53,.16,1,1.65,True)
 for j in range(3):box(w,354.19,i*1.07,3.65+j*1.46,.19,1.06,1.45,True)
for k in [-1,1]:
 for x in [347,350,353]:
  cyl(w,x,k*3.61,3.63,.195,3.65)
  for z in [3.64,6.88]:cyl(g,x,k*3.61,z,.285,.24)
for i in range(32):
 y=-4.45+i*.278
 def corn(u):return 7.15+1.08*cos(u*pi/9)
 for x in [346.29,353.82]:face(g,(x,y,corn(y)),(x,y+.28,corn(y+.28)),(x,y+.28,corn(y+.28)+.17),(x,y,corn(y)+.17))
 face(w,(346.3,y,corn(y)),(354,y,corn(y)),(354,y+.28,corn(y+.28)),(346.3,y+.28,corn(y+.28)))
box(car,340,0,1.244,14,7.2,.018);box(w,345,0,1.26,1.96,3.43,.66)
put('Bengal throne balcony')

hall('07  ·  Rang Mahal',453,0,7,3,46,18,5.92,w,1.15,True)
hall('08  ·  Khas Mahal',453,43,5,3,23,17.5,6.22,w,1.15)
hall('09  ·  Mumtaz Mahal',453,-149,5,5,22,20.3,5.86,iv,1.15)
start('Baths and retreats')
cyl(ma,453,0,1.18,4,.12,32);cyl(water,453,0,1.31,3.56,.035,32)
for y,L in [(-77,120),(66,132),(210.68,145.36)]:
 box(ma,453,y,.03,2,L,.99);box(water,453,y,1.024,1.4,L,.035)
for y in (0,):
 for k in [-1,1]:box(car,449.39,y+5.35*k,1.159,2.55,4.69,.015)
put('Baths and retreats')
put('River burj',466,323);put('Red bastion',466,-279,-8)
