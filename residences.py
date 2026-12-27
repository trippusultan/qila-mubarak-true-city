# Naubat, inventory 03(2). Side stairs, double chambers and high axial passage.
section('04  ·  Naubat Khana')
places[:]=[p for p in places if p[1]!='Drum house']
start('Naubat | kettle drums')
for x,r0 in [(-.43,.42),(.41,.317)]:
 lat(wood,x,0,.1,[(.091,0),(r0*.79,.138),(r0,.438),(r0,.59)],24)
 cyl(iv,x,0,.676,r0,.054,24)
 for j in range(20):
  t=j*tau/20
  rod(cu,(x+.82*r0*cos(t+.11),.82*r0*sin(t+.11),.249),(x+r0*cos(t),r0*sin(t),.708),.012,n=4)
 rod(wood,(x-.21,-.29,.773),(x+.25,.25,.77),.022,n=6)
 box(wood,x,0,0,.442,.442,.138)
start('Naubat | two flights and drum gallery')
def naubat():
 box(rd,0,0,-.21,32.12,15.37,.59)
 for s in (-1,1):
  stepcourt(0,s*7.62,.38,7.4,2,pi if s>0 else 0)
  for u in (-1,1):
   for i in range(3):
    # shallow recesses and paired full-depth vestibules
    x=9.06*u
    if i==0:
     rectangular(x,5.07*s,.38,8.91,8.52,1.54,s)
     for p in (-1,1):
      frame(b,x+p*2.44,5.51*s,.91,2.55,5.13,.101,.119)
      frame(c,x+p*2.44,5.54*s,1.11,2.14,4.69,.037,.126)
     rectangular(14.62*u,6.98*s,.38,2.99,8.52,1.17,s)
    if i==1:
     doorway(a,4.36*u,3.46*s,.38,6.9,8.56,2.08,2.74,1.31,1.39,D)
     doorway(b,13.02*u,3.46*s,.38,6.92,8.56,1.39,2.21,1.04,.69,D)
     box(a,15.9*u,3.46*s,.38,.47,7.11,8.56)
    if i==2:
     box(iv,9*u,2.64*s,4.11,7.37,4.77,.22)
     box(car,8.98*u,2.86*s,.397,4.78,3.94,.029)
     doorway(a,9*u,4.94*s,4.33,7.43,4.63,1.49,2.02,1.15,.39)
     box(rd,9*u,4.44*s,8.86,7.46,4.98,.35)
  for t in (-1,0,1):
   x=8.71*t
   p=len(F)
   if t:
    for k in (-1,1):box(b,3.42*k,0,0,.656,1.081,8.63)
   arch(b,0,0,0,6.19 if t else 7.45,4.15 if t else 4.65,3.32,8.63,1.08,0,c,False,True)
   for k in [-1,1]:
    box(a,4.055*k,0,0,.687,1.13,8.65)
    box(c,3.742*k,.03,0,.158,1.27,4.66)
    for h in [.041,.34,4.57]:box(b,3.809*k,0,h,.38,1.45,.158)
   frame(c,0,.581,.134,8.32,8.29,.111,.13)
   rot(p,x,s*6.89,pi if s<0 else 0,.38)
  for t in range(-6,7):
   x=t*2.41
   casement(x,s*6.87,9.04,s)
   box(b,x,s*6.87,9.04,1.55,.47,.47)
   box(b,x,s*7.46,12.34,2.42,.46,.119)
   box(c,x,s*6.87,10,1.74,.21,.062)
   box(c,x,s*6.89,8.69,2.53,1.33,.16)
   if t%2==0:put('Naubat | kettle drums',221+s*5.59,-x,9.084,-D if s<0 else D)
  box(a,15.65*s,0,9,.56,14.31,4.01)
  for u in (-1,1):
   for k in range(23):
    v=(k+1)*4.35/23
    box(rd,14.41*s,(k-11)*.241*u,4.35*(u+1)*.5+.38+v-.211,1.74,.247,.214)
   box(b,14.47*s,4.27*u,4.29 if u>0 else 8.68,2.36,3.36,.4)
  doorway(a,8.81*s,0,.38,7.63,3.75,1.76,2.11,1.02,.59)
  doorway(a,8.81*s,0,4.36,7.63,4.58,1.76,2.11,1.02,.59)
  for t in (-1,0,1):doorway(a,5.91*s,4.44*t,9.08,4.44,3.77,3.04,1.99,1.39,.41,D,True)
  box(car,s*8.88,0,9.065,4.62,9.9,.025)
  for u in [-1,1]:box(b,s*(14.41+.97*u),0,9.05,.13,5.54,.66)
  rooflet(10.29*s)
 box(tile,0,0,8.736,26.4,14.65,.32)
 chajja(0,0,12.86,32.42,14.81,a)
 for t in range(-12,13):
  for s in (-1,1):
   x=1.25*t;rod(b,(x,s*7,12.38),(x,s*8.04,13.21),.136,.084,6)
 for k in (-1,1):box(a,k*16.01,0,4.69,.43,14.04,4.44)
