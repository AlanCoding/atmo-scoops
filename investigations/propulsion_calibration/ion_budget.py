"""Conditional ionization/kinetic/heat budget; not a measured thruster map.

All supplied gas leaves as singly ionized, collimated equal-speed molecules or
atoms. Chemical energy leaves with that plume. Other conversion losses have an
explicit retained fraction. Partial ionization and velocity dispersion require
a different budget; this is not a universal efficiency ceiling.
"""
import math
from .budget import chemistry_floor,G0


def point(isp_s,other_efficiency=.8,retained_other_fraction=.2,*,atomic=True,
          mass_fractions=(.755,.232,.013)):
    if not all(math.isfinite(x) for x in (isp_s,other_efficiency,retained_other_fraction)):
        raise ValueError('Finite propulsion capabilities required')
    if not 0<other_efficiency<=1 or not 0<=retained_other_fraction<=1:
        raise ValueError('Invalid conversion or retention fraction')
    if len(mass_fractions)!=3 or not all(math.isfinite(y) for y in mass_fractions):
        raise ValueError('Finite N2/O2/Ar mass fractions required')
    floor=chemistry_floor(isp_s,mass_fractions,atomic)
    kinetic=floor['collimated_jet_J_kg'];chemical=floor['chemical_J_kg']
    electric=(kinetic+chemical)/other_efficiency
    losses=(kinetic+chemical)*(1/other_efficiency-1);retained=retained_other_fraction*losses
    eta=kinetic/electric
    return dict(isp_s=isp_s,atomic=atomic,mass_fractions=list(mass_fractions),
        other_efficiency=other_efficiency,retained_other_fraction=retained_other_fraction,
        eta_thruster=eta,retained_thruster_loss=retained/(electric-kinetic),
        chemical_J_kg=chemical,kinetic_J_kg=kinetic,electric_J_kg=electric,
        retained_J_kg=retained,other_escaping_J_kg=losses-retained,
        electrical_J_per_Ns=electric/(G0*isp_s),
        complete_ionization_efficiency_ceiling=floor['ideal_complete_ionization_efficiency_ceiling'],
        qualified=False,scope='Conditional energy-consistent capability; other efficiency is an R&D assumption, not measured air-thruster performance')
