"""Three uncluttered views of the original circular-station reference."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from atmo_scoops.orbit import R_EARTH
from investigations.v2_reel_capture.loads import payout

HERE=Path(__file__).resolve().parent
BLUE='#1769aa';GREEN='#07816f';ORANGE='#ba6528';GRAY='#617281'


def save(fig,name):
    folder=HERE/'images';folder.mkdir(exist_ok=True)
    fig.savefig(folder/f'{name}.svg');fig.savefig(folder/f'{name}.png',dpi=130)
    plt.close(fig)


def frame(title,subtitle):
    fig=plt.figure(figsize=(12,7.5))
    fig.text(.055,.935,title,fontsize=23,weight='bold',color='#203746')
    fig.text(.055,.88,subtitle,fontsize=12,color=GRAY)
    return fig


def main():
    r=json.loads((HERE/'results.json').read_text());c=r['cases'][0];q=r['assumptions']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'svg.fonttype':'none','savefig.facecolor':'white'})
    fig=frame('1. Launch high. Collect low. Return to the station.',
              'Circular station • elliptical collector • five atmospheric passages per sortie')
    ax=fig.add_axes([.03,.12,.65,.70]);ax.set_aspect('equal');ax.axis('off')
    R=R_EARTH/1000;rm=c['mother_radius_m']/1000;rp=R+q['perigee_km']
    ax.add_patch(Circle((0,0),R+150,fc='#d9eff7',ec='none'))
    ax.add_patch(Circle((0,0),R,fc='#d6e8d3',ec='#8aa792'))
    ax.add_patch(Circle((0,0),rm,fc='none',ec=BLUE,lw=2.5))
    E=np.linspace(0,2*np.pi,501)
    for ra,alpha in [(rm,1.),(R+c['passes'][-1]['apogee_km'],.45)]:
        a=(rp+ra)/2;e=(ra-rp)/(ra+rp)
        ax.plot(a*np.sqrt(1-e*e)*np.sin(E),a*(e+np.cos(E)),color=GREEN,lw=2.5,alpha=alpha)
    ax.scatter([0],[rm],s=100,color=BLUE,zorder=5)
    ax.annotate('Launch / catch sector',xy=(0,rm),xytext=(-11200,11000),fontsize=12,color=BLUE,
                arrowprops=dict(arrowstyle='-',color=BLUE))
    ax.annotate('Collection near 84 km',xy=(0,-rp),xytext=(-11500,-10800),fontsize=12,color=GREEN,
                arrowprops=dict(arrowstyle='-',color=GREEN))
    ax.text(0,0,'EARTH',ha='center',color='#5d8665',weight='bold',fontsize=23)
    ax.annotate('',xy=(4300,np.sqrt(rm**2-4300**2)),xytext=(1800,np.sqrt(rm**2-1800**2)),
                arrowprops=dict(arrowstyle='-|>',color=BLUE,lw=2))
    ax.set(xlim=(-12200,12200),ylim=(-11500,12000))
    fig.text(.70,.72,'4 : 5',fontsize=39,weight='bold',color=BLUE)
    fig.text(.70,.635,'4 station turns\n5 collection passes',fontsize=15,linespacing=1.5)
    fig.text(.70,.47,'The collector has\nno propulsion.',fontsize=17,weight='bold',color=GREEN)
    fig.text(.70,.32,'Drag lowers its apogee.\nThe station extends a line\nto meet it on return.',fontsize=13,linespacing=1.5)
    fig.text(.055,.045,'Original 2,436 t flight reference: station ~2,504 km; final catch ~71 km below it. Orbit shapes to scale.',fontsize=10,color=GRAY)
    save(fig,'circular_orbit')

    fig=frame('2. Catch, then let the line pay out.',
              'A moving encounter becomes a controlled pull—not an instantaneous stop.')
    ax=fig.add_axes([.11,.23,.81,.53])
    sol=payout(c['collector_state'],c['mother_state'],q['collector_mass_kg'],.05,
               mother_mass=q['mother_mass_kg'],return_solution=True)
    t=np.linspace(0,sol.t[-1],301);y=sol.sol(t);L=np.linalg.norm(y[4:6]-y[:2],axis=0)/1000
    ax.plot(t/60,L,color=ORANGE,lw=3)
    ax.scatter([0,t[-1]/60],[L[0],L[-1]],color=ORANGE,s=55,zorder=3)
    ax.annotate(f'Engage: {L[0]:.0f} km',xy=(0,L[0]),xytext=(1,120),arrowprops=dict(arrowstyle='-',color=GRAY),fontsize=12)
    ax.annotate(f'First payout maximum: {L[-1]:.0f} km',xy=(t[-1]/60,L[-1]),xytext=(6,275),fontsize=12,
                arrowprops=dict(arrowstyle='-',color=GRAY))
    ax.set(xlabel='Minutes after ideal line engagement',ylabel='Station–collector separation (km)',
           xlim=(-.5,17),ylim=(40,300))
    ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
    fig.text(.11,.12,'0.05 g on collector     •     ~15 minutes of payout     •     512 m/s initial body-to-body speed',fontsize=12)
    fig.text(.055,.045,'Original 2,436 t reference; mother 4× heavier, free to recoil here. Ideal massless line; engagement shock not modeled.',fontsize=10,color=GRAY)
    save(fig,'circular_capture')

    fig=frame('3. One station, four collectors.',
              'First sorties: five collection passes in 9.26 hours per collector.')
    ax=fig.add_axes([.13,.27,.81,.48]);period=c['mother_period_s']/3600;duration=c['elapsed_s']/3600
    for i in range(4):
        start=i*period;end=start+duration
        ax.plot([start,end],[i,i],color=GREEN,lw=11,alpha=.18,solid_capstyle='butt')
        ax.scatter([start],[i],color=BLUE,marker='>',s=90,zorder=5,label='Launch' if i==0 else None)
        ax.scatter([start+p['perigee_time_s']/3600 for p in c['passes']],[i]*5,
                   color=GREEN,s=45,zorder=5,label='Atmospheric pass' if i==0 else None)
        ax.scatter([end],[i],color=ORANGE,marker='D',s=65,zorder=5,label='Catch' if i==0 else None)
    ax.set(yticks=range(4),yticklabels=['Collector A','Collector B','Collector C','Collector D'],
           xlabel='Hours from first launch',xlim=(-.2,17),ylim=(3.6,-.7))
    ax.grid(axis='x',alpha=.15);ax.spines[['top','right','left']].set_visible(False)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.21),ncol=3,frameon=False)
    fig.text(.055,.045,'Original heavy reference. Starts staggered by one station orbit. Retrieval, unloading and relaunch are not shown.',fontsize=10,color=GRAY)
    save(fig,'circular_fleet')


if __name__=='__main__':main()
