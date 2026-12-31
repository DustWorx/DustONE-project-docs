"""Element → footprint, piny → pola, strona, strefa. Jedno źródło dla rozmieszczenia i budowy płytki."""
from sciezki import *
import pickle, re, collections, sys
import zrodlo
if not os.path.exists(TMP+'/dane.pkl') or os.path.getmtime(TMP+'/dane.pkl')<os.path.getmtime(REPO+'/schemat/wynik/ECU-netlista.csv'):
    pickle.dump(zrodlo.wczytaj(),open(TMP+'/dane.pkl','wb'))
el,siec,mpn=pickle.load(open(TMP+'/dane.pkl','rb'))
pins=collections.defaultdict(dict)
for (r,p),s in siec.items(): pins[r][p]=s
def fp(r):
    o=el[r]['obudowa']; L=r[0]
    if r in ('C3103',): return 'C_1210_WN_gap2.4'
    if r=='R4109': return 'C_0603_1608Metric'          # w miejscu dawnego C4103 (29.12.2026): pola i miedź płytki bez zmian
    if re.match(r'^C310[1245]$',r): return 'C_Film_L26.5mm_W13.0mm_P22.50mm'
    if re.match(r'^[RC]\d|^RT|^FB',r):
        k={'0603':'0603_1608','0805':'0805_2012','0805 albo 1206':'0805_2012','1206':'1206_3216','1210':'1210_3225','2010':'2010_5025'}.get(o)
        if o=='4527': return 'R_Shunt_Vishay_WSR2_WSR3'
        if r.startswith('FB'): return 'L_0603_1608Metric'
        return f'{L}_{k}Metric'
    M={'D1101':'D_SMC','D3102':'D_SMC','D3107':'D_SMC','D5204':'D_SMC','D3101':'D_SMA_WN_gap1.9','D3103':'D_SMB','D3104':'D_SMB','U1201':'TI_DAP0032B_HTSSOP-32','L1201':'TDK_SPM7054VC',
       'BT1301':'BatteryHolder_Renata_SMTU2032-LF_1x2032','U2101':'LQFP-100_14x14mm_P0.5mm','Y2101':'Crystal_SMD_3225-4Pin_3.2x2.5mm','Y2102':'Crystal_SMD_3215-2Pin_3.2x1.5mm','J2101':'PinHeader_2x05_P1.27mm_Vertical_SMD',
       'J3101':'Molex_MX150L_19427-0032_2x2_Horizontal','J8101':'TE_AMPSEAL_1-776163-1_35_Horizontal','J6201':'GCT_USB4720-03-A','Q3101':'TO-263-2','Q3102':'TO-263-2','Q3501':'TO-263-2','Q3103':'Infineon_PG-TO263-7-11',
       'NT3101':'NetTie_2.0mm','U4101':'QSOP-16_3.9x4.9mm_P0.635mm','Q5101':'Infineon_PG-TDSON-8-43','U5201':'TSSOP-14_4.4x5mm_P0.65mm','U5202':'TSSOP-14_4.4x5mm_P0.65mm','Q5202':'LFPAK56','Q5401':'LFPAK33',
       'U5401':'SOT-363_SC-70-6','U5501':'Infineon_PG-DSO-20-88','U6101':'SOIC-14_3.9x8.7mm_P1.27mm','D6101':'SOT-23','U6201':'SOT-23-6','U6202':'TI_DP0028A_HV','U7101':'SOIC-8_5.23x5.23mm_P1.27mm','U7102':'ST_LGA-12_2x2mm_AIS2IH',
       'U7103':'Infineon_PG-DFN-8-1','F1101':'Fuse_Bourns_MF-SM_7.98x5.44mm','F5401':'Fuse_Bourns_MF-SM_7.98x5.44mm'}
    if r in M: return M[r]
    if re.match(r'U510[1-4]',r): return 'Infineon_PG-TSDSO-14-22'
    if o.startswith('CFP5'): return 'D_SOD-128'
    if o=='SOD323': return 'Nexperia_SOD323'
    if o=='SOIC-8': return 'SOIC-8_3.9x4.9mm_P1.27mm'
    if o=='SOT-23-5': return 'SOT-23-5'
    if o=='SOT23': return 'SOT-23'
    if o=='0603' and L=='D': return 'LED_0603_1608Metric'
    raise KeyError((r,o))
