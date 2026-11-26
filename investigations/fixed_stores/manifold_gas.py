"""Geometry-counted gas drag screen for fixed-cooler face grids and U-turns.

Prescribed-history study, not a solved plate/manifold flow field. No slip credit,
new heat-transfer area or pressure-independent capture improvement is granted.
"""
import hashlib,json,math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result

HERE=Path('investigations/fixed_stores')
SOURCE=Path('results/transient/fixed_stores/closure/restored/cycle.json.gz')


def cd_screen(Re):
    """Existing provisional cylinder screen, checked against published Cd below.

    This is deliberately not called a fitted array correlation. It is 10–24%
    above the cited isolated-cylinder no-slip values at Re=20,40,100.
    """
    return 1+10/np.maximum(Re,1e-30)**(2/3)


def obstruction(g,route):
    A=g['frontal_m2'];rows=route['row_count'];D=route['assumptions']['outer_m']
    nturns=sum((int(n)-1)*count for n,count in route['leg_count_histogram'].items())
    # Use the maximum counted face blockage and largest grid diameter on every
    # row. Returns use a projected rectangle, not their full curved wet area.
    grid=2*rows*A*route['max_single_face_grid_frontal_fraction']
    turns=nturns*D*(route['plate_pitch_m']+D)
    face_fraction=(grid+turns)/(2*rows*A)
    if not 0<=face_fraction<.2:raise ValueError('Not a dilute-obstruction screen')
    return dict(area_m2=A,faces=2*rows,face_blockage=face_fraction,
        objects=[dict(name='face_grid',diameter_m=route['max_grid_outer_m'],projected_m2=grid),
                 dict(name='return_bends',diameter_m=D,projected_m2=turns)],
        unmodeled='Plate interaction, perimeter-trunk intrusion, joints and axial tube skin friction; this is not total gas-side loss')


def resistance(flow,p,T,rho,geometry,R=287.):
    flow,p,T,rho=np.broadcast_arrays(flow,p,T,rho);active=flow>0
    if np.any(flow<0) or np.any((p<=0)|(T<=0)|(rho<=0)):
        raise ValueError('Positive gas state and nonnegative flow required')
    A=geometry['area_m2'];beta=1-geometry['face_blockage']
    u=flow/(rho*A*beta);mu=1.716e-5*(np.maximum(T,200.)/273.15)**1.5*(273.15+110.4)/(np.maximum(T,200.)+110.4)
    mach=u/np.sqrt(1.4*R*T);rows=[];total=np.zeros_like(u)
    for obj in geometry['objects']:
        D=obj['diameter_m'];Re=rho*u*D/mu
        Kn=mu/p*np.sqrt(math.pi*R*T/2)/D
        dp=np.where(active,.5*rho*u*u*cd_screen(Re)*obj['projected_m2']/A,0.)
        total+=dp;rows.append(dict(Re=Re,Kn=Kn,drop_Pa=dp))
    return dict(drop_Pa=total,power_W=total*flow/rho,Mach=mach,objects=rows)


def inputs():
    meta=HERE/'manifold_gas_input.json';curves=HERE/'manifold_gas_input.npz'
    if meta.exists():
        request=json.loads(meta.read_text())
        if request['curves_sha256']!=hashlib.sha256(curves.read_bytes()).hexdigest():raise ValueError('Input curves changed')
        return request,dict(np.load(curves))
    r=read_result(SOURCE);h=r['history'];hw=r['hardware']
    flow=np.column_stack([h['pump_kg_s'],h['coast_kg_s']])[:,1:]
    density=np.maximum(np.asarray(r['gas_species_kg']),0).sum(axis=2)/np.array([g['gas_m3'] for g in hw['geometry']])
    data=dict(time_s=r['time_s'],flow_kg_s=flow,pressure_Pa=h['pressure_Pa'],temperature_K=h['gas_K'],density_kg_m3=density,
        original_compression_MW=h['stage_compression_base_MW'],original_rack_loss_MW=h['rack_loss_MW'])
    np.savez_compressed(curves,**data)
    geometries=[obstruction(g,s['routing']) for g,s in zip(hw['geometry'][1:],r['cooling']['description']['hardware']['geometry'])]
    cap=r['inputs']['capabilities']
    request=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        curves_sha256=hashlib.sha256(curves.read_bytes()).hexdigest(),geometries=geometries,
        eta=cap['eta_motor']*cap['eta_compressor'],
        flow_rule='Racks 2–4: their outlet pumps. Rack 5: coast withdrawal, not incoming collection flow.',
        source_evidence='closure_evidence.json')
    meta.write_text(json.dumps(request,indent=2)+'\n');return request,{k:np.asarray(v) for k,v in data.items()}


