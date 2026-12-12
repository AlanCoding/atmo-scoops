"""SVG/PNG of the 216 km, forty-minute counterspin encounter."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Arc
HERE=Path(__file__).resolve().parent
from .model import ReleaseStudy, propagate_mother, R_EARTH
study=ReleaseStudy()
case=json.loads((HERE/'results.json').read_text())['zero_reel_40min']
T=case['encounter_s'];sol=propagate_mother(np.array(case['initial_state']),study.release_s,T+30,tight=True)
col=study.collector;tt=np.linspace(-300,T,1601);cs=col.sol(tt);ms=sol.sol(tt)
BLUE='#1769aa';TEAL='#07816f';RED='#c44a35';INK='#203348';GRAY='#657789'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'svg.fonttype':'none','text.color':INK,'axes.labelcolor':INK,'xtick.color':GRAY,'ytick.color':GRAY,'axes.edgecolor':'#b9c7d2','savefig.facecolor':'white'})
def arrow(ax,a,b,color,lw=2):
 ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color=color,lw=lw,mutation_scale=16))
fig=plt.figure(figsize=(17,12))
fig.text(.035,.955,'Counter-rotating release → close pass on the ascent',fontsize=24,weight='bold')
fig.text(.035,.918,'216 km tether at release  •  release −5 min  •  encounter +40 min  •  no thrust during free flight',fontsize=14,color=GRAY)

# A local release view; equal positional scales, arrow shows attitude spin only.
ax=fig.add_axes([.055,.57,.32,.29]);ax.set_aspect('equal');ax.set(xlim=(-195,155),ylim=(-40,275))
ax.spines[['top','right']].set_visible(False);ax.grid(color='#e7eef3')
ax.set_xlabel('Behind ←  distance (km)  → Forward',fontsize=11);ax.set_ylabel('Outward / away from Earth (km)',fontsize=11)
fig.text(.045,.875,'A  Release geometry',fontsize=18,weight='bold')
mr=np.array([case['initial_ahead_km'],case['initial_outward_km']]);cr=np.array([0.,0.])
ax.plot([0,mr[0]],[0,mr[1]],color='#536575',lw=2)
ax.plot([0,0],[0,235],ls='--',color='#b0bcc7',lw=1)
ax.scatter(*mr,s=100,color=BLUE,zorder=5);ax.scatter(0,0,s=100,color=TEAL,zorder=5)
ax.text(mr[0]-2,mr[1]+15,'Mothership',color=BLUE,fontsize=12,ha='center')
ax.text(8,-15,'Collector',color=TEAL,fontsize=12)
ax.text(-13,110,'216 km',rotation=68,fontsize=12,color=GRAY)
ax.text(9,212,'22° behind\nradial',fontsize=11,color=GRAY)
ax.add_patch(Arc((0,0),390,390,theta1=90,theta2=112.072,color=GRAY,lw=1))
center=mr/2;angles=np.deg2rad(np.linspace(40,160,60));arc=center[:,None]+55*np.array([np.cos(angles),np.sin(angles)])
ax.plot(arc[0],arc[1],color=RED,lw=2);arrow(ax,arc[:,-4],arc[:,-1],RED)
ax.text(-180,68,'Counter-spin\n2.98°/min',color=RED,fontsize=12)
fig.text(.045,.515,'Both craft still travel forward. The upper craft starts\n174 m/s slower tangentially. Red arrow shows spin,\nnot either craft’s flight direction.',fontsize=12,linespacing=1.5,va='top')

# B literal Earth-centered paths. Coordinate swap keeps perigee at top, moving right.
ax=fig.add_axes([.43,.255,.55,.62]);ax.set_aspect('equal');ax.axis('off');ax.set(xlim=(-9100,10200),ylim=(-8900,9100))
fig.text(.445,.875,'B  Both trajectories, viewed from above the orbital plane',fontsize=17,weight='bold')
R=R_EARTH/1000
ax.add_patch(Circle((0,0),R+100,facecolor='#dceff7',edgecolor='none',zorder=0))
ax.add_patch(Circle((0,0),R,facecolor='#d3e7d4',edgecolor='#80a899',lw=1.3,zorder=1))
ax.text(-1700,200,'EARTH',fontsize=24,color='#588674',weight='bold')
ax.text(-2250,-420,'Trajectories drawn to scale',fontsize=11,color='#588674')
cp=np.array([cs[1],cs[0]])/1000;mp=np.array([ms[1],ms[0]])/1000
ax.plot(cp[0],cp[1],color=TEAL,lw=2.7,label='Collector',zorder=3)
ax.plot(mp[0],mp[1],color=BLUE,lw=2.2,ls=(0,(6,2)),label='Mothership',zorder=4)
for time in [420,1250,2050]:
 i=int((time+300)/(T+300)*1600)
 arrow(ax,cp[:,i-10],cp[:,i+10],TEAL)
for time in [750,1660]:
 i=int((time+300)/(T+300)*1600)
 arrow(ax,mp[:,i-10],mp[:,i+10],BLUE)
ax.plot([cp[0,0],mp[0,0]],[cp[1,0],mp[1,0]],color=GRAY,lw=2)
ax.scatter(*cp[:,0],s=45,color=TEAL,zorder=7);ax.scatter(*mp[:,0],s=45,color=BLUE,zorder=7)
ax.annotate('Release −5 min\n216 km apart',xy=mp[:,0],xytext=(-8500,7650),fontsize=12,
 arrowprops=dict(arrowstyle='-',color=GRAY),color=INK)
peri=col.sol(0);pp=np.array([peri[1],peri[0]])/1000
ax.scatter(*pp,s=40,color=TEAL,zorder=7)
ax.annotate('Collector perigee\n84 km altitude',xy=pp,xytext=(2200,7800),fontsize=12,
 arrowprops=dict(arrowstyle='-',color=GRAY),color=INK)
ax.scatter(*cp[:,-1],s=75,facecolor='white',edgecolor=RED,lw=2,zorder=8)
ax.annotate('Close pass +40 min\n1 km separation\n~1,213 km altitude',xy=cp[:,-1],xytext=(5800,-7400),fontsize=12,
 arrowprops=dict(arrowstyle='-',color=RED),color=RED)
ax.legend(loc='upper left',bbox_to_anchor=(.025,.84),frameon=False,fontsize=12)
ax.text(-8300,-6100,'Arrows show flight direction.\nThe tracks nearly overlap at this scale.\nNo tether is connected along these arcs.',fontsize=11,color=GRAY,linespacing=1.5)

# C local near-encounter trajectories: subtract the moving collector reference,
# but show instantaneous inertial velocity arrows separately, explicitly scaled.
fig.text(.045,.435,'C  Directions at the close pass',fontsize=18,weight='bold')
ax=fig.add_axes([.055,.235,.32,.165]);ax.set_aspect('equal');ax.set(xlim=(-.45,4.4),ylim=(-1.03,.75));ax.axis('off')
c=col.sol(T);m=sol.sol(T);er=c[:2]/np.linalg.norm(c[:2]);et=np.array([-er[1],er[0]])
r=np.array([(m[:2]-c[:2])@et,(m[:2]-c[:2])@er])/1000
vc=np.array([c[2:]@et,c[2:]@er]);vm=np.array([m[2:]@et,m[2:]@er]);scale=3/np.linalg.norm(vc)
ax.plot([0,r[0]],[0,r[1]],ls='--',color=GRAY,lw=1.2)
ax.scatter(0,0,s=75,color=TEAL);ax.scatter(*r,s=75,color=BLUE)
arrow(ax,(0,0),scale*vc,TEAL,lw=2.5);arrow(ax,r,r+scale*vm,BLUE,lw=2.5)
ax.text(-.25,.36,'Collector: 6.975 km/s',fontsize=12,color=TEAL)
ax.text(.95,-.78,'Mothership: 7.044 km/s',fontsize=12,color=BLUE)
ax.text(-.35,-.48,'1 km',fontsize=11,color=GRAY)
ax.text(2.8,.50,'Forward →',fontsize=10,color=GRAY)
fig.text(.045,.235,'Both fly in almost the same direction. Relative motion\nis 159 m/s: 61 m/s forward and 147 m/s outward.\nArrows show the two inertial velocities.',fontsize=12,linespacing=1.5,va='top')

fig.text(.045,.125,'POWER DISCONNECTED',fontsize=12,color=RED,weight='bold')
bar=fig.add_axes([.27,.105,.65,.042]);bar.set(xlim=(-5,98.75),ylim=(0,1));bar.axis('off')
bar.plot([-5,40],[.5,.5],color=RED,lw=8,solid_capstyle='butt');bar.plot([40,98.75],[.5,.5],color='#dce5ec',lw=8,solid_capstyle='butt')
for time,label in [(-5,'Release −5'),(0,'Perigee 0'),(40,'Catch +40'),(49.38,'Apogee ~49'),(98.75,'Next perigee ~99 min')]:
 bar.plot([time,time],[.30,.7],color=GRAY,lw=1)
 bar.text(time,1.25 if time in [0,49.38] else -.12,label,ha='center',va='bottom' if time in [0,49.38] else 'top',fontsize=9)
fig.text(.045,.065,'45 minutes without tether power. This is a targeted free-flight encounter, not a solved capture or repeating tether cycle.',fontsize=12,weight='bold')
fig.text(.045,.025,'Mother drag/thrust omitted; collector drag prescribed. Mother minimum altitude ~199 km. Symbols and velocity arrows are schematic; orbital paths are calculated.',fontsize=10,color=GRAY)
out=HERE/'images';out.mkdir(exist_ok=True)
fig.savefig(out/'216km_40min_encounter.svg');fig.savefig(out/'216km_40min_encounter.png',dpi=140)
plt.close(fig)
print(out)

# New reeling cases; actual mother altitudes and actual separation histories.
report=json.loads((HERE/'results.json').read_text())
fig,axes=plt.subplots(1,2,figsize=(14,7.8))
fig.subplots_adjust(left=.07,right=.97,bottom=.29,top=.80,wspace=.27)
fig.text(.045,.94,'Reeling in before release: a catch 10–15 minutes after perigee',fontsize=20,weight='bold')
fig.text(.045,.89,'Both examples retain counter-rotation and target a 1 km pass. Release is five minutes before perigee.',fontsize=12,color=GRAY)
colors=['#7a49a5',BLUE]
for row,color in zip(report['cases'][:2],colors):
    end=row['encounter_s'];times=np.linspace(-300,end,601)
    mother=propagate_mother(np.array(row['initial_state']),-300,end,tight=True)
    mm=mother.sol(times);cc=study.collector.sol(times)
    altitude=(np.linalg.norm(mm[:2],axis=0)-R_EARTH)/1000
    distance=np.linalg.norm(mm[:2]-cc[:2],axis=0)/1000
    label=f"{end/60:.0f}-minute catch; {row['length_m']/1000:.0f} km release tether"
    axes[0].plot(times/60,altitude,color=color,lw=2.5,label=label)
    axes[1].plot(times/60,distance,color=color,lw=2.5,label=label)
    axes[0].scatter(end/60,altitude[-1],s=45,color=color,zorder=5)
    axes[1].scatter(end/60,distance[-1],s=45,color=color,zorder=5)
times=np.linspace(-300,900,601);cc=study.collector.sol(times)
axes[0].plot(times/60,(np.linalg.norm(cc[:2],axis=0)-R_EARTH)/1000,color=TEAL,lw=1.8,ls='--',label='Collector reference')
axes[0].axhspan(0,200,color='#fff1eb',zorder=0)
axes[0].axhline(200,color=RED,lw=1.3,ls=':')
axes[0].text(-4.5,209,'200 km mothership floor',color=RED,fontsize=10)
axes[0].set(ylabel='Altitude above Earth (km)',ylim=(60,590),title='Mothership altitude stays above the floor')
axes[1].set(ylabel='Distance between craft (km)',ylim=(0,480),title='Separation closes to 1 km')
for ax in axes:
    ax.set(xlabel='Minutes from collector perigee',xlim=(-5,15));ax.grid(color='#e7edf2');ax.spines[['top','right']].set_visible(False)
    ax.axvline(0,color=GRAY,lw=1,ls=':')
axes[0].legend(fontsize=9,loc='upper right',frameon=False)
fig.text(.07,.19,'10-minute catch: 804 m/s reel-in at release • 388 m/s capture speed • mother stays above 203 km',fontsize=12,color=colors[0],weight='bold')
fig.text(.07,.13,'15-minute catch: 490 m/s reel-in at release • 198 m/s capture speed • mother stays above 206 km',fontsize=12,color=colors[1],weight='bold')
fig.text(.07,.075,'Power gap: 15 or 20 minutes including the inbound five minutes. Reel speed is the rate of shortening the full tether.',fontsize=11)
fig.text(.07,.025,'Targeted endpoint states only: prior connected motion, finite tether mass, mother drag, reel hardware and capture loads remain unsolved.',fontsize=10,color=GRAY)
fig.savefig(out/'reel_in_10_15_minutes.svg');fig.savefig(out/'reel_in_10_15_minutes.png',dpi=140);plt.close(fig)
