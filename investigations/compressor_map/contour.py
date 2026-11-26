"""Prescribed-history annulus envelopes; not a compressor map or new cycle.

Each bank keeps its module count, outer diameter and common shaft speed.
Rising hub radius can reduce downstream annulus area. All moments in the saved
pass contribute to each row's envelope, not just the peak mass-flow state.
"""
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from atmo_scoops.compressor import Compressor, RealAir, bank_mass
from atmo_scoops.transient.io import read_result

SOURCE=Path('results/transient/compressor_resized/full_restored/cycle.json.gz')
HERE=Path('investigations/compressor_map')


def inputs():
    """Retain only this screen's inputs so ignored full cycles are not required."""
    metadata=HERE/'contour_input.json';curves=HERE/'contour_input.npz'
    if metadata.exists():
        meta=json.loads(metadata.read_text())
        if hashlib.sha256(curves.read_bytes()).hexdigest()!=meta['curves_sha256']:
            raise ValueError('Saved compressor inputs changed')
        return meta,dict(np.load(curves))
    r=read_result(SOURCE);h=r['history'];cap=r['inputs']['capabilities']
    flow=np.asarray(h['pump_kg_s'])
    data=dict(time_s=np.asarray(r['time_s']),pressure_Pa=np.asarray(h['pressure_Pa']),
        suction_Pa=np.asarray(h['compressor_suction_Pa']),temperature_K=np.asarray(h['gas_K'])[:,:4],flow_kg_s=flow,
        shaft_J_kg=np.divide(np.asarray(h['stage_compression_base_MW'])[:,:4]*1e6*cap['eta_motor'],flow,
                            out=np.zeros_like(flow),where=flow>0))
    np.savez_compressed(curves,**data)
    meta=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        curves_sha256=hashlib.sha256(curves.read_bytes()).hexdigest(),banks=r['hardware']['banks'],
        eta_compressor=cap['eta_compressor'])
    metadata.write_text(json.dumps(meta,indent=2)+'\n')
    return meta,data


class DiluteAir:
    """HEOS temperature-dependent calorics with explicit dilute-pressure limit.

    At a fractional cumulative shaft work, hs=hin+eta*w defines the reversible
    reference endpoint, exactly as in the parent bank model. Entropy's pressure
    dependence is -R ln(p). No constant cp/gamma or inter-row cooling is used.
    This is a cumulative bank interpolation, not a measured row efficiency law.
    """
    def __init__(self,step_K=1.):
        self.air=RealAir();self.T=np.arange(200.,2000.+step_K/2,step_K)
        states=[self.air.state(1000.,float(t)) for t in self.T]
        self.h=np.array([s['h_J_kg'] for s in states]);self.s=np.array([s['s_J_kg_K'] for s in states])
        self.R=self.air.fluid.gas_constant()/self.air.fluid.molar_mass()

    def path(self,p,T,work,eta,fraction):
        p,T,work,fraction=np.broadcast_arrays(p,T,work,fraction)
        if np.any(p<=0) or np.any(T<self.T[0]) or np.any(T>self.T[-1]) or np.any(work<0):
            raise ValueError('Invalid inlet/work domain')
        if not 0<eta<=1 or np.any(fraction<0) or np.any(fraction>1):raise ValueError('Invalid path fraction/efficiency')
        hin=np.interp(T,self.T,self.h);s0=np.interp(T,self.T,self.s)
        hout=hin+fraction*work
        if np.any(hout>self.h[-1]):raise ValueError('Compression exceeds caloric table')
        Tout=np.interp(hout,self.h,self.T)
        Ts=np.interp(hin+eta*fraction*work,self.h,self.T)
        pout=p*np.exp((np.interp(Ts,self.T,self.s)-s0)/self.R)
        return pout,Tout,pout/(self.R*Tout)


def envelope(air,p,T,work,flow,eta,rows,times):
    fractions=np.linspace(0,1,rows+1)
    pp,tt,rho=air.path(np.asarray(p)[:,None],np.asarray(T)[:,None],np.asarray(work)[:,None],eta,fractions[None,:])
    q=np.asarray(flow)[:,None]/rho
    binding=np.argmax(q,axis=0);maximum=q[binding,np.arange(rows+1)]
    return dict(fractions=fractions.tolist(),area_fraction=(maximum/maximum[0]).tolist(),
        actual_max_volume_m3_s=maximum.tolist(),binding_time_s=np.asarray(times)[binding].tolist(),
        binding_flow_kg_s=np.asarray(flow)[binding].tolist(),
        binding_pressure_Pa=pp[binding,np.arange(rows+1)].tolist(),
        binding_temperature_K=tt[binding,np.arange(rows+1)].tolist())


