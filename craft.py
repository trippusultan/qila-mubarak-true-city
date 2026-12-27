def casement(x,y,z,sg):
 # Rectangular gallery windows. Local Y faces outward.
 for k in [-1,1]:
  box(a,x+k*.979,y,z,.456,.81,3.87)
  box(b,x+k*.773,y+.39*sg,z+.46,.124,.21,2.72)
  box(c,x+k*.723,y+.449*sg,z+.54,.063,.18,2.54)
  j=len(F)
  box(wood,.326*k,0,0,.652,.092,2.26)
  for u in [.041,1.181]:
   frame(rose,.326*k,.051*sg,u,.59,1.038,.069,.067)
   for v in range(5):box(wood,.326*k,sg*.057,u+.113+v*.185,.436,.09,.069)
  for u in [.27,1.84]:
   box(dk,.184*k,.094*sg,u,.37,.063,.072)
   for l in (.04,.29):oval(cu,l*k,.134*sg,u+.033,.023,.016,.025,6)
  rot(j,x-.688*k,y+sg*.19,sg*k*(.96 if int(x)%3 else .41),z+.667)
 for u,H in [(0,.66),(2.96,.93)]:box(a,x,y,z+u,1.51,.8,H)
 for u in [.54,2.98]:box(b,x,y+.43*sg,z+u,1.83,.46,.143)
 for k in range(7):box(c,x+(k-3)*.203,y+.44*sg,z+3.33,.131,.27,.284)
def rectangular(x,y,z,W,h,op,s):
 for k in [-1,1]:
  box(a,x+k*(W+op)/4,y,z,(W-op)/2,.72,h)
  box(b,x+k*(op+.171)/2,y+.41*s,z,.184,.24,2.83)
 box(a,x,y,z+2.81,op,.72,h-2.81)
 for u,L in [(2.7,.18),(3.16,.11)]:box(c,x,y+.411*s,z+u,op+.49,.43,L)
 frame(b,x,y+s*.438,z+3.33,op+.28,1.77,.105,.175)
 for i in [-1,0,1]:frame(c,x+i*.461,y+s*.489,z+3.49,.4,1.39,.035,.12)
def rooflet(x):
 z=14.05
 for i in range(8):
  t=i*pi/4
  X=x+1.49*cos(t);Y=-4.71+1.49*sin(t)
  lat(b,X,Y,z,[(.181,0),(.182,.24),(.099,.33),(.085,1.97),(.167,2.08),(.173,2.24)],12)
  j=len(F);arch(b,0,-1.378,0,.959,1.61,.433,2.24,.18,7);rot(j,x,-4.71,t+pi/8,z)
 lat(b,x,-4.71,z,[(0,-.65),(1.92,-.65),(1.88,0),(0,0)],8)
 lat(b,x,-4.71,z,[(0,2.16),(1.66,2.16),(2.16,2.33),(2.16,2.46),(1.61,2.5)],8)
 kupola(b,x,-4.71,z+2.49,1.61,1.29,0,False)
