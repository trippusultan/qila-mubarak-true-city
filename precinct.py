# The inventory gives shaft, tank and orientation. The steps, landings,
# materials and chambers are an interpretation of its sketch and photograph.
section('23  ·  Baoli')
start('Baoli | well and connecting arch')
r=3.25
for j in range(8):
 # First segment faces north. The opening above the waterline joins the tank.
 theta=j*pi/4
 def ring_point(t,rad,z):return rad*sin(t),-6.8+rad*cos(t),z
 def edge(rad,h,delta):return ring_point(theta+delta*pi/8,rad,h)
 for z,Z,rad,rad2,m in [(-14.27,-7.63,r,r,b),(-7.63,-.13,r,r,a),(-.13,.04,r,r-.08,b),(.04,.38,r-.08,r-.08,b),(.38,.5,r-.08,r-.16,c)]:
  if j==0 and z==-7.63:continue
  face(m,edge(rad,z,1),edge(rad,z,-1),edge(rad2,Z,-1),edge(rad2,Z,1))
 def out(t):
  sin0,cos0=sin(t),cos(t);factor=3.75/max(abs(sin0),abs(cos0))
  return (factor*sin0,-6.8+factor*cos0,.50)
 for k in [-1,1]:
  face(b,edge(r-.16,.5,k),ring_point(theta,(r-.16)*cos(pi/8),.5),out(theta),out(theta+k*pi/8))
cyl(water,0,-6.8,-8.36,3.27,.05,8)
for k in [-1,1]:
 box(b,k*3.56,-6.80,-.2,.38,7.5,.7)
 box(b,0,-6.8+k*3.56,-.2,7.5,.38,.7)
 box(a,k*2.38,-3.43,-8.26,2.37,.79,8.47)
 for h0,dep,ml in [(-7.61,.29,b),(-3.16,.18,b),(-3.02,.12,c),(-.32,.23,b)]:
  box(ml,1.283*k,-3.44,h0,.31,.96,dep)
arch(a,0,-3.426,-7.64,2.408,4.67,1.27,7.63,.84,0,b)
box(dirt,0,0,-11.4,6.12,6.12,.12)
box(water,0,0,-7.94,6.12,6.12,.31)
box(a,0,0,-14.5,6.13,6.13,3.20)
box(a,3.33,0,-11.41,.56,6.15,11.64)
for z,t,L in [(-.08,.21,.73),(.14,.16,.58),(.3,.14,.77)]:box(b,3.33,0,z,L,6.3,t)
# The west side and northern end of the tank both open onto stairs.
put('Baoli | well and connecting arch',219,315)
start('Baoli | stepped gallery')
for i in range(42):
 z=-7.65+(i+1)*.18;y=3.05+(i+.5)*.45
 box(a,0,y,-9.5,6.12,.451,z+9.46)
 box(b if i%7 else c,0,y-.011,z-.04,6.119,.473,.048)
for sign in [-1,1]:
 x=3.36*sign
 for k in range(6):
  u=4.625+3.15*k;z=-7.65+k*1.26
  box(b,x,u-1.394,z-.21,.68,.377,-z+.375)
  if k<4 and k>0:
   # Recessed apartment, with returns, back and ceiling
   arch(a,x,u,z,2.44,1.8,.872,-z+.15,.632,0,b,True)
   box(b,sign*4.61,u,z-.187,2.24,3.15,.21)
   box(a,sign*5.67,u,z,.27,3.19,3.09)
   for side in [-1,1]:
    box(a,sign*4.77,u+side*1.39,z,2.8,.36,3.04)
    box(b,x,u+side*1.36,z,.75,.305,1.84)
    for z0 in [z+.14,z+1.73]:box(c,x,u+side*1.38,z0,.94,.4,.128)
   box(a,sign*4.76,u,z+2.83,2.34,3.2,.21)
   box(b,x,u,-.36,.74,3.18,.22)
  else:box(a,x,u,z-.21,.66,3.15,-z+.34)
 for z,t,h,m in [(-.073,.79,.21,b),(.137,.62,.28,a),(.417,.85,.127,b)]:
  box(m,x,12.5,z,t,18.9,h)
 for i in range(7):box(b,x,3.17+3.11*i,.03,.88,.4,.612)
