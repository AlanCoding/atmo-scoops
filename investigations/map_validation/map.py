"""A local additive response map proposes; it never certifies feasibility."""
import numpy as np

def calibration_status(mapping):
    # These are conservative derivative-refresh thresholds, not relaxed
    # physical acceptance or certified surrogate error bounds.
    limits={'receiver_fill_error_Pa':25.,'reserve_periodic_mass_kg':.05,'reserve_periodic_MJ':.5}
    validation=mapping.get('validation',[])
    worst={k:max((abs(v['errors'][k]) for v in validation),default=float('inf')) for k in limits}
    return dict(refresh_local_derivatives=any(worst[k]>limits[k] for k in limits),
        observed_error=worst,refresh_thresholds=limits,certifies_feasibility=False)

def predict(mapping,x,*,equation_hash):
    if mapping['model_sha256']!=equation_hash:raise ValueError('Response map belongs to different equations')
    x=np.asarray(x,float);bounds=np.asarray(mapping['sampled_bounding_box'],float);x0=np.asarray(mapping['x0'],float)
    if x.shape!=x0.shape or not np.all(np.isfinite(x)):raise ValueError('Invalid coordinate vector')
    if np.any(x<bounds[:,0]-1e-12) or np.any(x>bounds[:,1]+1e-12):raise ValueError('Outside sampled domain: measure another boundary contract')
    y=np.asarray(mapping['y0'])+np.asarray(mapping['jacobian'])@(x-x0)
    return dict(values=dict(zip(mapping['outputs'],y.tolist())),certifies_feasibility=False,
                calibration=calibration_status(mapping),
                uncertainty='Observed held-out errors only; bounding-box corners are not exhaustively validated')
