# Interior joinery, stone lattices, cusped vaults and pavements.
def cellcap(X,Y,Z,wx,wy,rad,rise,skin=w,cap=w,light=False,gilt=False):
 # Square to dodecagon, then to the round spring of the dome.
 n=72;old=None
 for u,H in [(0,-.55),(.16,-.49),(.45,-.19),(.84,.06),(1,.24)]:
  row=[]
  for j in range(n):
   t=tau*j/n;c0=cos(t);s0=sin(t)
   far=min(wx*.5/max(.00001,abs(c0)),wy*.5/max(.00001,abs(s0)))
   q=far*(1-u)+rad*.746*u
   row.append((X+q*c0,Y+q*s0,Z+H))
  if old:
   for k in range(n):face(pearl if k%3 else skin,old[k-1],old[k],row[k],row[k-1])
  old=row
 for h0,ext in [(-.13,.866),(.04,.77),(.197,.738)]:
  lat(silvergold if gilt else iv,X,Y,Z+h0,[(rad*ext,0),(rad*ext-.035,.036),(rad*ext-.035,.073),(rad*ext,.095)],n)
 for j in range(n):
  t=j*tau/n;u=t+tau/n
  def end(t):
   rmax=min(wx*.5/max(1.e-6,abs(cos(t))),wy*.5/max(1.e-6,abs(sin(t))))
   return (X+rmax*cos(t),Y+rmax*sin(t),Z+.19)
  def ring(t,s):return (X+rad*.746*cos(t),Y+rad*.746*sin(t),Z+s)
  face(skin,ring(t,.19),end(t),end(u),ring(u,.19))
  if j%3==0 and not light:
   for k in range(8):
    def rib(v):
     a0=pi*.5*v/14
     return X+rad*.742*cos(t)*sin(a0),Y+rad*.742*sin(t)*sin(a0),Z+rise*(.118+.676*cos(a0))
    rod(silvergold if gilt else iv,rib(6+k),rib(7+k),.012,n=4)
 if not light:
  kupola(cap,X,Y,Z,rad,rise,32 if cap==cu else 0,True,2)
  lat(silvergold if gilt else w,X,Y,Z+rise*.753,[(.016,0),(.072,.03),(.127,.085),(.222,.116)],16,.13)
 else:
  # Hammam lantern with an actual opening. Sun can enter through the oculus.
  profile=[(.746*cos(k*pi/29)*rad,.19+rise*sin(k*pi/29)) for k in range(14)]
  i=len(F);lat(skin,X,Y,Z,profile,n)
  smooth[id(F)].append((i,len(F)))
  lat(w,X,Y,Z,[(rr+.17,h+.13) for rr,h in profile],n)
  rr,h=profile[-1];lat(iv,X,Y,Z+h,[(rr,0),(rr,.31),(rr+.24,.31),(rr+.24,.15)],32)
  for theta in (0,D):
   j=len(F);rod(g,(-rr,0,.21),(rr,0,.21),.019,n=5);rot(j,X,Y,theta,Z+h)
def doorway(m,x,y,z,width,H,opening=1.52,under=2.01,rise=1.01,d=.46,angle=0,extra=False):
 j=len(F)
 for k in [-1,1]:
  b0=(width-opening)/2
  box(m,k*(opening+b0)/2,0,0,b0+.018,d,H)
  for s in (-1,1):
   box(iv if m==w else b,k*(opening+.11)/2,s*d/2,.02,.143,.119,under)
   for zz in [.05,under-.103]:box(m,k*(opening+.11)/2,s*d/2,zz,.266,.21,.116)
   if b0>.9:frame(iv if m==w else b,k*(opening+b0)/2,s*(d*.5+.024),.23,b0-.37,H-.498,.047,.043)
 arch(m,0,0,0,opening,under,rise,H,d,7 if extra else 0,iv if m==w else c,False,extra)
 rot(j,x,y,angle,z)
def stonepanel(x,y,z,W,H,r=0,rich=False):
 j=len(F)
 for t,depth,mt in [(0,.042,w),(.052,.062,iv),(.094,.053,w),(.142,.028,ja)]:
  frame(mt,0,-depth,t,W-2*t,H-2*t,.022 if mt!=w else .057,.067)
 if rich:bouquet(0,-.082,.24,min(W*.92,H-.38),int(17*x)%3)
 rot(j,x,y,r,z)
def star_tile(x,y,z,r,m1,m2,N=8):
 for j in range(2*N):
  a=j*pi/N;b0=(j+1)*pi/N
  def p(t,l):return x+l*cos(t),y+l*sin(t),z
  outer=r*(.57 if j%2 else 1);nxt=r*(1 if j%2 else .57)
  face(m1,p(a,outer*.797),p(a,outer),p(b0,nxt),p(b0,nxt*.797))
  face(m2,p(a,outer*.79),p(b0,nxt*.79),(x,y,z+.001))