def run():
    target=HERE/'manifold_gas_results.json'
    if target.exists():raise FileExistsError('Preserve evidence')
    request,z=inputs();t=z['time_s'];results=[];power=[]
    for i,g in enumerate(request['geometries']):
        flow=z['flow_kg_s'][:,i];p=z['pressure_Pa'][:,i+1];T=z['temperature_K'][:,i+1];rho=z['density_kg_m3'][:,i+1]
        r=resistance(flow,np.maximum(p,1e-20),np.maximum(T,200.),np.maximum(rho,1e-30),g)
        energy=np.trapezoid(r['power_W'],t)/request['eta']/1e6;power.append(r['power_W']/request['eta'])
        transported=np.trapezoid(flow,t);peak=int(np.argmax(flow))
        invalid=(r['Mach']>.3)|(r['drop_Pa']>p*.05)
        details=[]
        for obj,calc in zip(g['objects'],r['objects']):
            bad=(calc['Re']<1)|(calc['Re']>180)|(calc['Kn']>.01)
            invalid|=bad
            details.append(dict(name=obj['name'],Re_at_peak_flow=float(calc['Re'][peak]),
                Kn_at_peak_flow=float(calc['Kn'][peak]),drop_at_peak_flow_Pa=float(calc['drop_Pa'][peak]),
                transported_fraction_outside_screen=float(np.trapezoid(flow*bad,t)/transported)))
        results.append(dict(rack=i+2,geometry=g,transported_kg=float(transported),electric_MJ=float(energy),
            peak_electric_W=float(max(power[-1])),peak_flow_time_s=float(t[peak]),peak_flow_kg_s=float(flow[peak]),
            pressure_at_peak_flow_Pa=float(p[peak]),drop_at_peak_flow_Pa=float(r['drop_Pa'][peak]),
            drop_over_pressure_at_peak_flow=float(r['drop_Pa'][peak]/p[peak]),Mach_at_peak_flow=float(r['Mach'][peak]),
            total_transported_fraction_outside_screen=float(np.trapezoid(flow*invalid,t)/transported),objects=details))
    total=sum(r['electric_MJ'] for r in results);base=float(np.trapezoid(z['original_compression_MW'].sum(axis=1),t))
    rack=float(np.trapezoid(z['original_rack_loss_MW'].sum(axis=1),t))
    benchmarks=[dict(Re=Re,published_Cd=Cd,screen_Cd=float(cd_screen(Re)),relative_error=float(cd_screen(Re)/Cd-1))
        for Re,Cd in ((20,2.0057),(40,1.5016),(100,1.3389))]
    output=dict(source_sha256=request['source_sha256'],banks=results,isolated_cylinder_benchmarks=benchmarks,
        electric_MJ=total,three_times_screen_MJ=3*total,peak_total_electric_W=float(np.max(np.sum(power,axis=0))),
        base_compression_MJ=base,existing_plate_surcharge_MJ=rack,fraction_of_compression=total/base,
        model='Independent no-slip face obstacles, homogeneous velocity, mild blockage correction, no wake shielding credit',
        uncertainty='1x and 3x are sensitivity assumptions, not statistical or rigorous physical bounds',
        integrated=False,qualified=False,operating_payoff_days=None)
    target.write_text(json.dumps(output,indent=2,allow_nan=False)+'\n');print(json.dumps(output,indent=2))


if __name__=='__main__':run()
