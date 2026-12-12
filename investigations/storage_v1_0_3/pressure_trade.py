"""Fixed five-day useful inventory: pressure, capsule volume and annular fit.

Subsystem trade only. Neither upstream collection nor the whole-craft optimizer
is rerun. Remove arbitrary 10-bar rating steps from the continuous comparison;
retain that original rounding separately so the 215-t calculation is reproducible.
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar, brentq

from .shared_layout import calculate
from .storage import Air

HERE=Path(__file__).resolve().parent


class Trade:
    def __init__(self):
        self.ref=calculate()
        self.air=Air()
        self.working_kg=self.ref['product_export_kg']+self.ref['propellant_per_pass_kg']
        self.heel_density=self.air.state(2e5,300.)['rho_kg_m3']

    def case(self,pressure_bar,count=15,allowable_MPa=150.,rounded_rating=False):
        density=self.air.state(pressure_bar*1e5,340.)['rho_kg_m3']
        if density<=self.heel_density:raise ValueError('No usable pressure swing')
        volume=self.working_kg/(density-self.heel_density)
        warm=self.air.density_state(density,360.)[0]
        rating=1.1*warm
        if rounded_rating:rating=math.ceil(rating/1e6)*1e6
        proof=1.5*rating;stress=allowable_MPa*1e6
        if proof>=stress:raise ValueError('No finite Lamé cylinder at this allowable')
        ri=.3;ro=ri*math.sqrt((stress+proof)/(stress-proof))
        length=volume/(count*math.pi*ri**2)+.2
        shell=count*(math.pi*(ro**2-ri**2)*(length-.6)+
                     4*math.pi/3*(ro**3-ri**3))*2700
        center=3.42+.05+ro
        outer_edge=center+ro+.05
        separation=2*center*math.sin(math.pi/count)
        # Include both head gauges and 0.10 m axial service clearance. Allow
        # 0.20 m forward adjustment inside the previously unused 55–65 m zone.
        envelope_length=length+2*(ro-ri)+.10
        start=5*math.ceil((64.8+envelope_length)/5-1e-10)
        rows=max(0,math.floor((420-start)/5+1e-10))
        slots=rows*15+23*3
        required=sum(self.ref['packing']['packages_m3'].values())
        usage=required/(slots*4.9*.65*1.35)
        fits=(outer_edge<=self.ref['packing']['bore_radius_m'] and
              separation>=2*ro+.05 and 64.8+envelope_length<=420 and usage<=.8)
        return dict(full_pressure_bar=pressure_bar, internal_m3=volume,
            warm_pressure_bar=warm/1e5,rated_bar=rating/1e5, count=count,
            inner_diameter_m=.6,outer_diameter_m=2*ro,bank_length_m=length,
            axial_envelope_m=envelope_length,bank_envelope_start_m=64.8,
            shell_tonnes=shell/1000,heel_tonnes=volume*self.heel_density/1000,
            minimum_feed_bar=2.,allowable_MPa=allowable_MPa,
            annular_outer_edge_m=outer_edge,neighbor_clearance_m=separation-2*ro,
            equipment_start_m=start,equipment_utilization=usage,
            static_layout_fits=fits,rounded_rating=rounded_rating)

    def compression(self,case):
        p=case['warm_pressure_bar']*1e5
        blocks=math.ceil(math.log(p/1e5)/math.log(3))
        train=self.air.train(1e5,340.,p,blocks,340.,.75)
        work=sum(z['shaft_J_kg'] for z in train)
        return dict(blocks=blocks,full_bank_electric_kJ_kg=work/.95/1000,
                    full_bank_mean_active_MW=work/.95*self.ref['coast_booster']['mean_active_flow_kg_s']/1e6)


def main():
    trade=Trade()
    rows=[]
    for p in [10,20,30,40,50,75,100,150,200,300]:
        c=trade.case(p);c['thirty_rails']=trade.case(p,30)
        c['compression']=trade.compression(c);rows.append(c)
    opt=minimize_scalar(lambda p:trade.case(p)['shell_tonnes'],bounds=(10,200),method='bounded')
    floor={}
    for n in [15,30]:
        # Use a conservative 95 m internal-length cap, including head-wall
        # and service clearance above. A 100 m bank loses 15 equipment cells.
        pressure=brentq(lambda p:trade.case(p,n)['bank_length_m']-95.,10,150)
        floor[str(n)]=trade.case(pressure,n)
    out=dict(scope='Fixed batch / five-day inventory subsystem trade, no integrated payoff',
             source_sha256=trade.ref['source_sha256'],
             working_inventory_kg=trade.working_kg,
             assumptions=dict(temperature_K=340.,warm_limit_K=360.,feed_floor_bar=2.,
                 density_kg_m3=2700.,allowable_MPa=150.,pressure_rating_margin=1.1,proof_multiplier=1.5,
                 support_mass_included=False,minimum_gauge_included=False),
             rows=rows,shell_mass_minimum=trade.case(float(opt.x)),
             fit_pressure_floor=floor,
             original_rounded_case=trade.case(trade.ref['shared_bank']['final_nominal_bar'],rounded_rating=True),
             allowable_sensitivity=[trade.case(75,allowable_MPa=s) for s in [100,150,250,300]])
    (HERE/'pressure_trade.json').write_text(json.dumps(out,indent=2)+'\n')
    plot(trade,out)
    print('bar | m3 | shell t | 15-rail length m | 30-rail length m | 30-rail fit')
    for c in rows:
        print(f"{c['full_pressure_bar']:3.0f} | {c['internal_m3']:6.0f} | {c['shell_tonnes']:6.1f} | {c['bank_length_m']:6.1f} | {c['thirty_rails']['bank_length_m']:6.1f} | {c['thirty_rails']['static_layout_fits']}")
    print('Mass minimum:',out['shell_mass_minimum'])
    print('Fit floors:',floor)


def plot(trade,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'svg.fonttype':'none','font.family':'DejaVu Sans'})
    ps=np.linspace(10,200,250)
    cs=[trade.case(p) for p in ps]
    fig,axes=plt.subplots(1,3,figsize=(14,4.5))
    axes[0].plot(ps,[c['internal_m3'] for c in cs],color='#256a88')
    axes[0].set(ylabel='Internal volume (m³)',title='Same five-day useful inventory')
    axes[1].plot(ps,[c['shell_tonnes'] for c in cs],color='#905f29')
    old=out['original_rounded_case'];axes[1].scatter([75],[old['shell_tonnes']],color='#a53535',label='Original rounded 90-bar rating')
    axes[1].set(ylabel='Aluminum shell mass (tonnes)',title='Broad shell-mass minimum');axes[1].legend(fontsize=8)
    axes[2].plot(ps,[c['bank_length_m'] for c in cs],label='15 rails',color='#256a88')
    axes[2].plot(ps,[trade.case(p,30)['bank_length_m'] for p in ps],label='30 rails',color='#527b37')
    axes[2].axhline(95,color='#555',ls='--',label='Current packing limit')
    axes[2].set(ylabel='Forward-bank axial length (m)',title='More rails use the annulus better',ylim=(0,450));axes[2].legend(fontsize=8)
    for ax in axes:
        ax.set_xlabel('Full-bank pressure at 340 K (bar)');ax.grid(alpha=.18)
        ax.axvline(75,color='#aaa',ls=':',lw=1)
    fig.suptitle('v1.0.3 shared gas bank · pressure is not frozen',fontsize=16)
    fig.text(.5,.015,'29.29 t product + one burn; 2-bar heel; HEOS air. Shells only, assumed 150 MPa allowable. No whole-craft optimization.',ha='center',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,.93))
    path=HERE.parents[1]/'docs'/'images'/'v1_0_3_storage_trade'
    fig.savefig(path.with_suffix('.svg'));fig.savefig(path.with_suffix('.png'),dpi=130);plt.close(fig)


if __name__=='__main__':main()