def tileborder(x,y,z,W,L,r=0):
 j=len(F)
 for sign in (-1,1):
  for offset,d,mt in [(0,.033,ja),(.048,.013,ruby),(.26,.016,ja),(.304,.041,ja)]:
   box(mt,(W/2-offset)*sign,0,.001,d,L-2*offset,.008)
   box(mt,0,(L/2-offset)*sign,.001,W-2*offset,d,.008)
  for i in range(1,int(W/.4)):
   X=(i/int(W/.4)-.5)*W;Y=(L/2-.15)*sign
   face(la,(X-.17,Y,.006),(X,Y+.072,.006),(X+.17,Y,.006),(X,Y-.072,.006))
  for i in range(1,int(L/.4)):
   Y=(i/int(L/.4)-.5)*L;X=(W/2-.15)*sign
   face(ruby,(X,Y-.17,.006),(X+.072,Y,.006),(X,Y+.17,.006),(X-.072,Y,.006))
 rot(j,x,y,r,z)
def clerestory(x,y,z,W,height,r=0,N=9,mt=w):
 j=len(F)
 frame(mt,0,0,0,W,height,.062,.144)
 step=(W-.12)/N;rows=max(2,round((height-.12)/step));v=(height-.12)/rows
 for i in range(N):
  X=(i+.5-N/2)*step
  for iy in range(rows):
   Z=.06+(iy+.5)*v
   for k in [-1,1]:
    for s in [-1,1]:rod(mt,(X+step*k*.5,0,Z),(X,0,Z+v*s*.5),min(.02,step*.068),n=4)
 rot(j,x,y,r,z)
def fountain(x,y,z,radius,mt=ma,circ=16):
 lat(mt,x,y,z,[(0,0),(radius,0),(radius,.082),(radius-.052,.112),(radius-.05,.192),(radius,.22),(radius,.267),(radius-.165,.267),(radius-.2,.121),(0,.121)],circ)
 cyl(water,x,y,z+.128,radius-.177,.058,circ)
 lat(silvergold,x,y,z+.169,[(.116,0),(.092,.095),(.062,.14),(.122,.22),(.055,.26)],12)
 for j in range(6):
  def q(t):return (x+.46*radius*t*cos(j*pi/3),y+.46*radius*t*sin(j*pi/3),z+.411+.61*t-.84*t*t)
  for k in range(8):rod(water,q(k/8),q((k+1)/8),.011,.009,4)
def chajja(x,y,z,W,T,m=w):
 for zz,en,t,mt in [(0,.07,.241,m),(.241,.46,.161,m),(.402,1.03,.14,m),(.542,1.12,.082,iv if m==w else c)]:
  box(mt,x,y,z+zz,W+en,T+en,t)
 for s in [-1,1]:
  for k in range(round(T/.69)):
   Y=y+T*((k+.5)/round(T/.69)-.5)
   rod(m,(x+s*(W*.5-.05),Y,z-.34),(x+s*(W*.5+.41),Y,z+.41),.08,.061,6)
  box(m,x+s*(W*.5-.19),y,z+.621,.38,T,.56)
  box(m,x,y+s*(T*.5-.19),z+.621,W,.38,.56)
def stepcourt(x,y,z,span,n=7,angle=0):
 p=len(F)
 for i in range(n):
  H=z*(i+1)/(n+1)
  box(b,0,(i-n)*.344,-.09,span-.002*i,.351,H+.07)
  box(w,0,(i-n)*.344-.014,H-.02,span+.092,.381,.052)
 rot(p,x,y,angle)
start('Folded brocade')
for sign in [-1,1]:
 for j in range(17):
  for k in range(10):
   def clothpoint(u,v):
    return sign*(1.5-u*(.22+1.28*v**3+.29*(1.-v)**2)),.053*cos(18*u+v*3)+.071*sin(4*v),v*3.2+.052*cos(12*u)*(1.-v)-.23*v*sin(1.55*u)
   face(g if j in (0,16) or k==0 else redcloth,clothpoint(j/17,k/10),clothpoint((j+1)/17,k/10),clothpoint((j+1)/17,(k+1)/10),clothpoint(j/17,(k+1)/10))
 rod(cu,(sign*1.21,-.129,1.17),(sign*1.5,-.129,1.11),.028,n=8)
start('Trellis | pierced octagons')
clerestory(0,0,0,1.51,2.42,0,7)
for k in range(4):
 for j in range(6):
  for i in range(8):
   def p(t):return (k*.339-.509+.098*cos(t*pi/4),-.021,j*.367+.294+.098*sin(t*pi/4))
   rod(pearl,p(i),p(i+1),.012,n=4)
start('Pendant | glass and brass')
lat(cu,0,0,0,[(0,-.08),(.137,0),(.206,.085),(.138,.259),(.194,.36),(.092,.377)],16,.108)
for i in range(8):
 t=i*pi/4
 rod(g,(.16*cos(t),.16*sin(t),.08),(.11*cos(t),.11*sin(t),.4),.013,n=5)
rod(cu,(0,0,.39),(0,0,1.86),.014,n=6)
start('Floor cushions')
box(car,0,0,0,2.82,2.03,.043)
for k in [-1,1]:
 oval(redcloth,k*.91,.1,.16,.41,.57,.134,14)
 rod(g,(k*.91,-.386,.226),(k*.91,.54,.226),.024,n=7)
rod(silk[8],(-1.23,.841,.23),(1.23,.841,.23),.201,n=24)
for k in [-1,1]:oval(silk[8],k*1.23,.841,.23,.05,.201,.201,14)
for k in [-1,1]:
 for j in range(4):rod(g,(k*(1.11-.048*j),.84,.23),(k*(1.12-.048*j),.84,.23),.204,n=16)
