"""Conservation and material-limit checks for the isolated storage investigation."""
from types import SimpleNamespace
import math
import numpy as np
import pytest
from investigations.storage_v1_0_3.storage import Air,vessel,StorageProblem


def test_high_pressure_density_and_internal_energy_are_consistent():
 air=Air();state=air.state(30e6,350.)
 p,u,h,cv,cp=air.density_state(state['rho_kg_m3'],350.)
 assert p==pytest.approx(30e6,rel=1e-9)
 assert h-u==pytest.approx(p/state['rho_kg_m3'],rel=1e-9)
 assert cp>cv>0
 assert abs(state['Z']-1)>.01  # This test exercises the nonideal regime.


def test_spherical_shell_meets_lame_hoop_stress_and_counts_packing():
 z=vessel(5e6,50.,7.5)
 ri=z['outer_diameter_m']/2-z['wall_m'];ro=z['outer_diameter_m']/2
 hoop=1.5*5e6*(2*ri**3+ro**3)/(2*(ro**3-ri**3))
 assert hoop==pytest.approx(150e6,rel=1e-12)
 assert z['package_m3']>z['internal_m3']
 assert z['mass_kg']==pytest.approx(z['shell_kg']+z['support_kg']+z['fittings_kg'])
 assert z['outer_diameter_m']<=7.5


def problem(*,flow):
 air=Air();hin=air.state(3e6,380.)['h_J_kg']
 return SimpleNamespace(air=air,time=np.array([0.,30.]),grid=np.array([0.,10.,20.,30.]),dt=np.full(3,10.),
  dm_in=np.array([0.,.3,0.]) if flow else np.zeros(3),dm_out=np.array([.15,0.,0.]) if flow else np.zeros(3),
  export=np.array([0.,0.,.75]) if flow else np.zeros(3),warm=np.full(3,340.),feed_h=np.full(3,hin),
  product_kg=.15 if flow else 0.,propellant_kg=.15 if flow else 0.,store_product=flow,store_prop=flow,
  in_scale=1.,out_scale=1.)


def test_closed_tank_relaxes_without_inventing_inventory():
 p=problem(flow=False);r=StorageProblem.cycle(p,.1,100.,1.,360.)
 assert r['valid'] and 340<=r['final_K']<360
 assert r['mass_recurrence_kg']==pytest.approx(0,abs=1e-12)
 assert r['produced_kg']==0 and r['heat_J_per_cycle']>0
 assert r['energy_balance_max_J']<1e-4


def test_five_pass_fill_propulsion_and_finite_offload_conserve_mass_and_energy():
 p=problem(flow=True);r=StorageProblem.cycle(p,.1,100.,1.,340.,histories=True)
 assert r['valid']
 assert r['produced_kg']==pytest.approx(.75)
 assert r['initial_kg']==pytest.approx(1.15)
 assert r['post_offload_kg']==pytest.approx(1.15)
 assert r['mass_recurrence_kg']==pytest.approx(0,abs=1e-12)
 assert r['energy_balance_max_J']<1e-4
 assert r['history'][-1][1]==pytest.approx(r['initial_kg'])


def electrical_problem(*,sun):
 from investigations.storage_v1_0_3.power import PowerReplay
 p=object.__new__(PowerReplay)
 p.dt=np.array([10.]);p.phase=np.array([1000.]);p.sun=np.array([sun])
 p.hw={'safe_s':0.};p.c={'solar_W_m2':1e6,'deployment_m_s':10.,'solar_clearance_lengths':1.,'discharge_eta':.8,'charge_eta':.9}
 p.d={'battery_MW':10.,'bus_MW':20.};p.capacity=200.;p.initial=100.;p.floor=0.;p.target=0.;p.load=np.array([2.,2.])
 return p


def test_electrical_replay_debits_discharge_conversion_and_never_overcharges():
 p=electrical_problem(sun=0.)
 z=p.evaluate(1.,np.zeros(2))
 assert z['terminal_MJ']==pytest.approx(-25.)
 assert z['minimum_SOC']==pytest.approx(.375)
 assert z['maximum_discharge_MW']==pytest.approx(2.)
 p.sun[:]=1.
 z=p.evaluate(100.,np.zeros(2))
 assert z['terminal_MJ']==pytest.approx(0.)
 assert z['maximum_discharge_MW']==0.


def test_electrical_replay_saturating_charge_is_energy_bounded():
 p=electrical_problem(sun=0.)
 p.dt=np.array([10.,40.]);p.phase=np.array([1000.,1000.]);p.sun=np.array([0.,1.]);p.load=np.array([2.,2.,2.])
 z=p.evaluate(10.,np.zeros(3))
 # First interval removes 25 MJ; second starts in the 20 s taper regime.
 assert z['terminal_MJ']==pytest.approx(-25.*math.exp(-2.))
 assert z['minimum_SOC']==pytest.approx(.375)
