"""Introductory architecture sketches; geometry and arrows are not flight solutions."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon,FancyBboxPatch,PathPatch,Arc
from matplotlib.path import Path
from .draw import save,BLUE,GREEN,ORANGE,GRAY


def text(ax,x,y,s,size=13,color='#203746',**kw):
    ax.text(x,y,s,fontsize=size,color=color,va='center',**kw)


def arrow(ax,start,end,color,label=None):
    ax.annotate('',xy=end,xytext=start,arrowprops=dict(arrowstyle='-|>',lw=2.5,color=color))
    if label:text(ax,(start[0]+end[0])/2,start[1]+.25,label,12,color,ha='center')


def collector(ax,x,y,scale=1.):
    ax.add_patch(FancyBboxPatch((x-.65*scale,y-.19*scale),1.1*scale,.38*scale,
                 boxstyle='round,pad=0.02',fc='#dceee7',ec=GREEN,lw=2,zorder=4))
    ax.add_patch(Polygon([(x+.4*scale,y-.2*scale),(x+.73*scale,y-.32*scale),
                         (x+.73*scale,y+.32*scale),(x+.4*scale,y+.2*scale)],
                         fc='#f3fbf8',ec=GREEN,lw=2,zorder=4))
    ax.plot([x+.73*scale]*2,[y-.32*scale,y+.32*scale],color=GREEN,lw=4,zorder=5)
    for dx in [-.3,0,.25]:
        ax.plot([x+dx*scale]*2,[y-.13*scale,y+.13*scale],color=GRAY,lw=2,zorder=5)


def station(ax,x,y,scale=1.):
    ax.plot([x-1.25*scale,x+1.25*scale],[y,y],color=GRAY,lw=2)
    for dx in [-1.25,.45]:
        ax.add_patch(Rectangle((x+dx*scale,y-.27*scale),.8*scale,.54*scale,fc='#c4e2f3',ec=BLUE,lw=1.5))
        for k in range(1,4):ax.plot([x+(dx+k*.2)*scale]*2,[y-.27*scale,y+.27*scale],color=BLUE,lw=.7)
    ax.add_patch(FancyBboxPatch((x-.28*scale,y-.17*scale),.56*scale,.34*scale,
                               boxstyle='round,pad=0.03',fc='#e8edf2',ec=GRAY,lw=2,zorder=5))


def canvas(title,subtitle):
    fig=plt.figure(figsize=(12,7));ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,12),ylim=(0,7));ax.axis('off')
    text(ax,.55,6.45,title,23,weight='bold')
    text(ax,.55,5.94,subtitle,12,GRAY)
    ax.add_patch(Rectangle((0,0),12,1.0,fc='#d9e9d5',ec='none'))
    ax.add_patch(Rectangle((0,1),12,1.65,fc='#dceff7',ec='none'))
    text(ax,.55,.45,'EARTH',14,'#5d8665',weight='bold')
    text(ax,.55,1.35,'UPPER ATMOSPHERE',11,BLUE)
    text(ax,11.45,.45,'Conceptual cross-section • not to scale',10,GRAY,ha='right')
    return fig,ax


def main():
    plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','savefig.facecolor':'white'})
    fig,ax=canvas('Start with a self-propelled scoop diver.',
                  'Gathering atmospheric gas costs orbital momentum. Something must replace it.')
    collector(ax,6,2.7,1.8)
    arrow(ax,(7.8,3.4),(10.6,3.4),GREEN,'Direction of travel')
    arrow(ax,(4.5,2.65),(2.6,2.65),ORANGE,'Atmospheric drag')
    arrow(ax,(4.2,4.35),(6.4,4.35),BLUE,'Reboost thrust')
    text(ax,8.4,4.55,'One craft carries both jobs',17,weight='bold',ha='center')
    text(ax,8.4,4.03,'Cooling + compression\nPropulsion + its power supply',13,ha='center',linespacing=1.6)
    text(ax,6,2.02,'Arrays and radiators stowed during the hot pass',11,GRAY,ha='center')
    text(ax,2.0,5.05,'v1',26,GREEN,weight='bold')
    save(fig,'intro_self_propelled')

    fig,ax=canvas('Start with a circular, tidally aligned pair.',
                  'One connected orbital system: the upper craft supplies power and restores drag losses.')
    for radius,color in [(11.25,GREEN),(13.6,BLUE)]:
        ax.add_patch(Arc((6,-9),2*radius,2*radius,theta1=68,theta2=112,
                         color=color,lw=1.8,ls='--',alpha=.65))
    station(ax,6,4.6)
    collector(ax,6,2.25)
    ax.plot([6,6],[2.45,4.43],color=GRAY,lw=2.6,zorder=2)
    text(ax,6.3,3.45,'Continuous radial tether\nTidal alignment',13,GRAY,
         bbox=dict(facecolor='white',edgecolor='none',pad=3),linespacing=1.6)
    arrow(ax,(8.3,4.35),(10.5,3.9),BLUE)
    text(ax,9.6,4.7,'Orbital motion',12,BLUE,ha='center')
    arrow(ax,(4.9,2.25),(3.5,2.25),ORANGE)
    text(ax,3.3,2.65,'Collector drag',12,ORANGE,ha='center')
    text(ax,6,5.23,'Mothership: large solar arrays + propulsion',15,BLUE,ha='center')
    text(ax,.6,4.1,'Both turn at the same\nangular rate while tethered.\nThese are not two\nindependent free orbits.',12,linespacing=1.5,
         bbox=dict(facecolor='white',edgecolor='none',pad=4))
    text(ax,9.5,2.65,'Collector stays\nin the upper atmosphere',12,GREEN,ha='center')
    text(ax,6,1.65,'Ideal radial baseline; drag can tilt the line and requires control.',11,GRAY,ha='center')
    save(fig,'intro_trawler')

    fig,ax=canvas('Now let go, then fish the collector back out.',
                  'Keep propulsion on the mothership. Replace continuous towing with timed encounters.')
    ax.plot([1.0,11.0],[4.6,4.6],ls='--',color=BLUE,lw=1.8,alpha=.5)
    station(ax,2.3,4.6,.75);station(ax,9.7,4.6,.75)
    path=Path([(2.3,3.8),(3.4,1.0),(8.6,1.0),(9.7,3.8)],
              [Path.MOVETO,Path.CURVE4,Path.CURVE4,Path.CURVE4])
    ax.add_patch(PathPatch(path,fc='none',ec=GREEN,lw=2.5))
    ax.plot([2.3,2.3],[4.43,3.8],ls=':',lw=2,color=GRAY)
    ax.plot([9.7,9.7],[4.43,3.8],lw=2,color=ORANGE)
    collector(ax,2.3,3.6,.65);collector(ax,6,1.95,.65);collector(ax,9.7,3.6,.65)
    text(ax,2.3,5.23,'1  Release',16,BLUE,ha='center',weight='bold')
    text(ax,6,3.0,'2  Collect in free flight',16,GREEN,ha='center',weight='bold')
    text(ax,9.7,5.23,'3  Catch + pay out',16,ORANGE,ha='center',weight='bold')
    text(ax,6,4.05,'Retract the line between encounters',12,GRAY,ha='center')
    arrow(ax,(4.25,2.6),(4.8,2.25),GREEN)
    arrow(ax,(7.8,2.6),(8.4,3.0),GREEN)
    text(ax,2.2,2.35,'Collector has\nno propulsion',12,GREEN,ha='center')
    text(ax,9.8,2.35,'Station supplies\norbital restoration',12,BLUE,ha='center')
    save(fig,'intro_release_catch')


if __name__=='__main__':main()
