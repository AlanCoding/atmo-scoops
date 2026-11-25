"""J2 geometry and cylindrical-shadow audit; no automatic solar-mass credit."""
import math
import numpy as np
from atmo_scoops.orbit import MU,R_EARTH
J2=1.08262668e-3
YEAR_S=365.2422*86400.

def inclination(orbit):
    n=2*np.pi/orbit.period;p=orbit.a*(1-orbit.e**2)
    cosine=-(2*np.pi/YEAR_S)/(1.5*n*J2*(R_EARTH/p)**2)
    if abs(cosine)>1:raise ValueError('No J2 sun-synchronous inclination for this orbit')
    return float(np.arccos(cosine))

def orientation(inc,raan=0.,argument=0.):
    c,s=np.cos,np.sin
    node=np.array([c(raan),s(raan),0.]);transverse=np.array([-s(raan)*c(inc),c(raan)*c(inc),s(inc)])
    return np.column_stack([c(argument)*node+s(argument)*transverse,-s(argument)*node+c(argument)*transverse,np.cross(node,transverse)])

def state(orbit,t,rotation=None):
    M=np.asarray(t)*2*np.pi/orbit.period;E=M.copy()
    for _ in range(12):E-=(E-orbit.e*np.sin(E)-M)/(1-orbit.e*np.cos(E))
    radius=orbit.a*(1-orbit.e*np.cos(E));f=2*np.arctan2(np.sqrt(1+orbit.e)*np.sin(E/2),np.sqrt(1-orbit.e)*np.cos(E/2))
    er=np.stack([np.cos(f),np.sin(f),np.zeros_like(f)],axis=-1);et=np.stack([-np.sin(f),np.cos(f),np.zeros_like(f)],axis=-1)
    pos=radius[...,None]*er;vel=(MU/orbit.h*orbit.e*np.sin(f))[...,None]*er+(orbit.h/radius)[...,None]*et
    if rotation is not None:pos=pos@rotation.T;vel=vel@rotation.T
    return pos,vel

def sun_vector(day):
    longitude=2*np.pi*np.asarray(day)/365.2422;tilt=np.radians(23.4393)
    return np.stack([np.cos(longitude),np.sin(longitude)*np.cos(tilt),np.sin(longitude)*np.sin(tilt)],axis=-1)

def illuminated(position,sun):
    along=np.asarray(position)@np.asarray(sun)
    perpendicular2=np.sum(np.asarray(position)**2,axis=-1)-along**2
    return ~((along<0)&(perpendicular2<R_EARTH**2))

def seasonal(orbit,*,ltan_hours=6.,samples=4001,days=73,arguments=12,area_m2=0.,speed_m_s=10.):
    inc=inclination(orbit);t=np.linspace(-orbit.period/2,orbit.period/2,samples)
    # True solar RA is used explicitly. Constant LTAN here neglects equation of
    # time; apsidal orientation is swept, not assumed fixed by sun synchronism.
    deployed=np.clip((abs(t)-orbit.time_at_altitude(200.))/max(np.sqrt(area_m2)/speed_m_s,1e-9),0,1)
    rows=[]
    for day in np.linspace(0,365.2422,days,endpoint=False):
        sun=sun_vector(day);raan=np.arctan2(sun[1],sun[0])+(ltan_hours-12)*np.pi/12
        for argument in np.linspace(0,2*np.pi,arguments,endpoint=False):
            rot=orientation(inc,raan,argument);pos,_=state(orbit,t,rot);lit=illuminated(pos,sun)
            rows.append(dict(day=float(day),argument_deg=float(np.degrees(argument)),beta_deg=float(np.degrees(np.arcsin(np.clip(rot[:,2]@sun,-1,1)))),
                eclipse_s=float(np.trapezoid(~lit,t)),deployed_sun_s=float(np.trapezoid(lit*deployed,t))))
    n=2*np.pi/orbit.period;p=orbit.a*(1-orbit.e**2)
    apsidal=.75*n*J2*(R_EARTH/p)**2*(5*np.cos(inc)**2-1)
    return dict(inclination_deg=float(np.degrees(inc)),apsidal_deg_day=float(np.degrees(apsidal)*86400),ltan_hours=ltan_hours,
        maximum_eclipse_s=max(r['eclipse_s'] for r in rows),minimum_deployed_sun_s=min(r['deployed_sun_s'] for r in rows),
        maximum_deployed_sun_s=max(r['deployed_sun_s'] for r in rows),rows=rows,
        limitations=['Cylindrical Earth shadow; no penumbra, Moon, attitude/shading or weather',
            'Kepler shape plus secular J2 rate; no operational J2 compensation or atmospheric guidance',
            'Season/apsis envelope, not a propagated chronological mission'])
