# Do not allow coarse terrain infill to overhang the moat.
def trim_plain():
 shape=[(station(x),y) for x,y in outline]
 planes=[]
 for p,q in zip(shape,shape[1:]):
  u,v=(q[1]-p[1])/dist(p,q),(p[0]-q[0])/dist(p,q)
  planes.append((u,v,p[0]*u+p[1]*v+31.2))
 faces,ids,uv=units['Sloped plain']
 originals=list(zip(faces,ids))
 faces.clear();ids.clear();uv.clear()
 def emit(poly,m):
  if len(poly)<3:return
  for k in range(1,len(poly)-1):
   faces.append((poly[0],poly[k],poly[k+1],poly[k+1]));ids.append(m);uv.append(False)
 for poly,m in originals:
  if max(v[0] for v in poly)<-36 or max(v[1] for v in poly)<-399 or min(v[1] for v in poly)>540 or max(v[2] for v in poly)<-13:
   faces.append(poly);ids.append(m);uv.append(False);continue
  for u,v,t in planes:
   if not poly:break
   keep=[];rest=[]
   def d(p):return u*p[0]+v*p[1]-t
   for i,p in enumerate(poly):
    q=poly[i-1];a0=d(p);b0=d(q)
    if (a0>0)!=(b0>0):
     cut=tuple(l+(h-l)*a0/(a0-b0) for l,h in zip(p,q))
     keep.append(cut);rest.append(cut)
    (keep if a0>0 else rest).append(p)
   emit(keep,m);poly=rest
trim_plain()
section('11  ·  Moti Masjid')
start('Pearl | outer coping')
def pearl_coping():
 for k in [-1,1]:
  for z,t,H,mt in [(.01,.17,.46,rose),(.46,.22,.108,b),(4.51,.16,.088,b),(5.53,.21,.146,b),(5.68,.26,.07,c),(6.11,.18,.29,b)]:
   box(mt,k*7.454,0,z,t,22.03,H)
   if z>4:box(mt,0,10.959*k,z,15.11,t,H)
  for i in range(54):batt(b,7.46*k,(i-26.5)*.406,6.395,.405,.481,.203,True)
  for i in range(36):batt(b,(i-17.5)*.413,10.962*k,6.395,.412,.48,.205)
  for s in [-1,1]:
   lat(b,k*7.37,s*10.83,0,[(.289,0),(.29,.57),(.195,.69),(.195,5.87),(.311,6.11),(.21,6.53)],12)
   fin(k*7.37,s*10.83,6.52,.93)
  for j in range(3):
   x=-.71+k*(2.11+j*1.76)
   if abs(x)>6.85:continue
   frame(b,x,-11.04,.72,1.54,4.66,.086,.12)
   frame(rose,x,-11.067,.876,1.29,4.31,.044,.117)
pearl_coping()
put('Pearl | outer coping',447,129,0,D)
section('10  ·  Hammam')
start('Baths | recessed surround')
for sign in [-1,1]:
 for i in range(9):
  x=488+(i-4)*2.17
  frame(w,x,129+sign*16.041,1.58,2.08,4.18,.102,.161)
  frame(iv,x,129+sign*16.082,1.73,1.83,3.87,.046,.099)
 for i in range(27):batt(w,488+(i-13)*.749,129+sign*15.79,7.017,.74,.57,.29)
 for z,dz,t in [(1.21,.15,.26),(5.94,.129,.57),(6.21,.16,.74),(6.43,.106,1.14)]:
  box(w,487.75,129+sign*15.87,z,20.86,t,dz)
put('Baths | recessed surround')
