"""Four standalone publication figures: release, dive, catch and payout."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Arc
from .model import ReleaseStudy, propagate_mother, R_EARTH
from .loads import payout

HERE=Path(__file__).resolve().parent
BLUE='#1769aa';GREEN='#07816f';ORANGE='#ba6528';INK='#203348';GRAY='#617281'


def arrow(ax,a,b,color,scale=16):
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color=color,lw=2,mutation_scale=scale))


def figure(title,subtitle):
    fig=plt.figure(figsize=(12,8))
    fig.text(.055,.935,title,fontsize=25,weight='bold')
    fig.text(.055,.88,subtitle,fontsize=13,color=GRAY)
    return fig


def save(fig,name):
    folder=HERE/'images';folder.mkdir(exist_ok=True)
    fig.savefig(folder/f'260km_15min_{name}.svg')
    fig.savefig(folder/f'260km_15min_{name}.png',dpi=130)
    plt.close(fig)


def main():
    r=json.loads((HERE/'reference_results.json').read_text());c=r['selected'];study=ReleaseStudy()
    mass=r['spacecraft_mass_each_kg'];end=c['encounter_s']
    mother=propagate_mother(np.array(c['initial_state']),-300,end,tight=True)
    times=np.linspace(-300,end,1001);cc=study.collector.sol(times);mm=mother.sol(times)
    after=payout(c['collector_encounter_state'],c['mother_encounter_state'],mass,r['capture_g'],return_solution=True)
    pt=np.linspace(0,after.t[-1],501);p=after.sol(pt);separation=np.linalg.norm(p[4:6]-p[:2],axis=0)/1000
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'svg.fonttype':'none',
                         'text.color':INK,'axes.labelcolor':INK,'savefig.facecolor':'white'})

    fig=figure('1. Release five minutes before perigee.',
               'Elliptical sister ships • 260 km tether • reeling inward at release')
    ax=fig.add_axes([.09,.23,.48,.57]);ax.set_aspect('equal')
    v=np.array([c['initial_ahead_km'],c['initial_outward_km']])
    ax.plot([0,v[0]],[0,v[1]],color=GRAY,lw=3)
    ax.scatter([0,v[0]],[0,v[1]],s=100,c=[GREEN,BLUE],zorder=4)
    ax.plot([0,0],[0,245],color='#b3bdc5',ls='--')
    ax.add_patch(Arc((0,0),170,170,theta1=50,theta2=90,color=GRAY))
    ax.text(18,86,'40°',fontsize=13)
    ax.text(v[0],v[1]+15,'Mothership',color=BLUE,ha='center')
    ax.text(-4,-22,'Collector',color=GREEN,ha='center')
    ax.text(105,164,'260 km',rotation=50,ha='center',color=GRAY)
    arrow(ax,.73*v,.55*v,ORANGE)
    ax.text(155,82,'Reel inward\n391 m/s',color=ORANGE,ha='center',fontsize=12)
    # Plot coordinates reverse the inertial handedness: prograde is clockwise here.
    center=v/2;angle=np.deg2rad(np.linspace(135,30,45));curve=center[:,None]+43*np.array([np.cos(angle),np.sin(angle)])
    ax.plot(*curve,color=ORANGE,lw=1.7);arrow(ax,curve[:,-5],curve[:,-1],ORANGE)
    ax.text(27,190,'Prograde spin\n1.416°/min',color=ORANGE,ha='center',fontsize=11)
    ax.set(xlim=(-45,225),ylim=(-35,250),xlabel='Forward along flight direction → (km)',ylabel='Outward from collector (km)')
    ax.spines[['top','right']].set_visible(False);ax.grid(alpha=.15)
    fig.text(.64,.68,'Both craft orbit prograde.',fontsize=16,weight='bold')
    fig.text(.64,.55,'The tether is tilted 40°\nahead of the outward radial.',fontsize=13,linespacing=1.6)
    fig.text(.64,.39,'Its inertial spin is slower\nthan the local radial direction\nrotates around Earth.',fontsize=13,linespacing=1.6)
    fig.text(.055,.11,'391 m/s is the shortening rate—not the rotational tip speed.',fontsize=13)
    fig.text(.055,.045,'Selected 260 km / +15 min flight reference. Release geometry to scale; arrows illustrate motion.',fontsize=10,color=GRAY)
    save(fig,'release')

    fig=figure('2. Dive independently, then meet on ascent.',
               'Release at −5 minutes • collection at perigee • catch at +15 minutes')
    ax=fig.add_axes([.13,.15,.74,.68]);ax.set_aspect('equal');ax.axis('off')
    R=R_EARTH/1000;ax.add_patch(Circle((0,0),R+110,fc='#d8eff7',ec='none'))
    ax.add_patch(Circle((0,0),R,fc='#d6e8d3',ec='#85aa90',lw=1))
    ax.set(xlim=(-10000,11000),ylim=(-7700,9500));ax.text(0,0,'EARTH',ha='center',fontsize=24,color='#5d8665',weight='bold')
    def xy(y):return np.array([y[1],y[0]])/1000
    ax.plot(*xy(cc),color=GREEN,lw=2.8,label='Collector')
    ax.plot(*xy(mm),color=BLUE,lw=2,ls='--',label='Mothership')
    for y in [cc,mm]:
        for i in [220,600]:arrow(ax,xy(y[:,i-20]),xy(y[:,i+20]),GREEN if y is cc else BLUE)
    ax.plot([xy(cc[:,0])[0],xy(mm[:,0])[0]],[xy(cc[:,0])[1],xy(mm[:,0])[1]],color=GRAY,lw=2)
    for label,point,labelpos,color in [
        ('Release −5 min',xy(mm[:,0]),(-9500,8200),GRAY),
        ('Perigee: 84 km',xy(study.collector.sol(0)),(1600,8200),GREEN),
        ('Catch +15 min\n~379 km altitude',xy(cc[:,-1]),(6500,4500),ORANGE)]:
        ax.scatter(*point,s=45,color=color,zorder=5)
        ax.annotate(label,xy=point,xytext=labelpos,fontsize=12,color=color,arrowprops=dict(arrowstyle='-',color=color))
    ax.legend(loc='lower left',frameon=False,fontsize=12)
    fig.text(.055,.105,'20 minutes disconnected. The mothership stays above 207 km before the catch.',fontsize=13)
    fig.text(.055,.045,'Positions drawn to scale; the two trajectories nearly overlap. Selected original 2,436 t per-craft reference.',fontsize=10,color=GRAY)
    save(fig,'dive')

    fig=figure('3. Make the connection at the close pass.',
               '15 minutes after perigee • about 379 km altitude • 1 km closest separation')
    ax=fig.add_axes([.13,.28,.75,.48]);ax.set_aspect('equal');ax.axis('off')
    collector=np.array(c['collector_encounter_state']);motherstate=np.array(c['mother_encounter_state'])
    er=collector[:2]/np.linalg.norm(collector[:2]);et=np.array([-er[1],er[0]])
    dr=motherstate[:2]-collector[:2];dv=motherstate[2:]-collector[2:]
    pos=np.array([dr@et,dr@er])/1000;rel=np.array([dv@et,dv@er])
    ax.scatter([0,pos[0]],[0,pos[1]],s=120,c=[GREEN,BLUE],zorder=4)
    ax.plot([0,pos[0]],[0,pos[1]],color=ORANGE,ls='--',lw=2)
    arrow(ax,pos,pos+rel/np.linalg.norm(rel)*1.1,BLUE)
    ax.text(-.5,.25,'Collector',color=GREEN,fontsize=15)
    ax.text(pos[0]+.15,pos[1]+.06,'Mothership',color=BLUE,fontsize=15)
    ax.text(-.72,-.35,'1 km\nseparation',color=ORANGE,ha='right',fontsize=13)
    ax.text(.45,-1.35,'Relative motion\n130 m/s',fontsize=13)
    ax.set(xlim=(-1.1,2.2),ylim=(-1.65,.6))
    fig.text(.055,.20,'View follows the collector: right is forward; up is outward.',fontsize=13)
    fig.text(.055,.12,'Equal sharing of velocity matching is about 65 m/s per connector head.',fontsize=13)
    fig.text(.055,.045,'Connector engagement is conceptual. The next calculation starts with an ideal taut line; no impact is simulated.',fontsize=10,color=GRAY)
    save(fig,'catch')

    fig=figure('4. Let the line pay out under controlled tension.',
               'The tether spreads the acceleration over several minutes after engagement.')
    ax=fig.add_axes([.11,.27,.82,.50]);ax.plot(15+pt/60,separation,color=ORANGE,lw=3)
    ax.scatter([15,15+pt[-1]/60],[separation[0],separation[-1]],color=ORANGE,s=55)
    ax.annotate('22.6 km maximum separation',xy=(15+pt[-1]/60,separation[-1]),xytext=(17.2,25.3),
                fontsize=12,arrowprops=dict(arrowstyle='-',color=GRAY))
    ax.set(xlabel='Minutes after collector perigee',ylabel='Separation (km)',ylim=(0,28),xlim=(15,21.2))
    ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
    fig.text(.11,.17,'0.02 g on each craft • 478 kN tension • 5.62 minutes of payout',fontsize=14)
    fig.text(.11,.105,'At the maximum: radial separation stops; relative speed is about 0.52 m/s.',fontsize=12)
    fig.text(.055,.045,'Original equal-mass reference: 2,436 t per craft. Ideal massless line; retrieval and the next connected orbit are not solved.',fontsize=10,color=GRAY)
    save(fig,'payout')


if __name__=='__main__':main()
