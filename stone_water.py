# Continuous carved lotus lining under the individual petals at Rang Mahal.
section('07  ·  Rang Mahal')
start('Lotus basin | marble lining')
def lotus_basin():
 X=488
 i=len(F)
 lat(w,X,0,1.148,[(0,0),(4.077,0),(4.077,.105),(3.969,.154),(3.852,.179),(3.686,.171),(3.62,.122),(3.516,.109),(3.41,.092),(0,.092)],128)
 smooth[id(F)].append((i,len(F)))
 for i in range(24):
  t=i*tau/24
  def p(rad,theta,height):return X+rad*cos(theta),rad*sin(theta),height
  for j in range(12):
   theta=t+.224*(j/12-.5)
   nxt=theta+.224/12
   a0=sin(pi*j/12);b0=sin(pi*(j+1)/12)
   face(pearl,p(3.913,theta,1.32),p(3.913,nxt,1.32),p(3.57-.28*b0,nxt,1.31+.089*b0),p(3.57-.28*a0,theta,1.31+.089*a0))
 for k in range(48):
  t=k*tau/48
  u,v=cos(t),sin(t)
  face(ja,(X+3.99*u,3.99*v,1.328),(X+3.996*cos(t+.067),3.996*sin(t+.067),1.331),(X+4.014*cos(t+.067),4.014*sin(t+.067),1.318),(X+4.011*u,4.011*v,1.315))
lotus_basin()
put('Lotus basin | marble lining')
