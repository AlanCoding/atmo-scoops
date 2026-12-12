"""Focused version-decision figures. Run with the repository venv; ImageMagick renders PNGs."""
from pathlib import Path
from html import escape
import subprocess

OUT=Path(__file__).resolve().parents[2]/'docs'/'images'
INK='#243e4b'; BLUE='#287d9b'; GOLD='#ac6e25'; GREEN='#357b66'; RED='#b24f46'
class Figure:
    def __init__(self, name, title, subtitle):
        self.name=name
        self.s=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="640" viewBox="0 0 1200 640">',f'<title>{escape(title)}</title>',f'<desc>{escape(subtitle)}</desc>', '<rect width="1200" height="640" fill="#fcfcf8"/>', '<defs>']
        for c in (INK,BLUE,GOLD,GREEN,RED):
            self.s.append(f'<marker id="a{c[1:]}" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto-start-reverse"><path d="M0 0L9 4.5L0 9Z" fill="{c}"/></marker>')
        self.s.append('</defs>')
        self.text(40,49,title,28,bold=True);self.text(40,82,subtitle,17)
    def text(self,x,y,s,size=20,color=INK,bold=False,anchor='start'):
        self.s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="{color}" text-anchor="{anchor}"'+(' font-weight="bold"' if bold else '')+f'>{escape(s)}</text>')
    def box(self,x,y,w,h,label='',fill='#e5eff2',stroke=BLUE,rounded=16):
        self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rounded}" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        if label:self.text(x+w/2,y+h/2+7,label,20,anchor='middle')
    def path(self,d,c=BLUE,arrow=False,dash=False,width=3):
        self.s.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width}"'+(f' marker-end="url(#a{c[1:]})"' if arrow else '')+(' stroke-dasharray="8 6"' if dash else '')+'/>')
    def dot(self,x,y,r=4,c=GOLD):self.s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    def plates(self,x,y,w,h,c=GREEN):
        for j in range(6):self.path(f'M{x} {y+j*h/5} H{x+w}',c,width=5)
    def finish(self,footer):
        self.path('M40 579 H1160',INK,width=1)
        self.text(40,613,footer,16)
        self.s.append('</svg>');p=OUT/(self.name+'.svg');p.write_text('\n'.join(self.s)+'\n')
        subprocess.run(['magick','-background','#fcfcf8',str(p),str(p.with_suffix('.png'))],check=True)

f=Figure('version_alpha_decision','v1.0.0-alpha · Cooling by adding nitrogen','Original retention concept: the coolant becomes part of the stored gas. Not a solved cycle.')
f.box(340,200,670,205,'',rounded=55);f.text(565,245,'Air + vaporized coolant',25,bold=True)
f.box(90,130,200,80,'Liquid N₂',fill='#e5f1ea',stroke=GREEN)
f.path('M290 170 H380 V270',GREEN,True);f.path('M75 305 H330',BLUE,True);f.text(75,280,'Incoming air')
for i in range(12):f.dot(440+(i%6)*85,285+(i//6)*65,7,BLUE)
for i in range(15):f.dot(460+(i%5)*100,310+(i//5)*30,5,GREEN)
f.path('M340 200 V405',RED,dash=True,width=5);f.text(60,445,'Mouth closes to retain the batch',19,color=RED);f.path('M260 430 L340 388',RED)
f.text(500,465,'Cooling lowers temperature.',23,bold=True)
f.text(500,500,'Injected N₂ also occupies tank volume.',21)
f.finish('Design pivot: solid coolers absorb heat without adding coolant molecules to the stored gas.')

f=Figure('version_1_0_0_decision','v1.0.0 · Store the heat in solid plates','Open inlet and staged compression; SiC up front, aluminum downstream. Functional detail, not scale.')
f.text(65,145,'DIVE',19,bold=True);f.box(60,170,500,160,'');f.plates(185,206,185,80)
f.path('M75 250 H175',BLUE,True);f.path('M380 250 H445',BLUE,True)
f.box(450,190,70,120,'C',fill='#e5e7eb',stroke=INK);f.text(95,365,'Gas passes parallel to the plates.',19)
f.text(640,145,'COAST',19,bold=True);f.box(640,280,485,50,'Gas chamber',fill='#eef2f1',stroke=INK)
f.plates(760,167,235,70);f.path('M875 280 V250',GREEN,True);f.text(645,365,'Extract the racks; radiate stored heat.',19)
for x in [780,865,950]:f.path(f'M{x} 160 v-40',RED,True)
f.text(90,445,'Solid heat storage + compressors',26,bold=True)
f.text(90,487,'Thermal recovery requires moving the cooling surfaces out during coast.',21)
f.finish('Historical numerical snapshot. This panel isolates the solid-cooler decision, not later reserve revisions.')

f=Figure('version_1_0_1_decision','v1.0.1 · Propellant from a valve-connected reserve','Liquid product stays separate. The gas reserve is isolated from coast receiver drawdown.')
f.box(70,190,390,150,'Main gas receiver',rounded=55)
f.box(650,190,300,150,'Aft gas reserve',rounded=55)
f.path('M460 265 H650',BLUE,True)
f.path('M527 248 L551 265 L527 282 Z M575 248 L551 265 L575 282 Z',INK)
f.text(550,220,'Valve',18,anchor='middle');f.text(560,377,'No refill compressor',19,anchor='middle',bold=True)
f.path('M950 265 H1130',GOLD,True);f.text(980,235,'Thrusters',20,color=GOLD)
f.path('M260 340 V440 H430',BLUE,True);f.box(430,405,240,80,'Liquefaction')
f.path('M670 445 H780',BLUE,True);f.box(780,405,220,80,'Liquid product',rounded=36)
f.text(75,530,'Early thrust uses stored gas; the valve admits receiver gas when pressure permits.',20)
f.finish('Reserve pressure follows mass, temperature and valve flow; no unmodeled pressure boost is credited.')

f=Figure('version_1_0_2_decision','v1.0.2 · Keep downstream fins inside','9 m diameter · 540 m selected length · skin friction and stowed packing included.')
f.box(50,165,325,265,'',fill='#f1f3f1',stroke=INK);f.text(75,198,'FRONT SiC',18,bold=True)
f.plates(95,265,175,80,INK);f.path('M185 260 V215',GREEN,True)
f.text(75,395,'Still deploys to radiate.',18)
f.box(435,165,330,265,'',fill='#f1f3f1',stroke=INK);f.text(460,198,'DOWNSTREAM Al FINS',18,bold=True)
f.plates(475,265,250,80);f.path('M520 365 V240 H680 V365',BLUE,width=9)
f.text(460,395,'Fixed fins + ammonia tubes',18)
f.box(880,225,270,135,'Shared radiator',fill='#e5f1ea',stroke=GREEN)
f.path('M680 240 H820 V250 H880',RED,True);f.path('M880 335 H820 V365 H520',BLUE,True)
f.text(790,200,'Coast heat recovery',18)
f.text(75,487,'The solid absorbs the pulse; the coolant restores it over the coast.',23,bold=True)
f.text(75,529,'No downstream rack extraction through pressure hatches.',21)
f.finish('Three deployed systems remain: front SiC, solar arrays, and one shared radiator assembly.')

f=Figure('version_1_0_3_decision','v1.0.3 · One bank for product and propellant','Replace liquid product tanks and the dedicated low-pressure thruster reserve with shared gas storage.')
f.box(50,215,300,135,'Main gas receiver',rounded=50)
f.path('M350 280 H430',BLUE,True);f.box(430,230,210,100,'Coast compressor')
f.path('M640 280 H720',BLUE,True)
for y in [195,255,315]:f.box(720,y,275,42,fill='#f3e4cb',stroke=GOLD,rounded=21)
f.path('M985 216 H1020 V337 H985 M995 276 H1020 M720 216 H700 V336 H720 M700 276 H720',GOLD);f.text(855,160,'Shared HP capsules',22,anchor='middle',bold=True)
f.path('M1020 280 H1150',GOLD,True);f.text(1035,245,'Thrusters',18,color=GOLD)
f.path('M850 357 V440 H1080',GOLD,True);f.text(750,480,'Product transfer every five days',21,color=GOLD)
f.text(65,440,'No liquefaction plant.',23,bold=True);f.text(65,485,'No propulsion-only tank.',23,bold=True)
f.finish('Accepted architecture; tank pressure remains provisional. A new integrated mass payoff is not established.')

f=Figure('version_1_0_4_quench','v1.0.4-candidate · A circulating solid heat sink','Proposal A: particulate quench. It can be tested without a jet compressor. Geometry is schematic.')
f.box(220,205,450,150,'',fill='#f4eadb',stroke=GOLD);f.text(340,193,'Quench → mixture diffuser',21,bold=True)
f.path('M45 285 H210',BLUE,True);f.text(45,255,'Hot air',20)
f.box(85,115,225,65,'Cold particles',fill='#e5f1ea',stroke=GREEN);f.path('M280 180 V255',GREEN,True)
for i in range(24):f.dot(260+i%8*48,265+i//8*28,4)
f.path('M670 280 H735',BLUE,True);f.box(735,205,180,150,'Bulk separator',fill='#e5eff2')
f.path('M915 280 H1125',BLUE,True);f.text(940,225,'Plate cooling',18);f.text(940,250,'+ compression',18)
f.box(685,415,265,65,'Hot powder pockets',fill='#f4eadb',stroke=GOLD);f.path('M825 355 V410',GOLD,True)
f.path('M685 448 H170 V180',GREEN,True,dash=True);f.text(230,430,'Coast: recover + cool',19,color=GREEN)
f.text(75,535,'10–30 μm starting range · 30 kg solids / kg air screening loading',21)
f.finish('Recover mixture momentum before trapping particles. Powder losses, erosion and separation remain unverified.')

f=Figure('version_1_0_4_jet','v1.0.4-candidate · Replace only the first compressor block','Proposal B: zero or one distributed ejector stage. It can be tested without particulate injection.')
f.box(60,115,250,65,'Motive-gas reservoir',fill='#f3e4cb',stroke=GOLD)
f.path('M310 148 H430 V260',GOLD,True);f.text(480,150,'Pressure-fed nozzle rack',20,color=GOLD)
f.path('M50 335 H320',BLUE,True);f.text(60,305,'Suction gas',21)
# Two representative parallel ejector cells, with clear enclosed receiving passages.
for y in [250,385]:
    f.path(f'M430 260 V{y+20} H470',GOLD)
    f.path(f'M470 {y} L505 {y+17} L470 {y+34} Z',GOLD)
    f.path(f'M530 {y-20} L575 {y-3} H740 L840 {y-25} M530 {y+56} L575 {y+39} H740 L840 {y+61}',BLUE,width=4)
    f.path(f'M505 {y+17} H660',GOLD,True)
f.path('M840 180 V225 M840 311 V360 M840 446 V480',INK,width=7)
f.text(1020,190,'Sealed rack boundary',16,anchor='middle');f.path('M975 195 H840 V210',INK)
f.text(560,222,'Mixing passages',19);f.text(752,222,'Diffusers',19)
f.box(850,230,120,225,'',fill='#e5eff2');f.text(910,330,'Discharge',17,anchor='middle');f.text(910,355,'plenum',17,anchor='middle')
f.path('M970 335 H1130',BLUE,True);f.text(990,285,'Clean-up +',17);f.text(990,310,'mechanical C',17)
f.path('M880 455 V520 H185 V180',GOLD,True,dash=True);f.text(350,552,'Coast: recompress motive gas (energy and inventory are paid)',19,color=GOLD)
f.finish('~2× pressure with ~2× gas mass gives little suction-volume relief at equal temperature. Compare whole systems.')