box(rd,0,22.84,-.19,6.87,1.78,.13)
for angle in [0,D]:put('Baoli | stepped gallery',219,315,0,angle)
# Secondary buildings are composite courtyard masses and simplified arcaded ranges.
places[:]=[obj for obj in places if obj[1]!='Service court' and not (obj[1].startswith('Crown') and 188<obj[2]<256 and 293<obj[3]<352)]
section('24  ·  Domestic ranges')
def range_module(idx):
 start('Domestic court '+str(idx))
 width,depth,height=[(32.,30.,4.26),(54.,34.,4.77),(24.,24.,3.8),(65.,37.,5.21)][idx]
 for side in [0,1,2,3]:
  j=len(F);W,T=(width,depth) if side%2==0 else (depth,width)
  offset=4.61;H=height;trim=iv if idx in (1,2) else b
  if side==0:
   for k in [-1,1]:
    box(a,k*(W*.25+.81),-T/2,-.11,W*.5-1.61,.59,H+.15)
    box(b,k*1.79,-T/2,0,.44,.88,H)
   arch(a,0,-T/2,0,3.22,2.26,1.38,H,.63,0,c)
  else:box(a,0,-T/2,-.11,W,.54,H+.15)
  n=round((W-2*offset)/4.51);mod=(W-2*offset)/n
  for i in range(n):
   x=(i-(n-1)*.5)*mod
   arch(trim,x,offset-T/2,0,mod-.5,1.98,1.26,H,.38,0,c)
   for sign in (-1,1):
    box(b,x+sign*mod*.5,offset-T/2,-.11,.514,.62,H+.106)
    box(c,x+sign*mod*.5,offset-T/2,1.99,.66,.72,.12)
   if side!=0 or abs(x)>3.2:
    box(wood,x,-T/2+.29,-.07,1.17,.05,2.42)
    box(iv,x-mod*.5,2.11-T/2,0,.24,3.89,H)
    box(wood,x+1.,1.04-T/2,.03,.95,1.55,.44)
    box(silk[(i+idx)%9],x+1.,1.04-T/2,.47,.81,1.41,.092)
    box(car,x-.63,2.25-T/2,.016,1.76,2.32,.026)
    box(wood,x-1.1,1.03-T/2,.09,1.44,.63,.59)
    box(c,x,offset-.17-T/2,H-.3,mod-.18,.62,.22)
    box(b,x,-T/2-.29,H-2.08,1.16,.16,1.31)
    box(wood,x,-T/2-.38,H-1.97,.93,.04,1.09)
    for u in [-.31,0,.31]:box(c,x+u,-T/2-.426,H-1.97,.06,.14,1.12)
    box(b,x,-T/2-.53,H-.79,1.54,.63,.119)
  extent=W+.39 if side%2==0 else W-9.14
  box(b,0,2.28-T/2,H,extent,5.0,.26)
  box(trim,0,-T/2,H+.26,W+.55,.42,.52)
  box(b,0,-T/2,H+.78,W+.62,.56,.092)
  box(c,0,offset-T/2,H+.25,W-2*offset,.33,.31)
  rot(j,r=side*D)
 box(rd,0,0,-.158,width,depth,.13)
 if idx==1 or idx==3:
  for k in [-1,1]:box(w,5*k,0,-.049,.32,6.35,.36);box(w,0,3*k,-.049,10,.31,.36)
  box(water,0,0,-.02,9.91,5.89,.111)
 if idx!=2:
  for u in [-1,1]:
   box(iv,width*.5-2.58+1.91*u,depth*.5-4.61,height+.26,.28,8.44,2.92)
   doorway(iv,width*.5-2.58,depth*.5-4.61+4.09*u,height+.26,4.08,2.92,1.46,1.94,.72,.28)
  box(car,width*.5-2.58,depth*.5-4.61,height+.281,2.71,6.04,.04)
  for k in range(25):box(b,width*.5-5.79,depth*.5-13+k*.34,.02,1.39,.351,(height+.27)*(k+1)/25)
  box(b,width*.5-2.58,depth*.5-4.61,height+3.18,4.68,8.99,.27)
  for k in [-1,1]:box(wood,width*.5-4.64,depth*.5-4.6+k*2.09,height+1.15,.09,1.13,1.47)
for i in range(4):range_module(i)
def court(i,x,y,angle=0,s=1):put('Domestic court '+str(i),x,y,0,angle,s)
# Separate the residential blocks from the two principal roads and the river sequence.
for k in [-1,1]:
 for n,xx in enumerate([34,72,110]):
  court(0,xx,k*48,pi if k<0 else 0,.95)
 for i in range(4):
  yy=(106+i*63)*k
  court(1,36,yy,D,1.01)
  court(1,84,yy,D,.94)
  if i!=1: court(0,122,yy,D,.82)
for j in range(6):
 y=-114-40*j
 for k,xx in enumerate([222,287,351]):
  court(1 if (j+k)%3 else 3,xx,y,(pi if j%2 else 0),.94 if (j+k)%3 else .93)
for j in range(5):court(0,412,-122-41*j,D,.98)
for x in (233,275,317,359):court(0,x,114,pi,.96)
for x,y,i in [(109,348,1),(161,352,0),(251,340,0),(303,326,1),(366,311,2),(151,409,3),(210,405,1),(136,467,0),(179,466,2),(197,375,2),(283,371,2)]:court(i,x,y,0,.96)
# Arcade linking the drum house to the flanks of its court.
for k in (-1,1):
 arcade(221,14*k,221,75*k)
