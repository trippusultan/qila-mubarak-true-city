import kit as K,os
from math import *
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in ['principles','carving','fittings','tower','walls','palace','pearl','garden','detail','khas','riverfront','court','inlay','finaldetail','precinct','waterworks','craft','residences','finishwork','ground','register','seams','epigraphy','conservation','porch','letters','bankwork','rooms','burj','landing','rain_pavilions','stone_water','interior_joinery','roof_details','exterior_joints','market_enclosure','water_sheet']:
 exec(compile(open(f+'.py',encoding='utf8').read(),f+'.py','exec'),vars(K))
exec(compile(open('route.py',encoding='utf8').read(),'route.py','exec'),vars(K))
DUR=96
shots=[(n,K.xyz(e),K.xyz(E),K.xyz(t),K.xyz(T),l) for n,l,e,E,t,T,_,_,_,_ in K.tour]
sun=np.array([-.794,-.412,.419]);sun=sun/np.linalg.norm(sun)
def camera(frame):
 i=int(min(len(shots)-1,(frame-1)//DUR));t=((frame-1)%DUR)/(DUR-1)
 _,a,b,c,d,l=shots[i];u=t*.68+.32*t*t*(3-2*t)
 return np.array(a)*(1-u)+np.array(b)*u,np.array(c)*(1-u)+np.array(d)*u,l
def motion(x,y,r,k,t):
 phase=x*.61+y
 if k==2:
  q=2.5*sin(.37*t+phase);return x+q*sin(r),y-q*cos(r),0,r+pi*(.5-.5*tanh(13*cos(.37*t+phase)))
 if k==3:
  a=t*.25+phase;return x+21*cos(a),y+18*sin(a),1.7*sin(t*.58+phase),a+pi/2
 return x,y,0,r+(.06*sin(1.44*t+phase) if k==1 else 0)
