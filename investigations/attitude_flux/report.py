import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent


def main():
    r=json.loads((HERE/'results.json').read_text());h=np.load(HERE/'forcing.npz');n=r['nominal']
    fig,ax=plt.subplots(1,2,figsize=(11,4.4))
    ax[0].plot(np.array(h['time_s'])/60,np.array(h['coefficient_Nm_rad'])/1e6,color='#a76534')
    ax[0].set(xlabel='Time from perigee, min',ylabel='Inlet coefficient, MN m/rad',title='Angular-momentum flux at the mouth')
    ax[1].plot(np.array(n['time_s'])/60,np.array(n['angle'])*r['initial_angle_example_deg'],color='#3b7ba2')
    ax[1].set(xlabel='Time from perigee, min',ylabel='Incremental angle, degrees',title='Isolated term: 0.01° initial error, zero rate')
    for a in ax:a.grid(alpha=.2)
    fig.suptitle('Inlet contribution only • exterior moments and corrective control omitted')
    fig.text(.5,.025,'This is an attitude-control requirement screen, not a prediction of complete vehicle stability.',ha='center',fontsize=10)
    fig.tight_layout(rect=(0,.05,1,.93));fig.savefig(HERE/'inlet_flux.png',dpi=160)


if __name__=='__main__':main()
