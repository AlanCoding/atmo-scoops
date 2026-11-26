"""Bounded real-fluid product-work table for an offline coupled replay.

The feed is already separated at 1 bar. Product compression, aftercooling,
five/eight finite Neon circuits and subcooling finish at the SAME 1-bar liquid
enthalpy. Tables approximate properties/work, not the receiver's trajectory.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import CoolProp.CoolProp as CP
from .pressure_train import product_phase, product_booster, Y
from .product_train import FLUIDS, phase, circuit_at


def cold_levels(p):
    levels=[(195.,198.),(125.,128.)]; loads=[]
    for f in FLUIDS:
        ph=product_phase(f,p);lo=phase(f)
        h200=CP.PropsSI('H','P',p,'T',200.,f)
        h130=CP.PropsSI('H','P',p,'T',130.,f)
        levels.append((max(ph['melting_K']+1,ph['T_K']-5),ph['T_K']-2))
        loads.append([h200,h200-h130,h130-ph['h_liquid_J_kg'],ph['h_liquid_J_kg']-lo['h_liquid_J_kg']])
    if p>1e5:
        for f in FLUIDS:
            ph=product_phase(f,p);T=CP.PropsSI('T','P',p,'H',phase(f)['h_liquid_J_kg'],f)
            levels.append((max(ph['melting_K']+1,T-5),ph['T_K']-2))
    return levels,np.array(loads)


def make_table(p=1e5, warm_step=2.5, feed_step=1.):
    if not 1e5<=p<=6e5 or min(warm_step,feed_step)<=0:
        raise ValueError('Pressure or table spacing outside declared domain')
    warm=np.linspace(300.,480.,int(np.ceil(180/warm_step))+1)
    feed=np.linspace(200.,500.,int(np.ceil(300/feed_step))+1)
    levels,loads=cold_levels(p)
    inv=[]
    for W in warm:
        circuits=[circuit_at(float(W),a,b,effectiveness=.98,loss_fraction=.01,samples=3) for a,b in levels]
        inv.append([1/c['COP'] for c in circuits])
    hin=[];hd=[];boost=[];hatwarm=[]
    for f in FLUIDS:
        h=CP.PropsSI('H','P',1e5,'T',feed,f)
        if p==1e5:shaft=np.zeros(len(feed))
        else:
            s=CP.PropsSI('S','P',1e5,'T',feed,f)
            shaft=(CP.PropsSI('H','P',p,'S',s,f)-h)/.75
        hin.append(h);hd.append(h+shaft);boost.append(shaft/.95)
        hatwarm.append(CP.PropsSI('H','P',p,'T',warm,f))
    return dict(pressure_Pa=np.array(p),warm_K=warm,feed_K=feed,inv_COP=np.array(inv),
        loads_J_kg=loads,feed_h_J_kg=np.array(hin),discharge_h_J_kg=np.array(hd),
        booster_J_kg=np.array(boost),aftercooler_limit_h_J_kg=np.array(hatwarm),
        final_h_J_kg=np.array([phase(f)['h_liquid_J_kg'] for f in FLUIDS]))


class DutyMap:
    def __init__(self, data):
        self.z=dict(data);self.calls=0
        self.feed_range=[float('inf'),float('-inf')];self.warm_range=self.feed_range.copy()

    def evaluate(self,feed_K,warm_K,y=Y):
        z=self.z
        if not np.isfinite([feed_K,warm_K]).all() or not 200<=feed_K<=500 or not 300<=warm_K<=480:
            raise ValueError(f'Cryogenic work table outside domain: feed={feed_K}, warm={warm_K}')
        y=np.asarray(y)
        if y.shape!=(3,) or max(abs(y-np.array(Y)))>1e-9:
            raise ValueError('Offline cryogenic comparison requires unchanged separated-air composition')
        inv=np.array([np.interp(warm_K,z['warm_K'],col) for col in z['inv_COP'].T])
        ref=0.;boost=0.;cold=0.;afterheat=0.
        for i in range(3):
            h_in=np.interp(feed_K,z['feed_K'],z['feed_h_J_kg'][i])
            h_dis=np.interp(feed_K,z['feed_K'],z['discharge_h_J_kg'][i])
            h_out=min(h_dis,np.interp(warm_K,z['warm_K'],z['aftercooler_limit_h_J_kg'][i]))
            w=np.interp(feed_K,z['feed_K'],z['booster_J_kg'][i]);load=z['loads_J_kg'][i]
            if h_out<load[0]-1e-7:raise ValueError('Feed below the supported 200 K precooling inlet')
            r=max(0.,h_out-load[0])*inv[0]+load[1]*inv[1]+load[2]*inv[2+i]
            if float(z['pressure_Pa'])>1e5:r+=load[3]*inv[5+i]
            ref+=y[i]*r;boost+=y[i]*w;cold+=y[i]*(h_in-z['final_h_J_kg'][i])
            afterheat+=y[i]*(w+h_in-h_out)
        self.calls+=1
        for bounds,value in ((self.feed_range,feed_K),(self.warm_range,warm_K)):
            bounds[0]=min(bounds[0],value);bounds[1]=max(bounds[1],value)
        return dict(refrigerator_J_kg=float(ref),booster_J_kg=float(boost),
            total_J_kg=float(ref+boost),heat_removed_J_kg=float(cold),
            booster_aftercooler_J_kg=float(afterheat),warm_rejection_J_kg=float(cold+ref+boost))

    def liquid_duty(self,T,y,reject_K,unused_carnot_fraction):
        r=self.evaluate(T,reject_K+20.,y)
        return r['total_J_kg'],r['heat_removed_J_kg']


def exact(feed_K,warm_K,p):
    """Independent direct-property work for interpolation checks, no UA credit."""
    levels,loads=cold_levels(p)
    inv=[1/circuit_at(warm_K,a,b,effectiveness=.98,loss_fraction=.01,samples=3)['COP'] for a,b in levels]
    ref=boost=0.
    for i,f in enumerate(FLUIDS):
        b=product_booster(f,p,feed_K)
        out=min(b['inlet_h_J_kg']+b['shaft_J_kg'],CP.PropsSI('H','P',p,'T',warm_K,f))
        l=loads[i];ref+=Y[i]*((out-l[0])*inv[0]+l[1]*inv[1]+l[2]*inv[2+i]+(l[3]*inv[5+i] if p>1e5 else 0.))
        boost+=Y[i]*b['electric_J_kg']
    return dict(refrigerator_J_kg=ref,booster_J_kg=boost,total_J_kg=ref+boost)


def main():
    p=argparse.ArgumentParser();p.add_argument('--pressure-bar',type=float,default=1.);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():raise FileExistsError('Choose a new table output')
    table=make_table(a.pressure_bar*1e5);lookup=DutyMap(table)
    rng=np.random.default_rng(708);checks=[]
    for T,W in zip(rng.uniform(200,500,31),rng.uniform(300,480,31)):
        got=lookup.evaluate(float(T),float(W));want=exact(float(T),float(W),a.pressure_bar*1e5)
        checks.append(dict(feed_K=T,warm_K=W,relative=got['total_J_kg']/want['total_J_kg']-1))
    maximum=max(abs(c['relative']) for c in checks)
    if maximum>1e-4:raise RuntimeError(f'Interpolation error exceeds screen: {maximum}')
    a.output.parent.mkdir(parents=True,exist_ok=True);np.savez_compressed(a.output,**table)
    evidence=dict(pressure_bar=a.pressure_bar,checks=checks,max_relative_error=maximum,
        table_sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        scope='Fixed pure separated products, 98% recuperators, explicit pressure loss, 75% product booster, 95% motor; no installed hardware credit.')
    a.output.with_suffix('.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))

if __name__=='__main__':main()
