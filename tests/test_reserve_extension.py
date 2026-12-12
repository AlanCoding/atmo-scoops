import math
import numpy as np
import pytest
from atmo_scoops.compressor import RealAir
from atmo_scoops.transient.reserve_eos import reserve_eos
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.transient.gas_feed import state

def test_reserve_table_matches_direct_heos_and_conserves_enthalpy_identity():
 eos=reserve_eos();air=RealAir();th=properties()
 offset=float(Y@th.at(340.)[0])-air.state(1e5,340.)['h_J_kg']
 for p,T in [(1e5,260.3),(1e6,340.7),(1.1e6,390.6)]:
  r=air.state(p,T);rho=r['rho_kg_m3'];z=eos.at(rho,T)
  assert z['p']==pytest.approx(p,rel=2e-5)
  assert z['h']==pytest.approx(r['h_J_kg']+offset,abs=2.)
  assert z['h']-z['u']==pytest.approx(z['p']/rho)
  back=eos.from_u(rho,z['u']);assert back['T']==pytest.approx(T,abs=1e-9)
  assert eos.delivery_h(p,T)==pytest.approx(z['h'],abs=2.)
  gs=state(th,472.*Y,472.*z['u']/1e6,472./rho,eos)
  assert gs['T']==pytest.approx(T,abs=1e-9)


def test_compact_reserve_releases_volume_and_counts_sphere_once():
 from investigations.storage_v1_0_3.coupled import build,SEED
 cfg,h,_,_=build(SEED);g=h['gas_system'];p=h['stage_packing']
 assert h['geometry'][4]['gas_m3']>15000.
 assert p['gas_reserve_bay']['length_m']==pytest.approx(g['outer_diameter_m']+.2)
 assert p['receiver_end_m']==pytest.approx(540-g['depth_m'])
 assert p['aft_packages_m3']['gas_reserve_system']==pytest.approx((g['mass_kg']-g['shell_and_support_kg'])/cfg['capabilities']['machinery_kg_m3'])
 assert h['masses_kg']['gas_reserve_system']==g['mass_kg']


def test_reserve_eos_rejects_unmodeled_composition_and_extrapolation():
 eos=reserve_eos()
 with pytest.raises(ValueError,match='density outside'):
  eos.at(81.,340.)
 with pytest.raises(ValueError,match='temperature outside'):
  eos.at(10.,170.)
 with pytest.raises(ValueError,match='composition changed'):
  state(properties(),np.array([1.,0.,0.]),0.,1.,eos)


def test_full_bore_sphere_is_removed_before_annular_budget_gate():
 from investigations.storage_v1_0_3.coupled import build,SEED
 from atmo_scoops.transient.hardware import compile_hardware
 from atmo_scoops.transient.inputs import read_config
 cfg,_,_,_=build(SEED)
 base=compile_hardware(*read_config(cfg))
 required=base['stage_packing']['aft_required_m3']
 # The annulus must fit services, not the already allocated full-bore sphere.
 cfg['design']['aft_equipment_allowance_m3']=required*(1+1e-8)
 h=compile_hardware(*read_config(cfg))
 assert h['stage_packing']['aft_required_m3']==pytest.approx(required)
 cfg['design']['aft_equipment_allowance_m3']=required*.99
 with pytest.raises(ValueError,match='equipment volume'):
  compile_hardware(*read_config(cfg))