def geometry(bank,ratios,spec,inlet):
    """Re-use existing blade/disk/case assumptions, with fixed casing diameter."""
    if len(ratios)!=bank['rows']+1:raise ValueError('One area per row entrance plus outlet required')
    rows=[]
    for i,ratio in enumerate(ratios[:-1]):
        if not 0<ratio<=1+1e-10:raise ValueError('Envelope exceeds fixed inlet annulus')
        hub=math.sqrt(1-(1-spec.hub_tip_ratio**2)*ratio)
        variant=replace(spec,hub_tip_ratio=hub,module_diameter_m=bank['module_diameter_m']*(1+1e-12))
        row=bank_mass(bank['design_suction_m3_s']*ratio,
            np.nextafter(bank['design_head_J_kg']/bank['rows'],0.),0.,variant,inlet)
        if row['rows']!=1 or row['modules']!=bank['modules']:raise ValueError('Changed row/module count')
        row.update(row=i+1,hub_tip_ratio=hub,area_fraction=ratio,
            disk_self_stress_Pa=.5*spec.material_density_kg_m3*(spec.tip_speed_m_s*hub)**2)
        rows.append(row)
    return dict(rows=rows,total_kg=sum(x['total_kg'] for x in rows)+bank['motor_kg'],
        structural_kg=sum(x['structural_kg'] for x in rows),motor_kg=bank['motor_kg'],
        spin_energy_J=sum(x['spin_energy_J'] for x in rows),
        bank_length_m=sum(x['bank_length_m'] for x in rows),
        max_disk_self_stress_Pa=max(x['disk_self_stress_Pa'] for x in rows),
        min_row_chord_m=min(x['row_chord_m'] for x in rows),
        min_blade_height_m=min(bank['module_diameter_m']*(1-x['hub_tip_ratio'])/2 for x in rows))


def main():
    meta,data=inputs();t=data['time_s'];p=data['suction_Pa'];T=data['temperature_K']
    flow=data['flow_kg_s'];work=data['shaft_J_kg']
    air=DiluteAir();spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
    banks=[];eta=meta['eta_compressor']
    for j,b in enumerate(meta['banks']):
        active=flow[:,j]>1e-6
        env=envelope(air,p[active,j],T[active,j],work[active,j],flow[active,j],eta,b['rows'],t[active])
        k=int(np.argmax(flow[:,j]));inlet=air.air.state(float(p[k,j]),float(T[k,j]))
        constant=geometry(b,[1.]*(b['rows']+1),spec,inlet)
        if not math.isclose(constant['total_kg'],b['total_kg'],rel_tol=1e-10):raise ValueError('Constant-annulus comparison failed')
        shaped=geometry(b,env['area_fraction'],spec,inlet)
        # Shorter blades do not establish smaller bearings, seals or supports.
        # Retain the original accessory allocation as the conservative proposal.
        original_accessory=b['structural_kg']*(1-1/spec.accessory_factor)
        new_accessory=shaped['structural_kg']*(1-1/spec.accessory_factor)
        shaped['original_accessory_kg']=original_accessory
        shaped['total_with_original_accessory_kg']=shaped['total_kg']+original_accessory-new_accessory
        # Check the low-density interpolation against full HEOS compression
        # and density at actual pressure. These checks do not calibrate eta.
        selected=np.unique(np.r_[np.linspace(0,np.count_nonzero(active)-1,41,dtype=int),
            np.argmax(flow[active,j]),np.argmax(work[active,j])])
        pa=p[active,j];ta=T[active,j];wa=work[active,j]
        density_error=[];temperature_error=[];work_error=[];pressure_error=[]
        for idx in selected:
            for f in (0.,.25,.5,.75,1.):
                pr,tr,rhor=air.path(pa[idx],ta[idx],wa[idx],eta,f)
                exact=air.air.state(float(pr),float(tr))
                density_error.append(abs(float(rhor)/exact['rho_kg_m3']-1))
                if f:
                    exact_c=air.air.compress(float(pa[idx]),float(ta[idx]),float(pr),eta)
                    temperature_error.append(abs(exact_c['outlet']['T_K']-float(tr)))
                    work_error.append(abs(exact_c['shaft_J_kg']-f*wa[idx]))
            predicted=air.path(pa[idx],ta[idx],wa[idx],eta,1.)[0]
            target=max(pa[idx],data['pressure_Pa'][active,j+1][idx])
            pressure_error.append(abs(float(predicted)/target-1))
        banks.append(dict(block=j+1,original=b,envelope=env,contoured=shaped,
            excluded_max_volume_m3_s=float(np.max(np.divide(flow[~active,j]*air.R*T[~active,j],p[~active,j],
                out=np.zeros(np.count_nonzero(~active)),where=p[~active,j]>0),initial=0.)),
            caloric_checks=dict(max_relative_density_error=max(density_error),max_T_error_K=max(temperature_error),
                max_shaft_error_J_kg=max(work_error),max_relative_saved_outlet_pressure_error=max(pressure_error)),
            capacity_multiplier_over_saved_peak=b['design_suction_m3_s']/env['actual_max_volume_m3_s'][0]))
    result=dict(source=meta['source'],source_sha256=meta['source_sha256'],
        banks=banks,spec=spec.__dict__,eta_compressor=eta,excluded_flow_below_kg_s=1e-6,
        source_sha256_code={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            [Path(__file__),Path('atmo_scoops/compressor.py')]},
        qualified=False,payoff_days=None,
        scope='Prescribed-history, fixed-tip/common-shaft row-envelope mass screen. No map, stall, turning, manifold, blade minimum gauge, rotor matching or changed-cycle qualification. Full inlet capacity multiplier retained at every row.')
    target=Path('investigations/compressor_map/contour_results.json')
    target.write_text(json.dumps(result,indent=2)+'\n')
    for b in banks:
        x=b['contoured'];old=b['original']
        print(json.dumps(dict(block=b['block'],outlet_area_fraction=b['envelope']['area_fraction'][-1],
            old_tonnes=old['total_kg']/1000,new_tonnes=x['total_kg']/1000,
            retained_accessory_tonnes=x['total_with_original_accessory_kg']/1000,
            old_spin_GJ=old['spin_energy_J']/1e9,new_spin_GJ=x['spin_energy_J']/1e9,
            old_length_m=old['bank_length_m'],new_length_m=x['bank_length_m'],checks=b['caloric_checks'])))


if __name__=='__main__':main()
