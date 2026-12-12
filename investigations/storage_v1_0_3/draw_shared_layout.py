"""Minimal-label, non-scale v1.0.3 gas-volume schematic and PNG."""
import json
from pathlib import Path
from html import escape
import subprocess

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'docs'/'images'


def draw():
    r=json.loads((HERE/'shared_layout.json').read_text())
    b=r['shared_bank']; p=r['stage_reference_peak_kPa']
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="980" viewBox="0 0 1800 980">',
       '<title>v1.0.3 connected gas volumes and shared product/propellant bank</title>',
       '<desc>Four cooled inlet volumes feed a long constant-radius receiver. Aft side tanks share receiver pressure. Coast compressors fill one high-pressure product and propulsion bank, forward of the rear thrusters.</desc>',
       '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto-start-reverse"><path d="M0,0 L9,4.5 L0,9" fill="context-stroke"/></marker></defs>',
       '<rect width="1800" height="980" fill="#fffdf8"/>',
       '<style>text{font-family:DejaVu Sans,sans-serif;fill:#183042} .small{font-size:18px} .label{font-size:23px} .pressure{font-size:28px;font-weight:600}</style>']
    def text(x,y,t,cl='label',anchor='middle'):
        s.append(f'<text x="{x}" y="{y}" class="{cl}" text-anchor="{anchor}">{escape(t)}</text>')
    def line(path,color='#426a80',dash=False):
        s.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="4"'+(' stroke-dasharray="8 6"' if dash else '')+'/>')
    def arrow(path,color='#426a80'):
        s.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="4" marker-end="url(#arrow)"/>')
    def tank(x,y,w,h,fill='#e1eef6',stroke='#426a80'):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(h/2,40)}" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
    text(45,53,'v1.0.3 · One product and propellant bank','pressure','start')
    text(45,88,'Connected volumes · not to scale','small','start')
    s.append('<rect x="40" y="200" width="1610" height="540" rx="65" fill="#f6f7f6" stroke="#b6c1c5" stroke-width="2" stroke-dasharray="10 8"/>')
    # Main inlet volumes and compressor walls.
    for i,x in enumerate([70,220,370,520]):
        tank(x,420,120,160,fill='#eee9d6' if i==0 else '#e1eef6')
        text(x+60,398,'SiC' if i==0 else f'Volume {i+1}','small')
        text(x+60,458,f'{p[i]:.2f}','pressure');text(x+60,486,'kPa*','small')
        for k in range(4):line(f'M{x+20} {510+k*12} H{x+90}', '#8a7659' if i==0 else '#8ca4b1')
        arrow(f'M{x+120} 500 H{x+143}')
        text(x+132,608,f'C{i+1}','small')
    arrow('M10 500 H65');text(80,650,'Open mouth','small')
    tank(670,415,910,170)
    for k in range(5):line(f'M710 {455+k*15} H810','#8ca4b1')
    text(760,553,'Al fins','small')
    text(1125,472,'Main receiver')
    text(1125,516,f'{r["receiver"]["inventory_screen_pressure_kPa"]:.2f} kPa','pressure')
    text(1125,550,'Constant-radius central tank','small')
    # Low-pressure parallel tanks, showing two representative members of 12.
    for y in [275,635]:
        tank(1155,y,425,70)
        line(f'M1540 {y+70 if y<400 else y} V{415 if y<400 else 585}')
        text(1367,y+43,'Aft side tanks · same pressure','small')
    # All forward HP capsules are one manifold, no propulsion-only tank.
    for y in [250,300,350]:tank(700,y,315,34,fill='#f5dfba',stroke='#976123')
    text(855,232,'Shared product + propellant')
    line('M710 267 H680 V367 H710','#976123')
    line('M1005 267 H1030 V367 H1005','#976123')
    line('M680 317 H700 M1015 317 H1030','#976123')
    text(1130,165,f'Example: {b["final_nominal_bar"]:.0f} bar full · {b["rated_bar"]:.0f} bar rated','pressure')
    text(1130,193,f'{b["internal_m3"]:.0f} m³ total · 2 bar minimum','small')
    # Forward regulation avoids filling a hull-length pipe at bank pressure.
    arrow('M1030 300 V215 H1690 V470','#976123')
    s.append('<path d="M1070 203 L1085 215 L1070 227 L1055 215 Z" fill="#fffdf8" stroke="#976123" stroke-width="3"/>')
    text(1410,242,'Regulator → aft feed line','small')
    arrow('M680 300 H640 V150 H760','#976123');text(630,130,'5-day offload','small')
    for y in [480,530]:
        s.append(f'<path d="M1660 {y} h40 v25 h-40 z" fill="#b0bcc5" stroke="#426a80" stroke-width="2"/>')
        arrow(f'M1700 {y+12} H1765','#bf7132')
    line('M1690 470 V545','#976123');text(1690,600,'Thrusters','small')
    # Coast flow is explicitly compressed, not valve-equalized to the HP bank.
    arrow('M1000 585 V800 H940')
    tank(705,765,235,70,fill='#dfe9df',stroke='#4f7856')
    text(822,808,'Coast compressors')
    arrow('M705 800 H660 V367 H680','#4f7856')
    text(1090,805,'Receiver drawdown','small')
    # Auxiliary liquid volumes have a distinct color and no gas-port connection.
    tank(80,770,240,70,fill='#e0eee7',stroke='#4f7856')
    text(200,798,'NH₃ buffers','small');text(200,826,'50 bar · four loops','small')
    tank(370,770,240,70,fill='#eee9df',stroke='#8a7659')
    text(490,798,'Thermal buffer','small');text(490,826,'10 bar initially','small')
    text(45,910,'* Inlet-volume labels: separate saved-cycle peaks. Receiver: inventory calculation. HP bank: 340 K, five-day stock.','small','start')
    text(45,942,f'At 360 K the full bank reaches {b["maximum_warm_bar"]:.0f} bar. Pressure ratings and transient closure are distinct.','small','start')
    s.append('</svg>')
    path=OUT/'v1_0_3_volumes.svg';path.write_text('\n'.join(s)+'\n')
    subprocess.run(['convert',str(path),str(path.with_suffix('.png'))],check=True)


if __name__=='__main__':draw()