naubat()
put('Naubat | two flights and drum gallery',221,0,0,-D)
section('03  ·  Chhatta Chowk')
start('Chowk | open octagonal lantern')
for sign in (-1,1):
 for u in (-1,1):
  p=len(F)
  doorway(a,0,0,.032,4.025,8.19,2.13,2.52,1.561,.47,0,True)
  box(iv,0,0,8.2,4.31,.88,.29)
  rot(p,48.3125+u*3.088,sign*5.51,-u*sign*pi/4)
 doorway(b,48.3125,sign*6.92,.036,3.49,8.21,2.42,3.32,1.72,.61,0,True)
 box(rd,48.3125,sign*10.14,-.06,4.66,6.76,.109)
 for xx0 in [43.8,52.84]:
  box(a,xx0,sign*6.23,.43,.35,4.24,11.99)
  frameIndex=len(F);frame(c,0,0,.87,3.49,6.61,.123,.19);rot(frameIndex,xx0,6.11*sign,D)
for j in range(16):
 xx0=11+j*4.375+(9 if j>=8 else 0)
 for s in (-1,1):
  put('Pendant | glass and brass',xx0-1.55,4.47*s,2.37)
  for k in [-1,1]:
   box(silk[(j*3+k)%10],xx0+.84*k,s*6.48,4.76,1.54,2.04,.42)
   for l in range(3):
    p=len(F);mt=silk[(j+l+k)%10]
    lat(mt,0,0,0,[(0,0),(.153,0),(.181,.008),(.19,.037),(.19,1.364),(.181,1.392),(.153,1.4),(0,1.4)],24)
    for v0 in (.093,1.285):lat(g,0,0,v0,[(.19,0),(.192,.007),(.192,.02),(.19,.027)],24)
    for f0 in range(p,len(F)):
     F[f0]=tuple((xx0+k*.84-.69+h0,s*6.4+l*.39+u0,5.36+v0) for u0,v0,h0 in F[f0])
box(rd,48.3125,0,.034,9.25,8.36,.027)
star_tile(48.3125,0,.064,2.69,iv,a,12)
put('Chowk | open octagonal lantern')
section('19  ·  Assembly hall')
start('Audience | rear chambers')
def backrooms():
 box(rd,359.43,0,-.12,9.98,55.06,1.36)
 for k in range(-3,4):
  y=7.84*k
  doorway(a,364.15,y,1.24,7.87,5.29,2.19,2.62,1.51,.54,D,True)
  if k<3:doorway(a,359.4,y+3.92,1.24,9.43,5.27,2.39,2.43,1.54,.57)
  put('Floor cushions',356.75,y,1.246,D)
  put('Pendant | glass and brass',359.61,y,4.74)
 for k in (-1,1):
  doorway(a,359.4,27.43*k,1.24,9.61,5.28,2.61,2.53,1.36,.67)
  stepcourt(359.43,k*27.73,1.24,4.41,7,pi if k>0 else 0)
 chajja(359.49,0,6.47,9.42,55.29,a)
