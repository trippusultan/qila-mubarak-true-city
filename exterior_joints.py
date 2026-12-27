# World-space joints. Local lane curvature and the wall returns are interpreted.
def exterior_joints():
 section('28  ·  Shah Burj | emperor’s tower')
 def filter_faces(name,fn):
  ff,mm,tt=units[name]
  keep=[i for i,p in enumerate(ff) if fn(i,p)]
  for arr in (ff,mm,tt):arr[:]=[arr[i] for i in keep]
 # Fit both vertical ends of the northern curtain to the actual octagonal
 # gallery surface. Measure intersection along the curtain's own axis.
 theta=atan2(174,station(120)-501);C,S=cos(theta),sin(theta)
 axes=[(cos(i*pi/4-theta),sin(i*pi/4-theta)) for i in range(8)]
 def point(t,d,z):return 501+t*C-d*S,323+t*S+d*C,z
 def run(d,h):
  ap=7.88 if h>.96 else 7.78
  return min((ap-d*v)/u for u,v in axes if u>1.e-4)
 start('Burj | chamfer returns')
 for s in [-1,1]:
  for z,h,W0,W1,mt in [(-14.74,.96,6.84,5.59,a),(.96,4.11,5.59,4.57,b),(4.11,9.29,4.57,4.57,a)]:
   def seam(t):
    d=s*((1-t)*W0+t*W1);height=z+t*(h-z)
    return point(min(7.71,run(d,h)),d,height),point(7.714,d,height)
   for j in range(16):
    a0,b0=seam(j/16);a1,b1=seam((j+1)/16)
    face(mt,a0,b0,b1,a1)
 for j in range(64):
  d=(j/32-1)*4.57;e=d+4.57/32
  if run(d,9.29)<7.71 and run(e,9.29)<7.71:
   face(rd,point(run(d,9.29),d,9.303),point(7.72,d,9.303),point(7.72,e,9.303),point(run(e,9.29),e,9.303))
 put('Burj | chamfer returns')
 # Attach the blind frames to the batter and seat all coping on the walk.
 ff=units['River | blind panel'][0]
 for i,p in enumerate(ff):
  ff[i]=tuple((x,y+(.37-(1.05-z)*.68/20.4 if z<0 else 0),z if z<0 else z-.061) for x,y,z in p)
 # Add the missing run up to the tower. Ease the low parapet outboard
 # instead of running across the threshold and the central stair.
 section('26  ·  River margin')
 start('River | northern return')
 for i in range(66):
  Y=279+i*.545
  def xp(y):
   t=step01((y-279)/15)
   return 501.52+2.36*t*t*(3-2*t)
  j=len(F)
  box(rd,0,0,1.059,.78,.547,.18)
  batt(b,0,0,1.239,.534,.64,.25,True)
  for k in range(j,len(F)):F[k]=tuple((x+xp(Y+.2725+y),Y+.2725+y,z) for x,y,z in F[k])
 for i in range(6):
  j=len(F)
  frame(b,0,0,-10,4.77,8.52,.15,.21)
  frame(c,0,-.083,-9.82,4.39,8.16,.051,.089)
  for k in range(j,len(F)):F[k]=tuple((504.42+(1.05-z)*.68/20.4-y,281.75+i*5.475+x,z) for x,y,z in F[k])
 for y0,y1 in [(32.6,35.8),(49.95,50.97)]:
  box(rd,501.52,(y0+y1)*.5,1.059,.78,y1-y0,.178)
  for i in range(round((y1-y0)/.54)):batt(b,501.52,y0+.274+i*.54,1.236,.526,.64,.25,True)
 put('River | northern return')
 # Extend the existing garden walk into the paved forecourt and up to
 # the coping at the river terrace, without paving over the water channel.
 section('12  ·  Hayat Bakhsh Bagh')
 start('Garden | paving returns')
 def walk(x0,x1,y0,y1,z):
  box(rd,(x0+x1)/2,(y0+y1)/2,-.125,x1-x0,y1-y0,z+.125)
  for k in [x0+.08,x1-.08]:box(b,k,(y0+y1)/2,z,.154,y1-y0,.021)
  count=ceil((y1-y0)/1.066)
  for j in range(count):
   y=y0+(j+.5)*(y1-y0)/count
   box(rose,(x0+x1)/2,y,z,x1-x0,.012,.004)
 walk(474.5,477.5,289.98,299.61,.072)
 walk(477.47,483.48,287.91,289.48,.069)
 walk(490.54,497.63,287.91,289.48,.068)
 walk(493.14,497.63,289.46,299.76,.066)
 for i in range(6):
  z=.066+(i+1)*.144
  box(b,495.59+i*.333,294.07,.065,.352,4.23,z-.065)
  box(ma,495.58+i*.333,294.07,z-.031,.374,4.26,.036)
 for x,y,W,T in [(408,223.5,136,130),(286,223.5,102,130),(435,0,65,67),(446,83,54,48)]:
  for s in (-1,1):
   for turn in [0,1]:
    mark=len(F)
    t=(T if turn else W)*.5
    box(w,s*(t-.076),0,.172,.168,3.87,.259)
    box(iv,s*(t-.098),0,.431,.238,4,.048)
    for u in (-1,1):
     box(iv,s*(t+8.01)*.5,u*4.82,.18 if turn else .17,t-8.04,.079,.016)
    rot(mark,x,y,turn*D)
 put('Garden | paving returns')
 # Remove the disused axial deck aimed straight at the blank western
 # barbican. Preserve the bent approach and the historic water axis.
 section('16  ·  Procession and streets')
 ff=units['Outer approach'][0]
 idx=next(i for i,p in enumerate(ff) if min(v[0] for v in p)==-71.5 and max(v[0] for v in p)==-38.5)
 filter_faces('Outer approach',lambda i,p:i<idx)
 filter_faces('West | covered causeway',lambda i,p:i>=54)
 # Distribute the previous abrupt rise on the last elbow across the full
 # 29.41 m course of the bridge. Lift posts and figure origins together.
 def lift(x):
  return .89*step01((x+67)/29.41)
 for name in ['Outer approach','West | covered causeway']:
  polys=units[name][0]
  for i,p in enumerate(polys):
   if min(v[1] for v in p)>51.5:
    polys[i]=tuple((x,y,z+lift(x)) for x,y,z in p)
 for i,o in enumerate(places):
  gr,n,x,y,z,r,ss,k=o
  if n.startswith('Attendant') and 53<y<61 and -67<x<-37:
   places[i]=gr,n,x,y,z+lift(x),r,ss,k
 places[:]=[o for o in places if not (o[1]=='Garden embankment' or o[1].startswith('Crown') and -64<o[2]<-30 and -31<o[3]<66)]
 start('City | bent lane')
 # Return the approach east guard at the old centre line and make a
 # continuous foundation under the raised lane on the margin of the moat.
 for i in range(13):
  y=1.35+4.03*i
  box(a,-63.35,y,BED,4.69,4.05,grade(-64.5,y)-BED-1.21)
  box(b,-61.11,y,grade(-61.11,y)+.036,.328,4.043,.54)
  box(c,-61.11,y,grade(-61.11,y)+.576,.397,4.043,.089)
 for i in range(5):
  box(b,-71.62+i*2.3,-.52,grade(-71.62+i*2.3,0)-.271,2.34,.36,.82)
  box(c,-71.62+i*2.3,-.52,grade(-71.62+i*2.3,0)+.549,2.36,.414,.068)
 # Bridge approach continues south, bends into the lane left clear
 # between the banks of houses and follows the undulating road grade.
 def track(v,t):
  if t<4:xx,yy=146+v,-439-t
  elif t<=16:
   ang=D*(t-4)/12
   xx,yy=153-(7-v)*cos(ang),-443-(7-v)*sin(ang)
  elif t<47:xx,yy=153+t-16,-450+v
  elif t<=59:
   ang=D*(t-47)/12
   xx,yy=184+(7+v)*sin(ang),-457+(7+v)*cos(ang)
  else:xx,yy=191+v,-457-(t-59)
  # Sample the same diagonal as the underlying ten-metre terrain tiles.
  l=10*floor((xx-35)/10)
  x=(xx-35-l)/10;y0=10*floor(yy/10);y=(yy-y0)/10
  z=(1-max(x,y))*terrain(l,y0)+min(x,y)*terrain(l+10,y0+10)
  z+=max(0,x-y)*terrain(l+10,y0)+max(0,y-x)*terrain(l,y0+10)
  return xx,yy,z-.016
 for j in range(345):
  for left,right,mt in [(-5.1,-4.53,rose),(-4.53,-4.21,c),(-4.21,0,rd),(0,4.21,rd),(4.21,4.53,c),(4.53,5.1,rose)]:
   face(mt,track(left,j),track(left,j+1),track(right,j+1),track(right,j))
   if left==-5.1 or right==5.1:
    v=left if left==-5.1 else right
    p,q=track(v,j),track(v,j+1)
    face(b,p,q,(*q[:2],q[2]-.62),(*p[:2],p[2]-.62))
 for y in (-438.72,-433.17,-427.51):
  h=.057+(GRADE-.057)*(-y-399.42)/39.58
  box(a,146,y,BED,10.12,1.74,h-BED-.19)
  box(b,146,y,h-.87,10.21,1.91,.171)
 put('City | bent lane')
exterior_joints()
