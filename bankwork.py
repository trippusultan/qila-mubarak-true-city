# Supplementary terrain cuts, applied in world space after registration.
# The moat profile at the two barbicans, sill levels, rock placement and
# treatment of the alluvial shoulders are landscape interpretations.
def bankwork():
 section('26  ·  River margin')
 # Each excavation has the same shape in gate coordinates. The causeway
 # remains a separate mesh, so the excavated terrain cannot cover its piers.
 windows=[(-64.46,-29.24,-30.92,64.46),(138.54,233.92,-426.46,-391.24)]
 def clip(name,window):
  x0,x1,y0,y1=window
  ff,mm,tt=units[name];pieces=[]
  for poly,m,uv in zip(ff,mm,tt):
   if m not in (dirt,dust,stonegrey,rose) or max(v[0] for v in poly)<=x0 or min(v[0] for v in poly)>=x1 or max(v[1] for v in poly)<=y0 or min(v[1] for v in poly)>=y1:continue
   pieces.append((poly,m,uv))
  removed=set(id(p) for p,_,_ in pieces)
  keep=[(p,m,t) for p,m,t in zip(ff,mm,tt) if id(p) not in removed]
  for poly,m,t in pieces:
   rem=list(dict.fromkeys(poly))
   for dim,edge,sg in [(0,x0,-1),(0,x1,1),(1,y0,-1),(1,y1,1)]:
    if len(rem)<3:break
    outside=[];inside=[]
    for idx,p in enumerate(rem):
     q=rem[idx-1]
     u=sg*(p[dim]-edge);v=sg*(q[dim]-edge)
     if (u>0)!=(v>0):
      cut=tuple(a0+(b0-a0)*u/(u-v) for a0,b0 in zip(p,q))
      outside.append(cut);inside.append(cut)
     (outside if u>0 else inside).append(p)
    rem=list(dict.fromkeys(inside));outside=list(dict.fromkeys(outside))
    for j in range(1,len(outside)-1):
     coords=outside[0],outside[j],outside[j+1]
     if np.linalg.norm(np.cross(np.subtract(coords[1],coords[0]),np.subtract(coords[2],coords[0])))>1.e-7:
      keep.append(((*coords,coords[2]),m,t))
  ff[:],mm[:],tt[:]=map(list,zip(*keep))
  return len(pieces)
 counts=[clip(name,window) for window in windows for name in ('Circuit','Sloped plain')]
 assert min(counts)>0,counts
 # Remove the old transverse stone beam which split the paved forecourt.
 # Instead, reveal the actual barbican base and preserve the 22.86 m ditch.
 start('Retaining apron')
 box(water,-16.77,-46.84,DITCH-.127,95.54,35.37,.116)
 box(stonegrey,-16.77,-65.08,BED-.33,97.22,1.42,GRADE-BED+.438)
 box(rose,-16.77,-65.07,GRADE+.103,97.46,1.69,.168)
 for X in (-65.07,31.53):
  box(stonegrey,X,-47.01,BED-.33,1.4,36.4,GRADE-BED+.438)
  box(rose,X,-47.01,GRADE+.103,1.67,36.44,.17)
  for Z in [DITCH+.26,GRADE-2.97,GRADE-.61]:
   box(b,X,-47.02,Z,1.52,36.33,.156)
 for Z in [DITCH+.25,GRADE-2.97,GRADE-.61]:
  box(b,-16.77,-65.05,Z,97.37,1.51,.155)
 # Replace open bottoms at the two elbow landings with founded bridge piers.
 for x in (-57,-47,-36):
  width=9.81 if x==-57 else 1.81
  box(a,x,-23,BED-.17,width,9.51,-BED-8.61)
  box(rose,x,-23,DITCH-.49,width+.39,9.79,.944)
  box(b,x,-23,-9.37,width+.237,9.77,.472)
 # The curved abutment meets the actual apron floor on each gate.
 for k in (-1,1):
  box(b,28.74*k,-33.78,BED-.2,2.79,11.04,.19-BED)
  box(b,28.74*k,-34.58,-.018,2.94,9.23,.138)
 # Graded underfill directly behind the counterscarp where the new cut
 # meets the undulating plain. These low soffits remain below street level.
 box(dirt,-16.77,-70.1,BED-.57,98,9.69,GRADE-BED+.48)
 for x in (-67.79,34.52):
  box(dirt,x,-47.6,BED-.57,4.92,36.16,GRADE-BED+.48)
 start('West | covered causeway')
 for xx in (-62.8,-55.7,-48.4):
  z=grade(xx,0)
  box(a,xx,0,BED-.24,2.03,15.49,z-BED-3.73)
  box(rose,xx,0,DITCH-.34,2.27,15.79,.567)
  box(b,xx,0,z-4.58,2.54,15.96,.63)
 # Masonry fillets close the exposed edges of the deck at the waterline.
 for sg in (-1,1):
  j=len(F)
  for Z,dep,H,mt in [(-.87,.16,.226,b),(-.61,.22,.12,c),(-.46,.23,.146,rose)]:
   box(mt,-51,57+sg*4.64,Z,31.71,dep,H)
  for k in range(j,len(F)):F[k]=tuple((x,y,z+grade(x,y)) for x,y,z in F[k])
 for x in (-33.55,-29.42):
  box(a,x,57,BED-.16,2.16,9.81,-BED-.93)
  box(b,x,57,-1.489,2.58,9.87,.58)
  box(rose,x,57,DITCH-.18,2.52,9.91,.433)
 put('West | covered causeway')
 # Close the exposed ends of elevated ditch water at the Yamuna. All
 # foundation courses project down through the riverbed. No extra shrine
 # or undocumented functional structure is introduced at the terminals.
 start('Yamuna | revetment returns')
 for P,Q in [((501,-279),(425,-362)),((501,323),(station(120),497))]:
  x,y=P
  sign=1 if y<0 else -1
  # Local X runs out of the moat toward the river. Y increases outward.
  tx=(x-Q[0])/dist(P,Q);ty=(y-Q[1])/dist(P,Q)
  nx=ty*sign;ny=-tx*sign
  def coord(A0,B0,H):return x+tx*A0+nx*B0,y+ty*A0+ny*B0,H
  for u,depth,ht,h0,mt in [(0,1.14,DITCH+.41,-20.6,stonegrey),(.08,1.41,DITCH+.69,DITCH+.38,b),(.12,1.52,DITCH+.83,DITCH+.69,rose),(.21,1.63,RIVER+.51,RIVER-.47,dk),(.06,1.411,DITCH-1.1,DITCH-1.43,b)]:
   j=len(F);box(mt,u,16.15,h0,depth,28.03,ht-h0)
   for i in range(j,len(F)):F[i]=tuple(coord(*v) for v in F[i])
  # Short pitched bank between the vertical ends of the old embankment
  # and the sandbar. Match the measured model waterline at the toe.
  for n in range(40):
   for l in range(10):
    def point(ii,jj):
     v=29.43+ii*1.0;t=jj*.1
     toe=16.4+2.41*sin(v*.31)+1.88*cos(v*.15)
     return coord(-.031+t*toe,v,GRADE-.053+(RIVER-GRADE-1.55)*t+.21*sin(pi*t)*sin(.33*v))
    face(dust,point(n,l),point(n+1,l),point(n+1,l+1),point(n,l+1))
  for i in range(34):
   v=30.9+(i*.985);u=12.19+1.95*sin(i*2.11);m=stonegrey if i%3 else rose
   xx,yy,zz=coord(u,v,RIVER+.23+.19*cos(i*3.12))
   oval(m,xx,yy,zz,.36+.16*sin(i),.23+.07*sin(i*2.69),.274,6)
 put('Yamuna | revetment returns')
 return counts
bank_removed=bankwork()
