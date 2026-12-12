"""Separate light-scheme mechanism illustrations; no implied solved trajectory."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc
from investigations.circular_fishing.draw_background import station, collector, text, arrow
from investigations.circular_fishing.draw import BLUE, GREEN, ORANGE, GRAY

HERE=Path(__file__).resolve().parent

def frame(title,subtitle):
 fig,ax=plt.subplots(figsize=(12,6.5));fig.subplots_adjust(0,0,1,1)
 ax.set(xlim=(0,12),ylim=(0,6.5));ax.axis('off')
 text(ax,.5,6,title,23,weight='bold');text(ax,.5,5.48,subtitle,12,GRAY)
 text(ax,.5,.28,'Paired spacecraft concept • hardware and distances not to scale',10,GRAY)
 return fig,ax

def save(fig,name):
 fig.savefig(HERE/'images'/f'{name}.svg');fig.savefig(HERE/'images'/f'{name}.png',dpi=150);plt.close(fig)

def main():
 plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','savefig.facecolor':'white'})
 fig,ax=frame('Lasso: connect while still far apart.',
              'Aim for low relative speed. A connection comes before retrieval; it is not docking.')
 station(ax,2.3,3.2);collector(ax,9.6,3.2,1.25)
 text(ax,2.3,2.45,'Mothership',15,BLUE,ha='center');text(ax,9.6,2.45,'Collector',15,GREEN,ha='center')
 ax.plot([2.65,5.4],[3.2,3.2],color=ORANGE,lw=2)
 ax.scatter([5.4],[3.2],marker='D',color=ORANGE,s=55)
 ax.plot([5.5,8.8],[3.2,3.2],color=ORANGE,lw=1.6,ls='--')
 arrow(ax,(6.2,3.6),(7.7,3.6),ORANGE)
 text(ax,6.1,4.25,'Guided connector + paid-out tether',14,ORANGE,ha='center')
 arrow(ax,(1.5,4.6),(3.1,4.6),BLUE);arrow(ax,(8.8,4.6),(10.4,4.6),GREEN)
 text(ax,6,1.58,'Both still travel rapidly around Earth.\nNearly equal velocities can occur at a large separation.',15,ha='center',linespacing=1.5)
 text(ax,6,.76,'Equal velocity is momentary: differential gravity keeps changing the geometry.',11,GRAY,ha='center')
 save(fig,'paired_lasso')
 fig,ax=frame('Pusher: separate with telescoping poles.',
              'A short outward push opens working distance for a much longer tether maneuver.')
 station(ax,2.5,3.3);collector(ax,9.4,3.3,1.25)
 for x,w,h in [(2.8,2.1,.32),(4.6,1.7,.24),(6.0,2.65,.15)]:
  ax.add_patch(Rectangle((x,3.3-h/2),w,h,fc='#e8edf2',ec=GRAY,lw=2))
 ax.plot([2.8,4.2,6.0,7.4,8.55],[3.7,4.05,3.8,4.1,3.7],color=ORANGE,lw=1.5)
 text(ax,6,4.5,'Capture tether pays out with low tension',13,ORANGE,ha='center')
 arrow(ax,(2.2,2.45),(.8,2.45),BLUE);arrow(ax,(9.5,2.45),(11.0,2.45),GREEN)
 text(ax,6,2.35,'Pusher forces separate both craft',14,ha='center')
 text(ax,6,1.45,'Retract the poles after the push.\nThe tether supplies the long working distance.',15,ha='center',linespacing=1.5)
 text(ax,6,.67,'Useful stroke, acceleration and tip speed must be sized together.',11,GRAY,ha='center')
 save(fig,'paired_pusher')
 fig,ax=frame('Powered reel: pull to set the release state.',
              'Tension first arrests separation, then can accelerate the craft toward one another.')
 station(ax,2.5,3.3);collector(ax,9.4,3.3,1.25)
 ax.plot([2.8,8.55],[3.3,3.3],color=ORANGE,lw=3)
 ax.add_patch(Circle((3.1,3.3),.24,fc='white',ec=ORANGE,lw=2))
 ax.add_patch(Arc((3.1,3.3),.75,.75,theta1=30,theta2=290,color=ORANGE,lw=2))
 arrow(ax,(2.4,2.45),(3.8,2.45),BLUE);arrow(ax,(9.5,2.45),(8.1,2.45),GREEN)
 text(ax,6,4.4,'Motor + reel: long stroke, finite tension',15,ORANGE,ha='center')
 text(ax,6,1.65,'The mother recoils. The cable only pulls.\nRelease at the required angle and relative velocity.',15,ha='center',linespacing=1.5)
 text(ax,6,.76,'Reeling changes the along-line motion; it does not independently set sideways velocity.',11,GRAY,ha='center')
 save(fig,'paired_reel')

if __name__=='__main__':main()
