"""Draw the saved finite maneuver at true orbital scale, plus preparation history."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from .paired_maneuver import prepare,flight,forcing,ReleaseStudy,R_EARTH

HERE=Path(__file__).resolve().parent
BLUE='#1769aa';GREEN='#07816f';ORANGE='#ba6528';GRAY='#617281'

def save(fig,name):
 fig.savefig(HERE/'images'/f'{name}.svg');fig.savefig(HERE/'images'/f'{name}.png',dpi=150);plt.close(fig)

def main():
 plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','savefig.facecolor':'white','font.size':11})
 r=json.loads((HERE/'paired_maneuver_results.json').read_text())['selected']
 pieces,y,release,_=prepare(r['inputs']['x']);f=flight(y,forcing(ReleaseStudy()),None)
 peri=release+f['perigee'];enc=f['encounter']
 ts=np.linspace(0,enc,1400);cs=np.array([f['collector'](t) for t in ts]);ms=f['m'].at(ts)
 fig=plt.figure(figsize=(14,8));ax=fig.add_axes([.02,.09,.66,.77]);ax.set_aspect('equal');ax.axis('off')
 fig.text(.045,.94,'One prepared dive and return',fontsize=25,weight='bold',color='#203746')
 fig.text(.045,.89,'Finite pusher + controlled tension • both craft recoil • no thrust during this arc',color=GRAY)
 ax.add_patch(Circle((0,0),(R_EARTH+100000)/1000,fc='#dceff7',ec='none'))
 ax.add_patch(Circle((0,0),R_EARTH/1000,fc='#d9e9d5',ec='#8aa792'))
 ax.text(0,0,'EARTH',ha='center',color='#5d8665',fontsize=17,weight='bold')
 for _,_,sol in pieces:
  z=sol.sol(np.linspace(sol.t[0],sol.t[-1],100))
  ax.plot(z[0]/1000,z[1]/1000,color=GREEN,lw=2);ax.plot(z[4]/1000,z[5]/1000,color=BLUE,lw=1.7)
 ax.plot(cs[:,0]/1000,cs[:,1]/1000,color=GREEN,lw=2,label='Collector')
 ax.plot(ms[:,0]/1000,ms[:,1]/1000,color=BLUE,lw=1.7,ls='--',label='Mothership')
 for arr,index,color in [(cs,600,GREEN),(ms,950,BLUE)]:
  ax.annotate('',xy=arr[index+35,:2]/1000,xytext=arr[index,:2]/1000,arrowprops=dict(arrowstyle='-|>',color=color,lw=2))
 points=[pieces[0][2].y[:2,-1],pieces[2][2].y[:2,0],y[:2],f['collector'](f['perigee'])[:2],cs[-1,:2]]
 for z in [pieces[0][2].y[:,-1],pieces[2][2].y[:,0],y]:
  ax.plot([z[0]/1000,z[4]/1000],[z[1]/1000,z[5]/1000],color=ORANGE,lw=2,zorder=6)
  ax.scatter(z[4]/1000,z[5]/1000,marker='s',s=25,color=BLUE,zorder=7)
 for number,p in enumerate(points,1):
  ax.scatter(* (p/1000),s=150,color=ORANGE,zorder=8)
  ax.text(*(p/1000),str(number),ha='center',va='center',color='white',fontsize=10,weight='bold',zorder=9)
 ax.legend(loc='lower left',frameon=False)
 ax.set_xlim(-18500,9000);ax.set_ylim(-12500,10500)
 fig.text(.70,.80,'Times relative to collection perigee',fontsize=12,weight='bold',color='#203746')
 push,drift,pull=r['events']
 rows=[('1  Push',f"{push['start_min']:+.1f} min • {push['duration_s']:.0f} seconds\n{push['end']['length_rate_m_s']:.0f} m/s • 2 km effective stroke"),
       ('2  Begin tether loading',f"{pull['start_min']:+.1f} min\n{pull['start']['separation_km']:.0f} km apart; still separating"),
       ('3  Release',f"{r['release_min']:+.1f} min\n{-pull['end']['length_rate_m_s']:.0f} m/s inward; {pull['end']['separation_km']:.0f} km apart"),
       ('4  Collect',f"0 min\nCollector {r['collector_actual_perigee_km']:.1f} km; mother perigee 220 km"),
       ('5  Encounter',f"{r['encounter_min']:+.1f} min • {r['encounter_altitude_km']:,.0f} km altitude\n1 km miss; {r['encounter_speed_m_s']:.0f} m/s relative speed")]
 for i,(title,body) in enumerate(rows):
  yy=.73-i*.135;fig.text(.70,yy,title,fontsize=13,color=ORANGE,weight='bold');fig.text(.70,yy-.065,body,fontsize=10.5,linespacing=1.5,color='#203746')
 fig.text(.045,.04,'Orbital geometry is to scale. Capture/retrieval, cable inertia and next-cycle restoration remain unsolved.',fontsize=10,color=GRAY)
 save(fig,'paired_prepared_orbit')
 fig,axs=plt.subplots(3,1,figsize=(12,8),sharex=True)
 for name,acc,sol in pieces:
  t=np.linspace(sol.t[0],sol.t[-1],601);z=sol.sol(t);dr=z[:2]-z[4:6];dv=z[2:4]-z[6:8];L=np.linalg.norm(dr,axis=0);rate=np.sum(dr*dv,axis=0)/L;x=(t-peri)/60
  color={'push':ORANGE,'drift':GRAY,'pull':BLUE}[name]
  axs[0].plot(x,L/1000,color=color,lw=2.5,label=name.capitalize());axs[1].plot(x,rate,color=color,lw=2.5)
  axs[2].plot(x,np.full_like(x,abs(acc)/2/9.80665),color=color,lw=2.5)
  for a in axs:a.axvspan(x[0],x[-1],color=color,alpha=.06)
 axs[0].set_ylabel('Separation (km)');axs[0].legend(loc='upper left',frameon=False,ncol=3)
 axs[1].set_ylabel('Line length rate (m/s)');axs[1].axhline(0,color='black',lw=.8);axs[1].text(.02,.06,'Positive: paying out   |   Negative: reeling in',transform=axs[1].transAxes,color=GRAY,fontsize=10)
 axs[2].set_ylabel('Load on each craft (g)');axs[2].set_xlabel('Time relative to collection perigee (minutes)')
 for a in axs:a.grid(alpha=.2)
 fig.suptitle('Preparation begins high in the orbit',fontsize=21,weight='bold')
 fig.text(.5,.925,'The reel first brakes outward motion; powered inward motion begins only after maximum separation.',ha='center',fontsize=11,color=GRAY)
 fig.tight_layout(rect=[0,.02,1,.90]);save(fig,'paired_preparation_history')

if __name__=='__main__':main()
