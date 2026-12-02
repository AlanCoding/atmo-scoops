"""Bounded full-cycle SLSQP with measured local derivatives and packing gate."""
import argparse,json,time
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import PchipInterpolator
from .run import HERE,EVIDENCE,evaluate,values,build

STEPS=np.array([.1,.003,.02,.003,.2])


def vector(r,temperature_buffer_K=0.):
    v=values(r)
    # Zero sets are unchanged. Use pressure*volume for receiver fill and
    # specific reserve residuals so density/length continuation does not carry
    # a stale 1/V pressure slope or a stale extensive reserve slope.
    v[1]*=r['hardware']['receiver_m3']/1500.
    v[2:4]/=r['x'][1]
    from atmo_scoops.transient.plate_optimize import constraint_vector
    names,_=constraint_vector(r)
    v[4+names.index('full_capture')]-=.01
    # The minimum over unlike materials switches its active bank as racks are
    # resized. Separate the SAME five bounds to remove that artificial kink.
    # The original cycle material gate still controls final acceptance.
    from atmo_scoops.chambers.materials import material
    limits=np.array([material(name).limit_K for name in r['inputs']['design']['materials']])
    v[4+names.index('material_K')]=1.
    return np.r_[v,(limits-temperature_buffer_K-np.array(r['peak_rack_K']))/100.]


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['probe','optimize']);p.add_argument('--index',type=int)
    p.add_argument('--base',default='seed20');p.add_argument('--prefix',default='p20');p.add_argument('--label',default='wide')
    p.add_argument('--start',help='Nearby feasible cycle at which to anchor measured derivatives')
    p.add_argument('--upper-ld',type=float,default=60);p.add_argument('--rack-curve',nargs='*',default=[])
    p.add_argument('--thermal-curve-only',action='store_true')
    p.add_argument('--temperature-buffer-K',type=float,default=0.)
    a=p.parse_args();base=json.loads((EVIDENCE/(a.base+'.json')).read_text());x0=np.array(base['x'])
    v=lambda r:vector(r,a.temperature_buffer_K)
    steps=STEPS.copy()
    if x0[0]+steps[0]>60:steps[0]=-steps[0]
    if a.action=='probe':
        x=x0.copy();x[a.index]+=steps[a.index];evaluate(x,f'{a.prefix}_{a.index}');return
    probes=[json.loads((EVIDENCE/f'{a.prefix}_{i}.json').read_text()) for i in range(5)]
    f0=v(base);J=np.column_stack([(v(r)-f0)/steps[i] for i,r in enumerate(probes)])
    measured_x=x0.copy()
    if a.start:
        base=json.loads((EVIDENCE/(a.start+'.json')).read_text())
        if not base['feasible']:raise ValueError('Restored start is not feasible')
        x0=np.array(base['x']);f0=v(base)
    bounds=np.array([[14,a.upper_ld],[.8,10],[.5,4],[.7,1.5],[298,400.]])
    # Exact current hatch constraint: front mechanism volume is proportional
    # to batch*rack; a one-metre hatch bay may not be silently overfilled.
    _,h=build(x0);d=base['inputs']['design'];c=base['inputs']['capabilities']
    available=d['stage_hatch_buffer_m']*np.pi*d['bore_m']**2/4*c['fill_fraction']
    maximum=x0[1]*x0[2]*available/max(h['stage_packing']['front_mechanisms_m3'])*(1-1e-8)
    center=bounds.mean(1);width=np.diff(bounds,axis=1).ravel()/2
    curve=None
    if a.rack_curve:
        samples=[base,*[json.loads((EVIDENCE/(s+'.json')).read_text()) for s in a.rack_curve]]
        samples.sort(key=lambda r:r['x'][2])
        correction=np.array([v(r)-f0-J@(np.array(r['x'])-x0) for r in samples])
        if a.thermal_curve_only:correction[:,:-5]=0.
        curve=PchipInterpolator([r['x'][2] for r in samples],correction,axis=0)
    def proxy(z):
        x=center+width*z
        return f0+J@(x-x0)+(curve(x[2]) if curve is not None else 0)
    def jac(z):
        A=J.copy();x=center+width*z
        if curve is not None:A[:,2]+=curve.derivative()(x[2])
        return A*width
    def pack(z):
        x=center+width*z
        return (maximum-x[1]*x[2])/maximum
    def pack_jac(z):
        x=center+width*z
        return np.array([0,-x[2],-x[1],0,0])*width/maximum
    packing=dict(type='ineq',fun=pack,jac=pack_jac)
    proposal=minimize(lambda z:proxy(z)[0]/10,(x0-center)/width,jac=lambda z:jac(z)[0]/10,
      method='SLSQP',bounds=[(-1,1)]*5,constraints=[
        dict(type='eq',fun=lambda z:proxy(z)[1:4],jac=lambda z:jac(z)[1:4]),
        dict(type='ineq',fun=lambda z:proxy(z)[4:],jac=lambda z:jac(z)[4:]),packing],
      options=dict(maxiter=100,ftol=1e-8))
    proposal_check=dict(success=bool(proposal.success),message=proposal.message,
      x=(center+width*proposal.x).tolist(),eq=proxy(proposal.x)[1:4].tolist(),
      min_inequality=float(min(np.min(proxy(proposal.x)[4:]),pack(proposal.x))))
    (HERE/(a.label+'_proposal.json')).write_text(json.dumps(proposal_check,indent=2)+'\n')
    if not proposal.success:raise ValueError('Local proposal failed: '+proposal.message)
    policy=dict(base=a.base,restored_start=a.start,measured_x=measured_x.tolist(),probe_prefix=a.prefix,rack_curve=a.rack_curve,bounds=bounds.tolist(),steps=steps.tolist(),
      maximum_batch_times_rack=maximum,proposal_x=(center+width*proposal.x).tolist(),
      variables=['L/D','batch scale','rack factor','reserve mass factor','reserve temperature K'],
      equality_scaling='receiver pressure residual times V/1500; reserve mass and energy residuals divided by batch scale',
      separate_material_constraints=True,thermal_curve_only=a.thermal_curve_only,
      temperature_buffer_K=a.temperature_buffer_K,
      model_sha256=base['model_sha256'],method='SLSQP with actual cycle values and measured local response derivatives')
    (HERE/(a.label+'_policy.json')).write_text(json.dumps(policy,indent=2)+'\n')
    (HERE/(a.label+'_response.json')).write_text(json.dumps(dict(x=x0.tolist(),values=f0.tolist(),jacobian=J.tolist()),indent=2)+'\n')
    rows=[];cache={tuple(r['x']):r for r in [base,*probes]};start=time.monotonic()
    def get(z):
        x=center+width*z;key=tuple(x)
        if key not in cache:
            if len(rows)>=12:raise RuntimeError('12-cycle refinement budget reached')
            r=evaluate(x,f'{a.label}_{len(rows):02d}');rows.append(r);cache[key]=r
        return cache[key]
    sol=minimize(lambda z:v(get(z))[0]/10,proposal.x,jac=lambda z:jac(z)[0]/10,
      method='SLSQP',bounds=[(-1,1)]*5,constraints=[
        dict(type='eq',fun=lambda z:v(get(z))[1:4],jac=lambda z:jac(z)[1:4]),
        dict(type='ineq',fun=lambda z:v(get(z))[4:],jac=lambda z:jac(z)[4:]),packing],
      options=dict(maxiter=10,ftol=.002))
    r=get(sol.x);x=center+width*sol.x
    done=dict(success=bool(sol.success and r['feasible']),solver_success=bool(sol.success),message=sol.message,
      iterations=int(sol.nit),cycles=len(rows),seconds=time.monotonic()-start,x=x.tolist(),days=r['diagnostic_payoff_days'],
      bound_hits=[policy['variables'][i] for i in range(5) if min(abs(x[i]-bounds[i]))<1e-5],packing_margin=pack(sol.x))
    (HERE/(a.label+'_selected.json')).write_text(json.dumps(r,indent=2)+'\n')
    (HERE/(a.label+'_termination.json')).write_text(json.dumps(done,indent=2)+'\n');print(done,flush=True)


if __name__=='__main__':main()
