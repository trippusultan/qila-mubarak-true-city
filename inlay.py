section('21  ·  Parchin kari')
start('Bird and flowering bough')
for i in range(-2,3):
 for j in range(3):
  x=i*.716;y=-.012;z=j*1.04
  frame(cu,x,y,z,.696,1.02,.031,.031)
  frame(ja,x,y-.007,z+.043,.621,.94,.016,.027)
  if (i+j)%2==1:
   bouquet(x,y-.019,z+.148,.788,(i+j)%3)
  else:
   for k in range(12):
    p=lambda u:(x-.246+.488*u,y-.022,z+.284+.081*sin(3.6*u))
    rod(wood,p(k/12),p((k+1)/12),.009,n=5)
    if k%4==2:leafstone(*p(k/12),.061,-.094,.019,olive)
   oval(ja,x,y-.039,z+.485,.137,.019,.113,12)
   oval(la,x-.081,y-.051,z+.642,.065,.019,.067)
   oval(w,x-.097,y-.072,z+.655,.009,.006,.009,6)
   face(cu,(x-.123,y-.067,z+.639),(x-.205,y-.067,z+.606),(x-.13,y-.068,z+.615))
   for k in range(6):leafstone(x-.043,y-.061-k*.001,z+.514,.191+.012*k,-.039*k,.024,[stone1,cu,stone3][k%3])
   for k in [-1,1]:
    for u in range(6):
     t=u*pi/3
     leafstone(x+.184*k,y-.023,z+.816,cos(t)*.064,sin(t)*.064,.025,stone1)
put('Bird and flowering bough',354.047,0,3.516,-D)
start('Gilded bench')
for z,r,h0,mt in [(1.254,.076,.067,w),(1.335,.044,.061,iv),(1.761,.022,.029,cu),(1.817,.086,.072,w),(1.894,.138,.071,w)]:
 box(mt,347.28,0,z,1.58+r,2.01+r,h0)
for j in range(5):
 x=(j-2)*.341
 k=len(F)
 frame(iv,x,0,1.402,.319,.324,.021)
 rosette(x,-.017,1.562,.121,-1)
 rot(k,346.463,0,-D)
box(car,347.25,0,1.966,1.53,1.97,.021)
for j in range(7):
 for k in [-1,1]:
  x=348.52+j*.723
  oval(cu,x,2.17*k,3.203,.044,.045,.044,8)
put('Gilded bench')
# Pair of carved lintel bands above the channel
start('Lily band')
for i in range(27):
 x=i*.185-2.396
 for k in [-1,1]:
  leafstone(x,-.003,0,k*.084,.124,.028,cu,.018)
  leafstone(x,-.006,.021,k*.048,.11,.016,g,.011)
 rod(w,(x-.092,0,.17),(x+.093,0,.17),.018,n=6)
for i in range(5):
 for k in [-1,1]:put('Lily band',453+k*10.118,83+(i-2)*5.24,7.411,D*k)
