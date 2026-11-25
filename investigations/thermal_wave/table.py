from pathlib import Path
import numpy as np
from investigations.reacting_inlet.equilibrium import mixture,Y

class EquilibriumTable:
    def __init__(self,path):
        self.path=Path(path)
        if not self.path.exists():self.build()
        z=np.load(self.path);self.T=z['T'];self.lp=z['lp'];self.h=z['h'];self.cp=z['cp'];self.R=z['R']
    def build(self):
        T=np.r_[np.arange(200.,2000.1,25),np.arange(2025.,8000.1,25)];lp=np.linspace(np.log(1e-4),np.log(1000),29)
        h=np.zeros((len(lp),len(T)));cp=h.copy();R=h.copy();gas=mixture()
        for i,p in enumerate(np.exp(lp)):
            for j,t in enumerate(T):
                gas.TPY=t,p,Y;gas.equilibrate('TP',rtol=1e-10,max_steps=3000)
                h[i,j]=gas.enthalpy_mass;cp[i,j]=gas.cp_mass;R[i,j]=8314.462618/gas.mean_molecular_weight
        if np.any(np.diff(h,axis=1)<=0):raise ValueError('Nonmonotone equilibrium caloric table')
        self.path.parent.mkdir(parents=True,exist_ok=True);np.savez_compressed(self.path,T=T,lp=lp,h=h,cp=cp,R=R)
    def __call__(self,p):
        q=np.log(p)
        if not self.lp[0]<=q<=self.lp[-1]:raise ValueError(f'Pressure outside property table: {p}')
        i=max(0,min(len(self.lp)-2,int(np.searchsorted(self.lp,q)-1)));w=(q-self.lp[i])/(self.lp[i+1]-self.lp[i])
        return (self.T,*[(1-w)*a[i]+w*a[i+1] for a in (self.h,self.cp,self.R)])
