# Last scale cues. Projecting water table and actual stone courses at the Yamuna.
section('26  ·  River margin')
start('Riparian footings')
for z,X,depth,height,mt in [(-18.4,470.16,.54,2.06,dk),(-16.43,470.04,.62,.25,rose),(-15.9,470.02,.49,.26,b),(-13.4,469.94,.36,.13,b),(-10.3,469.83,.49,.18,rose),(-10.1,469.82,.4,.14,c),(-1.2,469.42,.46,.11,c),(.16,469.49,.4,.31,b),(.47,469.53,.55,.22,c),(.69,469.49,.42,.19,b)]:
 for y,Y in [(-278,35.65),(50.35,322.5)]:box(mt,X,(y+Y)*.5,z,depth,Y-y,height)
for j in range(219):
 y=-276+j*2.724
 if abs(y-43)<8:continue
 box(rose,470.21,y,-16.56,.196,2.71,.46+.161*sin(3.8*y))
 box(b,469.67,y,-.6,.382,.231,.84)
# Finish the western tower passages with string courses and a pierced stair rail.
put('Riparian footings')
start('River skiff')
def boat():
 for i in range(26):
  for k in [-1,1]:
   def hull(j,t):
    q=j/13-1
    return 5.6*q,k*(.08+.97*(1-q*q)**.83)*t,-.398+.94*t+.481*q**4
   for u in range(5):
    face(wood if u!=4 else rose,hull(i,u*.2),hull(i+1,u*.2),hull(i+1,.2+u*.2),hull(i,.2+u*.2))
   rod(c,hull(i,1),hull(i+1,1),.041,n=4)
 for i in range(-6,7):
  x=.69*i;box(wood,x,0,.13,.676,1.12*(1-(x/5.6)**2),.096)
 for x in [-3.36,-2.06,-.79,.48,1.97,3.04]:
  box(b,x,0,.341,.371,1.71*(1-(x/5.6)**2),.133)
 for x in [-1.97,.48]:
  for k in (-1,1):rod(wood,(x,k*.871,.288),(x,k*.843,1.718),.038,n=6)
 for u in range(16):
  def top(i,x):return x,1.14*cos(pi*i/16),1.67+.544*sin(pi*i/16)
  face(silk[4] if u%4 else redcloth,top(u,-2.33),top(u,.826),top(u+1,.826),top(u+1,-2.33))
 for k in [-1,1]:rod(wood,(3.11,.23*k,.81),(4.35,2.14*k,-.08),.035,.072,6)
boat()
for x,y,r in [(485,-18,1.44),(492,-26,1.35),(476.7,5,1.59),(515,97,.88),(535,193,2.02),(496,-147,1.11),(485,-91,1.7)]:put('River skiff',x,y,RIVER,r)
section('27  ·  Gate stair and chamber')
start('Octagon | carved guard rail')
for z in [7.76,15.21]:
 for i in range(34):
  def pt(theta,h):return 2.37*cos(theta*tau/40),2.37*sin(theta*tau/40),z+h
  rod(b,pt(i+2,0),pt(i+2,.96),.049,n=6)
  for hh in [.22,.96]:rod(c,pt(i+2,hh),pt(i+3,hh),.055,n=6)
 for i in range(8):
  j=len(F)
  for u in (-1,1):
   frame(b,u*2.34,-8.476,z+.22,1.72,2.79,.102,.132)
   frame(c,u*2.34,-8.428,z+.42,1.35,2.41,.049,.136)
   box(b,u*2.39,-8.497,z+3.13,1.91,.46,.171)
  box(b,0,-8.51,z+5.66,7.38,.411,.24)
  box(c,0,-8.53,z+5.92,7.46,.57,.09)
  rot(j,r=i*pi/4)
 for i in [1,3,5,7]:
  j=len(F)
  box(wood,0,-6.88,z,2.2,.91,.42)
  box(silk[4],0,-6.81,z+.419,2.02,.9,.07)
  box(car,0,-5.22,z+.012,2.42,2.04,.036)
  rot(j,r=i*pi/4)
for k in [-1,1]:
 put('Octagon | carved guard rail',0,k*15.57,0,-D)
 put('Octagon | carved guard rail',168+k*15.57,-362)
# Form parapets and eave carving on the front of the Naubat.
section('04  ·  Naubat Khana')
start('Naubat | inlaid voussoirs')
for s in (-1,1):
 for i in [-1,0,1]:
  xx=i*8.71
  for k in (-1,1):
   j=len(F);rosette(0,0,0,.354,s);rot(j,xx+3.029*k,7.472*s,0,7.68)
   for yy in (7.479,):
    j=len(F);rosette(0,0,0,.19,s);rot(j,xx+3.029*k,yy*s,0,7.68)
  for z0 in (8.72,8.96,12.43):
   box(rose,xx,s*7.37,z0,8.72,.31,.104)
  for j in range(33):
   box(c,xx+(j-16)*.263,s*7.49,8.582,.137,.156,.134)
  for u in (-1,1):
   for z in (.96,2.72,4.48):
    frame(c,xx+u*3.994,7.477*s,z,.39,1.61,.026,.077)
 for k in (-1,1):
  for z in (3.67,6.13):
   frame(c,14.58*k,7.381*s,z,2.27,2.18,.074,.16)
   frame(rose,14.58*k,7.414*s,z+.17,1.91,1.81,.079,.19)
put('Naubat | inlaid voussoirs',221,0,0,-D)
for j in range(22):
 x=196+8.71*sin(j*7.45);y=(-1)**j*(6.31+9.87*abs(cos(3.778*j)))
 put('Attendant'+str(j%10),x,y,.026,R(.63,2.42),R(.936,1.064),1 if j%3 else 2)
# Inlaid gilt foil borders and ceiling facets of the end apartments.
section('18  ·  Riverfront apartments')
start('Mirror | foil joints and stars')
for s in (-1,1):
 for u in (-1,1):
  x=453+u*5.47
  for k in [-1,1]:
   y=s*19.27+k*2.861
   for z in [2.13,5.69,6.1]:
    box(g,x,y,z,6.12,.056,.051)
   for i in range(10):
    for j in range(5):
     p0=x+(i-4.5)*.59;h=2.52+j*.71
     for t in (-1,1):
      rod(g,(p0-.273,y,h),(p0,y,h+t*.333),.017,n=4)
      rod(g,(p0+.273,y,h),(p0,y,h+t*.333),.017,n=4)
  for i in range(9):
   for j in range(8):
    star_tile(x+(i-4)*.533,s*19.27+(j-3.5)*.551,6.913,.263,g,si)
put('Mirror | foil joints and stars')
