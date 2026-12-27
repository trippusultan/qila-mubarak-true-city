# Small-scale features taken from the relief hierarchy, interpreted at model scale
section('22  ·  Stone carving')
start('Gate turrets | cornice and panels')
for k in range(12):
 j=len(F)
 for x in [-.61,.61]:
  frame(b,x,-5.013,.66,1.052,5.57,.104,.123)
  frame(c,x,-5.026,.95,.826,4.97,.039,.154)
 rot(j,r=k*pi/6)
for z,L,h,m in [(6.34,5.256,.12,b),(6.57,5.294,.14,b),(7.33,5.426,.095,c)]:cyl(m,0,0,z,L,h,12)
for k in range(24):
 j=len(F);box(b,0,-5.047,6.68,.252,.342,.32)
 rot(j,r=k*pi/12)
for x in [-41,-29]:
 if x==-41:
  for y in [-29,29]:put('Gate turrets | cornice and panels',x,y)
 else:
  for u in [-29,29]:put('Gate turrets | cornice and panels',168+u,-403)
start('Carved waterline')
for i in range(12):
 k=i*pi/6
 for z,r,m in [(.36,.111,w),(.37,.085,iv)]:
  oval(m,cos(k)*.951,sin(k)*.951,z,.046,.042,r,8)
for x,y in [(373,223.5),(400,0),(411,83),(251,223.5)]:put('Carved waterline',x,y,.738)
start('Marble tracery')
for j in range(14):
 x=(j-6.5)*.22
 for i in range(4):
  z=.164*i+.03
  for k in [-1,1]:
   rod(w,(x-.11,0,z+.082*k),(x,0,z),.014,n=6)
   rod(w,(x+.11,0,z+.082*k),(x,0,z),.014,n=6)
for k in [-1,1]:
 for x in [402.32,404.48,406.57]:
  put('Marble tracery',x,129+6.16*k,6.89,0,.64)
start('Vine | marble cartouche')
for s in [-1,1]:
 for i in range(14):
  def knot(u):return s*(.48*u+.091*sin(5.9*u)),0,.059*sin(u*9.1)
  rod(w,knot(i/14),knot((i+1)/14),.014,n=5)
  if i in [2,7,10]:
   leafstone(*knot(i/14),s*.059,.094,.027,w,.024)
rosette(0,0,.02,.067,-1)
for j in range(3):
 for k in [-1,1]:
  put('Vine | marble cartouche',413.11+3.55*j,129+k*5.805,3.43,pi if k<0 else 0,1.38)
for x in [-4.04,0,4.04]:
 put('Vine | marble cartouche',411.497-x*.033,129+x,6.536,D+.033,.94)
start('Garden carpet | blades')
for _ in range(1240):
 x=R(-1.63,1.63);y=R(-1.63,1.63);z=R(.049,.156);r=R(0,tau);u=cos(r);v=sin(r);t=R(.004,.019)
 face(pick(leaf),(x-t*u,y-t*v,0),(x+t*u,y+t*v,0),(x+.031*v,y-.031*u,z))
for x,y in [(411,83),(373,223.5)]:
 for s in [-1,1]:
  for i in range(4 if x==411 else 13):
   for j in range(3):
    put('Garden carpet | blades',x+s*(7.12+3.21*j),y-9.87-i*3.22,.028,pi*pick([0,.5,1,1.5]))
