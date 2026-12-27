# A spandrel is lofted between a cusped opening and its enclosing rectangle.
# Each moulding follows a separate offset on front and back of the intrados.
def ogee(span,rise,lobes,steps):
 pts=[]
 for j in range(lobes+1):
  a=j*pi/lobes
  pts.append((-cos(a)*span*.5,rise*sin(a)*(1-.24*abs(cos(a)))))
 result=[]
 for j in range(lobes):
  x,z=pts[j];X,Z=pts[j+1];dx=X-x;dz=Z-z
  for k in range(steps):
   a=pi*k/steps;t=(1-cos(a))*.5
   h=.245*sin(a) if lobes>1 else 0
   result.append((x+dx*t-dz*h,z+dz*t+dx*h))
 result.append(pts[-1]);return result
def carved(m,width,depth,spring,rise,top,royal=False,lobes=9):
 # local axis horizontal X, opening along Y
 pts=ogee(width*.955,rise*.958,lobes,10)
 pts=[(max(-width*.499,min(width*.499,u)),v) for u,v in pts]
 L=len(pts)-1
 for s in [-1,1]:
  prev=None
  for scale,push,mt in [(1,-depth*.5,m),(1,-.103,m),(1.003,-.062,m),(1.011,-.033,m),(1.019,-.012,m),(1.026,.009,cu if royal else iv if m==w else c),(1.043,.019,g if royal else iv if m==w else c),(1.054,.01,m),(1.07,.053,m),(1.078,.062,m),(1.086,.057,m),(1.096,.033,m),(1.107,.012,cu if royal else m),(1.12,.002,m)]:
   ring=[(u*scale,s*(depth/2+push),spring+h*scale) for u,h in pts]
   if prev:
    for i in range(L):face(mt,prev[i],prev[i+1],ring[i+1],ring[i])
   prev=ring
  # fan spans radially to the corners, avoiding folded faces around the lobes
  rim=[]
  lim=width/2+.13
  for i in range(L+1):
   t=i/L
   X=max(-lim,min(lim,(t-.5)*4*lim))
   H=spring+(top-spring)*min(t*4,(1-t)*4,1)
   rim.append((X,s*depth/2,H))
  for i in range(L):
   face(m,prev[i],prev[i+1],rim[i+1],rim[i])
  if royal:
   for sign in [-1,1]:
    x=sign*width*.383;z=top-.43
    rosette(x,s*(depth*.5+.012),z,min(.198,width*.072),s)

   for z,t,mt in [(top-.067,.067,cu),(top-.15,.085,w),(top-.203,.039,g)]:
    box(mt,0,s*depth/2,z,width+.26,.085,t)
def rosette(x,y,z,r,sign):
 for k in range(12):
  t=k*tau/12
  def xy(u,v,p):return (x+r*(u*cos(t)+v*sin(t)),y+sign*p,z+r*(u*sin(t)-v*cos(t)))
  for s in [-1,1]:
   face(cu if s<0 else g,xy(.09,0,.02),xy(.59,.157*s,.007),xy(.97,0,.002),xy(.52,0,.037))
 oval(ja,x,y+sign*.024,z,r*.17,.021,r*.17,8)
def scallop(m,x,y,z,depth,h,wid):
 for i in range(9):
  u=(i-4)*wid/9;t=wid*.047
  for s in [-1,1]:
   face(m,(x+u,y,z),(x+u+t*s,y,z+h*.69),(x+u,y,z+h),(x+u,y-depth,z+h*.56))
def leafstone(x,y,z,u,v,L,mt,fold=.008):
 X=x+u;Z=z+v;D=hypot(u,v);dx=L*v/D;dz=-L*u/D
 for sign in [-1,1]:
  face(mt,(x,y,z),(x+.47*u+sign*dx,y,z+.47*v+sign*dz),(X,y,Z),(x+.53*u,y-fold,z+.53*v))
def bouquet(x,y,z,size,v):
 for s in [-1,1]:
  for j in range(3):
   if j==0 and s<0:continue
   def P(t):
    return (x+s*size*((.06+j*.098)*sin(t*2.04)+.07*sin(t*5.1+j*.28)),y,z+t*(.83-.132*j)*size)
   for i in range(10):
    rod(ja,P(i/10),P((i+1)/10),.0045,.004,4)
    if i in [2,4,7]:
     xx,yy,zz=P(i/10)
     leafstone(xx,yy,zz,s*size*(.12 if i==2 else .077),size*.087,.022,ja if j!=2 else olive)
   X,Y,Z=P(1)
   for i in range(8):
    t=i*pi/4+j*.24
    leafstone(X,Y-.004,Z,.069*size*cos(t),.084*size*sin(t),.021,[stone1,stone2,stone3][(v+j)%3],.004)
   oval(g,X,Y-.012,Z,.014,.008,.014,6)
olive=mat('Serpentine','64734a');stone1=mat('Agate','933428',6,.35,.29);stone2=mat('Coral','c66845',6,.39,.39);stone3=mat('Azurite','344761',6,.35,.32)
def detailedPier(name,d,H,h,var):
 start(name)
 # Continuous load path through all layers
 box(w,0,0,0,d-.098,d-.098,H)
 for z,k,L,mt in [(0,.12,.095,w),(.095,.094,.055,w),(.15,.052,.043,iv),(.193,.033,.058,w),(.251,.014,.152,w),(.403,.035,.047,w),(.45,.022,.036,iv),(.486,.01,.028,w),(1.65,.003,.062,w),(1.712,.01,.014,cu),(1.726,.002,.075,w),(h-.42,.03,.083,w),(h-.33,.055,.237,w),(h-.093,.092,.052,w),(h-.041,.133,.075,w),(h+.034,.156,.09,w),(h+.125,.039,H-h-.126,w),(H-.19,.107,.187,w)]:
  box(mt,0,0,z,d+2*k,d+2*k,L)
 for sign in [-1,1]:
  for v in [-1,1]:
   x=(d*.5-.055)*sign;y=(d*.5-.055)*v
   lat(w,x,y,0,[(.079,.46),(.088,.54),(.081,.59),(.074,1.62),(.091,1.67),(.074,1.77),(.061,h-.48),(.091,h-.41)],12)
 for k in range(4):
  j=len(F);y=-d/2+.044
  for base,height in [(.51,1.12),(1.831,h-2.325)]:
   for inset,depth,t,mt in [(0,.015,.043,w),(.035,.026,.013,iv),(.049,.037,.023,w),(.075,.024,.009,cu),(.124,.019,.011,ja if base<1 else iv),(.151,.024,.021,w)]:
    frame(mt,0,y-depth,base+inset,d-.173-2*inset,height-2*inset,t,.023)
   if base<1:
    bouquet(0,y-.017,base+.203,.795,var)
    for x in [-1,1]:
     for i in range(9):
      zz=base+.153+i*.105;u=x*(d*.5-.186)
      leafstone(u,y-.019,zz,.021*x,.041,.014,stone1 if i%2 else ja,.003)
   else:
    for x in [-1,1]:
     for i in range(9):
      p=lambda t:(x*(d*.264-.185*t+.057*sin(6.27*t)),y-.029,base+height-.233-.211*t*t)
      rod(w,p(i/9),p((i+1)/9),.013,n=5)
  scallop(w,0,-d/2-.019,.236,.053,.172,d*.94)
  scallop(iv,0,-d/2-.06,h-.34,.071,.231,d*.96)
  frame(iv,0,-d/2-.048,h+.23,d-.11,H-h-.49,.039)
  rot(j,r=k*D)