BJT={'B':'1','E':'2','C':'3'}; FET={'G':'1','S':'2','D':'3'}
def pole(r,p):
    """pin ze schematu → numery pól footprintu"""
    f=fp(r)
    if f=='SOT-23':
        if r[0]=='Q': return [(FET if 'G' in pins[r] else BJT)[p]]
        if r=='D6101': return [{'L1':'1','L2':'2','GND':'3'}[p]]
        return [{'A':'1','K':'3'}[p]]                      # BAS16, BAT54, BZX84, SBAS116: 1 A, 2 n.c., 3 K
    if f in ('D_SOD-128','D_SMC','D_SMB','D_SMA_WN_gap1.9','LED_0603_1608Metric') and p in 'AK': return [{'K':'1','A':'2'}[p]]
    if f=='TO-263-2': return [{'Q3501':{'G':'1','C':'2','E':'3'}}.get(r,{'K':'1','A':'2','G':'3'})[p]]
    if r=='Q3103': return {'G':['1'],'KS':['2'],'S':['3','4','5','6','7'],'D':['8']}[p]
    if f in ('LFPAK56','LFPAK33') or r=='Q5101': return {'S':['1','2','3'],'G':['4'],'D':['5']}[p]
    if r=='BT1301': return [{'+':'1'}.get(p,'2')]
    if p=='EP': return [{'U1201':'33','U5501':'21'}.get(r,'15')]
    return [p]
WN=re.compile(r'^(CAP_HV|EXC_IN|EXC_HOT|DAMP_\d|COIL_OUT|SNUB|RDIS_\d|LIM_T\d|CAP_V_SENSE_D\d|EXC_V_SENSE_D\d|LED_HV_\d)$'); WN2={'TCI_Z1','TCI_F1'}
def strefa(r):
    s=set(pins[r].values())
    if any(WN.match(x) or x in WN2 for x in s) or 'GND_IGN' in s: return 1
    if s & {'KILL_G','KILL_MID','TCI_G','TCI_E','TCI_F2','TCI_Z2','TCI_ZE','LED_HV_A','LIM_G','TCI_DRV'}: return 1
    if r!='U6202' and any(x=='GND_USB' or x.startswith('USB_') and x not in ('USB_DM','USB_DP','USB_DET','USB_V1P8V2') for x in s): return 2
    return 0
GORA=set('J8101 J3101 J6201 BT1301 C3101 C3102 Q3101 Q3102 Q3103 Q3501 D3101 D3102 D3103 D3104 D3107 U1201 U5101 U5102 U5103 U5104 U5501 L1201 D1101 D5204 F1101 F5401 R3501 Q5101 Q5202 Q5401 J2101 U2101 Y2101 Y2102 D1201 D1102 U7103 U7102 U6202'.split())
# zabezpieczenia linii z wiązki: na górze, w pierwszym rzędzie za złączem J8101
OCHRONA='D4201 D4202 D4203 D4204 D4205 D4206 D4311 D4321 D5301 D6101 C4301 C5204 C4101 C4102 C1101'.split()
GASZACE=[f'D515{i}' for i in range(1,9)]
GORA|=set(OCHRONA)|set(GASZACE)
sys.path.insert(0,REPO+'/schemat/dane'); import bom as DBOM
def warianty(r): return 'ABC' if r=='NT3101' else DBOM.ELEMENT_WARIANTY.get(r,DBOM.ARKUSZ_WARIANTY.get(el[r]['arkusz'],'ABC'))   # jak scripts/bom.py; NT3101 to miedź
def opis_wariantu(r): return {'ABC':'A B C','A':'tylko A','BC':'tylko B/C','':'opcja - puste'}[warianty(r)]
def tylko_gora(r): return r in GORA or r.startswith('D91') and r!='D9113' or '1210' in fp(r) and r!='C3103'
if __name__=='__main__':
    import pcbnew
    zle=[]; L=PROJ+'/DustONE.pretty'; cache={}
    for r in el:
        f=fp(r)
        if f not in cache:
            m=pcbnew.FootprintLoad(L,f); cache[f]={p.GetNumber() for p in m.Pads()}
        for p in pins[r]:
            for q in pole(r,p):
                if q not in cache[f]: zle.append((r,p,q,f))
        ile={q for p in pins[r] for q in pole(r,p)}
        brak=cache[f]-ile-{''}
        if brak and f!='SOT-23': zle.append((r,'pola bez sieci',sorted(brak),f))
    print('błędy:',zle); print(collections.Counter(strefa(r) for r in el), sum(tylko_gora(r) for r in el),'na górze')
    print('USB:',[r for r in el if strefa(r)==2]); print('WN:',[r for r in el if strefa(r)==1])
