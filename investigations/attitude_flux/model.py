"""A retained gas stream has an angular-momentum flux at the mouth.

Body x points mouth-to-tail. Positive theta rotates that axis counterclockwise
away from the incoming flow. The inlet lies at x=-arm relative to the CM.
For centered admission, the flux about CM is +mdot*arm*V*sin(theta), before
unknown exterior pressure/shear moments and attitude-control reactions.
"""
import numpy as np
from scipy.integrate import solve_ivp


def capture_event(mass,inertia,arm,speed,theta,omega,incoming_mass):
    """Exact planar inelastic capture at the mouth; independent conservation test.

    After the event the particle remains at the capture point. Subsequent
    internal redistribution is deliberately not modeled by this fixture.
    """
    if min(mass,inertia)<=0 or min(arm,speed,incoming_mass)<0:raise ValueError('Invalid event inputs')
    reduced=mass*incoming_mass/(mass+incoming_mass)
    new_inertia=inertia+reduced*arm**2
    angular=inertia*omega+reduced*arm*speed*np.sin(theta)
    return dict(inertia=new_inertia,omega=angular/new_inertia,
                angular_momentum_about_new_CM=angular,
                center_shift_body_m=[-incoming_mass*arm/(mass+incoming_mass),0.])


def error_response(time,coefficient,inertia,*,initial_theta=1.,initial_rate=0.,
                   restoring=0.,damping=0.,step=.5,rtol=1e-9):
    """Linear incremental angle about an otherwise tracked nominal attitude.

    Restoring and damping are explicit hypothetical coefficients (N m/rad,
    N m s/rad), never assumed aerodynamic or actuator capabilities. I is held
    fixed; this is a component perturbation screen, not a coupled flight solve.
    """
    t=np.asarray(time,float);K=np.asarray(coefficient,float)
    if len(t)!=len(K) or np.any(np.diff(t)<=0) or inertia<=0:
        raise ValueError('Invalid perturbation history')
    def rhs(now,y):
        return [y[1],((np.interp(now,t,K)-restoring)*y[0]-damping*y[1])/inertia]
    sol=solve_ivp(rhs,(t[0],t[-1]),[initial_theta,initial_rate],method='DOP853',
                  max_step=step,rtol=rtol,atol=1e-12,dense_output=True)
    if not sol.success:raise RuntimeError(sol.message)
    out=np.linspace(t[0],t[-1],1201);y=sol.sol(out)
    return dict(time_s=out.tolist(),angle=y[0].tolist(),rate=y[1].tolist(),
                final_angle=float(y[0,-1]),final_rate=float(y[1,-1]),nfev=sol.nfev)