backrooms()
put('Audience | rear chambers')
section('18  ·  Riverfront apartments')
start('River | partitioned suites')
def suites():
 for s in [-1,1]:
  for y in [43+s*2.3,43+s*6.9,43+s*11.5]:
   for i in (-1,0,1):
    x=453+5.833*i
    doorway(w,x,y,1.15,5.837,6.19,2.5 if i else 2.23,2.6,1.45,.58,0,True)
    if i:
     for u in (-1,1):put('Hammam | floral dado',x+u*1.91,y-s*.318,1.27,0 if s>0 else pi,.923)
    if i==0 and abs(y-43)>10:put('Trellis | pierced octagons',x,y,1.16,0,1.5)
  for i in range(-2,3):
   y=43+4.6*i
   if i!=0:
    doorway(w,453+s*8.76,y,1.15,4.6,6.22,1.51,2.39,1.52,.48,D)
    put('Trellis | pierced octagons',453+s*8.76,y,1.15,D)
    box(w,453+s*8.76,y,3.57,.48,1.59,2.17)
    put('Floor cushions',453+s*5.58,y,1.2,D if s<0 else -D)
  for u in (-1,1):
   x=453+s*5.83
   put('Folded brocade',x,43+2.67*u,1.16)
   put('Pendant | glass and brass',x,43+3.71*u,5.54)
  tileborder(453+s*5.83,43,1.163,5.26,4.21)
  for i in range(3):
   x=453+s*(3.88+i*1.96);star_tile(x,43,1.178,.541,ja,ruby)
  # Private rooms behind two outer arcades at the southern palace.
  for k in range(-2,3):
   y=-149+4.4*k
   if k:
    doorway(iv,453+s*10.15,y,1.15,4.4,5.88,1.56,2.4,1.18,.48,D)
    put('Trellis | pierced octagons',453+s*10.15,y,1.18,D)
    box(iv,453+s*10.15,y,3.55,.48,1.72,1.7)
   x=453+4.06*k
   doorway(iv,x,-149+s*11,1.15,4.06,5.84,1.51,2.33,1.32,.54)
   for v in [2.2,6.6]:
    doorway(iv,x,-149+s*v,1.15,4.06,5.88,2.1,2.37,1.32,.44)
    if k in (-2,2):put('Floor cushions',x,-149+s*(v+1.86),1.18)
   put('Pendant | glass and brass',x,-149+s*5,5.21)
  for j in (-1,0,1):
   doorway(w,453+j*6,s*15.53,1.15,6,5.86,2.72,2.66,1.66,.43,0,True)
   if j:put('Folded brocade',453+j*6,s*15.88,1.15)
   put('Pendant | glass and brass',453+j*6,s*19.57,5.27)
  for u in (-1,1):
   x=453+5.64*u
   put('Floor cushions',x,20.54*s,1.19,0 if s>0 else pi)
   tileborder(x,s*19.32,1.164,4.9,5.17)
   doorway(w,453+2.11*u,s*19.27,1.15,6.55,5.91,2.23,2.42,1.31,.51,D,True)
   for k in range(3):
    put('Hammam | floral dado',x+(k-1)*1.24,s*22.19,1.24,0 if s>0 else pi)
 # A screen with scales suspended below the central motif.
 for sign in (1,):
  put('Trellis | pierced octagons',453,43+sign*2.3,1.16,0,1.44)
  yy=43+sign*1.93
  rod(silvergold,(452.31,yy,3.04),(453.69,yy,3.04),.037,n=8)
  rod(silvergold,(453,yy,3.04),(453,yy,3.93),.029,n=8)
  for k in (-1,1):
   xx=453+.568*k
   for v in [-1,1]:rod(silvergold,(xx,yy,3.04),(xx+v*.194,yy,2.52),.014,n=5)
   lat(g,xx,yy,2.42,[(.043,0),(.214,.081),(.21,.108)],16)
  for i in range(18):
   t=i*tau/18
   rod(cu,(453+.21*cos(t),yy,3.83+.21*sin(t)),(453+.41*cos(t),yy,3.83+.41*sin(t)),.031,.007,5)
 for j in (-1,1):
  put('Folded brocade',455.92,43+j*4.6,1.16,D)
 for k in [-1,1]:
  box(w,464.08,43+k*2.98,1.165,4.71,.45,5.39)
  put('Hammam | floral dado',464.08,43+k*2.74,1.23,0 if k>0 else pi)
 tileborder(466,43,1.186,7.51,6.82)
 put('Floor cushions',467.2,43,1.2,-D)
 put('Pendant | glass and brass',466,43,10.07)
suites()
put('River | partitioned suites')
# Raise the private hall ensemble as a unit. The last approach step accounts for the change.
places[:]=[(gr,n,x,y,z+(.2216 if gr.startswith('06 ') or n=='Lily band' else 0),r,s,t) for gr,n,x,y,z,r,s,t in places]
section('06  ·  Diwan i Khas')
start('Private | levelling courses')
box(a,453,83,-.18,23.06,30.26,.317)
box(a,440.18,83,-.19,3.46,7.34,.403)
box(w,438.64,83,.141,.57,7.41,.093)
put('Private | levelling courses')
