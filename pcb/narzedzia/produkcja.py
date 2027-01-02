#!/usr/bin/env python3
"""produkcja.py — pliki produkcyjne płytki ECU do pcb/produkcja/, a ze zmienną PLYTA=HMI płytki HMI do pcb/produkcja/HMI/ (Python z KiCad 10; płytki w projekcie nie zmienia, pracuje na kopii w .robocze):
  DustONE-ECU-gerber.zip   Gerber 13 warstw (HMI: 11) + wiertła (metalizowane i niemetalizowane osobno) — ten plik wgrywa się do JLCPCB
  montaz-A.csv, -B.csv, -C.csv   elementy obsadzone w wariancie: położenie, strona, kąt, wartość, numer producenta (układ współrzędnych jak w Gerberach)
  montaz-A-gora.pdf, -spod.pdf, montaz-BC-…   rysunki montażowe 2:1 na A4; element przekreślony = nieobsadzony; spód widziany od spodu
  DustONE-ECU.step         model 3D płytki z elementami (wariant A)
  HMI ma jeden wariant: montaz-HMI.csv, montaz-HMI-ekran.pdf (strona F), montaz-HMI-sciana.pdf (strona B), wydruk-1do1-ekran.pdf i -sciana.pdf (pola i obrys w skali 1:1 do przyłożenia części), DustONE-HMI.step
  zrodlo.txt               skrót pliku płytki, z którego powstał komplet — scripts/kontrola.py zgłasza błąd, gdy płytka jest nowsza
Po wygenerowaniu: gerber_spr.py. Warianty i numery z schemat/wynik/ECU-BOM.csv (HMI-BOM.csv); niezgodność z polem „Warianty” (HMI: z numerem części „MPN”) na płytce = kod 1."""
import os,sys,re,csv,glob,shutil,zipfile,hashlib,subprocess,concurrent.futures as cf,pcbnew
from sciezki import PROJ,REPO,TMP,PLYTA,MIEDZ
CLI=os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
M3D=os.environ.get('KICAD10_3DMODEL_DIR') or os.path.join(os.path.dirname(os.path.dirname(CLI)),'share','kicad','3dmodels'); M3D=M3D.replace('\\','/')
ECU=PLYTA=='ECU'; N='DustONE-'+PLYTA; WY=os.path.join(REPO,'pcb','produkcja',*([] if ECU else [PLYTA])); ROB=os.path.join(TMP,'produkcja-'+PLYTA); PLY=os.path.join(PROJ,N+'.kicad_pcb')
WARSTWY=','.join(sorted((m+'.Cu' for m in MIEDZ),key=lambda m:(m[0]!='F',m[0]=='B',m)))+',F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
def cli(*a):
    r=subprocess.run([CLI,'pcb','export',*a],capture_output=True,text=True,encoding='utf-8',errors='replace')
    if r.returncode: sys.exit('kicad-cli '+' '.join(a)+'\n'+r.stdout[-800:]+r.stderr[-800:])
    return r.stdout+r.stderr
shutil.rmtree(ROB,ignore_errors=True); os.makedirs(ROB); os.makedirs(WY,exist_ok=True)
tekst=open(PLY,encoding='utf-8',newline='').read(); skrot=hashlib.sha256(tekst.replace('\r\n','\n').encode()).hexdigest()
kop=os.path.join(ROB,N+'.kicad_pcb'); shutil.copy(PLY,kop); shutil.copy(os.path.join(PROJ,N+'.kicad_dru'),ROB)
# --- obsadzenie wariantów z BOM
WAR='ABC' if ECU else 'H'; nieob=set(); czesc={}; OB={w:set() for w in WAR}; rozne={w:{} for w in WAR}                # H = jedyny wariant HMI
with open(os.path.join(REPO,'schemat','wynik',PLYTA+'-BOM.csv'),encoding='utf-8',newline='') as f:
    for r in list(csv.reader(f,delimiter=';'))[1:]:
        if not ECU:
            for q in (r[5].split() if r and r[0].isdigit() else ()): OB['H'].add(q); rozne['H'][q]=(r[1],r[2],r[3])
            continue
        if not r or not r[0].isdigit():
            if len(r)>7 and r[4]=='0': nieob.add(r[7])
            continue
        for w in 'ABC':
            m=re.search(rf'(?:wariantowe: |; ){w}: ([^;]*)',r[12]); ref=set(r[7].split()) if not m else set(m[1].split(','))-{'—'}
            for q in ref: OB[w].add(q); rozne[w][q]=(r[1],r[2],r[3])
b=pcbnew.LoadBoard(kop); FP={f.GetReference():f for f in b.GetFootprints()}; war={}                      # NT3101 = zwora z miedzi, bez części
for r,f in FP.items():
    p=f.GetFieldText('Warianty') if f.HasField('Warianty') else ''
    if not ECU:
        if f.HasField('MPN'): war[r]='H' if r in rozne['H'] and rozne['H'][r][1]==f.GetFieldText('MPN') else '?'+f.GetFieldText('MPN')
    elif p and r!='NT3101': war[r]={'A B C':'ABC','tylko A':'A','tylko B/C':'BC','opcja - puste':''}[p]
zle=[r for r in war if ''.join(w for w in WAR if r in OB[w])!=war[r]]+[r for w in WAR for r in OB[w] if r not in (FP if ECU else war) and not r.endswith('-OGNIWO')]
if zle: sys.exit(f'obsadzenie: BOM i płytka się różnią: {sorted(set(zle))[:20]}')
assert not ECU or OB['B']==OB['C'],'B i C mają różne obsadzenie — rysunki BC nie wystarczą'
# --- kopie: rysunki A i BC (oznaczenia z sitodruku przeniesione na warstwę montażową; HMI ma je tam od razu), kartka pionowa, i model 3D
for f in b.GetFootprints() if ECU else ():
    r=f.Reference(); l=r.GetLayer()
    if l in (pcbnew.F_SilkS,pcbnew.B_SilkS): r.SetLayer(pcbnew.F_Fab if l==pcbnew.F_SilkS else pcbnew.B_Fab)
def kopia(nazwa,w):
    for r,f in FP.items(): f.SetDNP(r in war and w not in war[r])
    p=os.path.join(ROB,nazwa+'.kicad_pcb'); pcbnew.SaveBoard(p,b); q=open(p,encoding='utf-8').read(); assert q.count('(paper "A4")')==1; open(p,'w',encoding='utf-8',newline='\n').write(q.replace('(paper "A4")','(paper "A4" portrait)')); return p
KP={'A':kopia('A','A'),'BC':kopia('BC','B')} if ECU else {'HMI':kopia('HMI','H')}
t3=re.sub(r'\(model "?\$\{KICAD\d+_3DMODEL_DIR\}/([^"\n]+?)\.(?:wrl|step)"?(?=\s)',lambda m:f'(model "{M3D}/{m[1]}.step"',tekst).replace('${KIPRJMOD}/3d',PROJ.replace('\\','/')+'/3d'); p3=os.path.join(ROB,'model.kicad_pcb'); open(p3,'w',encoding='utf-8',newline='').write(t3)
g=os.path.join(ROB,'g')+'/'; os.makedirs(g); pos=os.path.join(ROB,'pos.csv'); st=os.path.join(WY,N+'.step')
Z=[('gerbers','-o',g,'--layers',WARSTWY,'--subtract-soldermask',kop),('drill','-o',g,'--excellon-separate-th',kop),('pos','-o',pos,'--format','csv','--units','mm','--side','both',kop),('step','-f','--subst-models','-o',st,p3)]
for k,p in KP.items():
    for s,l in ((('gora','F'),('spod','B')) if ECU else (('ekran','F'),('sciana','B'))): Z.append(('pdf','-o',os.path.join(WY,f'montaz-{k}-{s}.pdf'),'--layers',f'{l}.Fab,Edge.Cuts','--mode-single','--black-and-white','--cdnp','--scale','2',*(['--mirror'] if l=='B' else []),p))
if not ECU: Z+=[('pdf','-o',os.path.join(WY,f'wydruk-1do1-{s}.pdf'),'--layers',f'{l}.Mask,{l}.SilkS,Edge.Cuts','--mode-single','--black-and-white','--scale','1',*(['--mirror'] if l=='B' else []),KP['HMI']) for s,l in (('ekran','F'),('sciana','B'))]
with cf.ThreadPoolExecutor(4) as ex: wyn=list(ex.map(lambda a:cli(*a),Z))
brak=wyn[3].count('Could not add 3D model'); 
if brak: print(wyn[3][:1500])
t=open(st,encoding='utf-8',errors='replace').read(); assert REPO.replace('\\','/') not in t and os.path.expanduser('~') not in t,'ścieżka komputera w pliku STEP'
# --- paczka i listy montażowe
pl=sorted(q for q in glob.glob(g+'*') if not q.endswith('.gbrjob')); assert len(pl)==len(MIEDZ)+9,pl
with zipfile.ZipFile(os.path.join(WY,N+'-gerber.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for q in pl: z.write(q,os.path.basename(q))
P={r['Ref']:r for r in csv.DictReader(open(pos,encoding='utf-8',newline=''))}; kl=lambda r:(re.match(r'[A-Z]+',r)[0],int(re.search(r'\d+',r)[0]))
for w in WAR:
    n_={'H':'HMI'}.get(w,w); L=sorted((r for r in OB[w] if r in FP),key=lambda r:(P[r]['Side']!='top',kl(r)))
    with open(os.path.join(WY,f'montaz-{n_}.csv'),'w',encoding='utf-8-sig',newline='') as f:
        c=csv.writer(f,lineterminator='\n'); c.writerow(['Designator','Mid X','Mid Y','Layer','Rotation','Comment','Part Number','Manufacturer','Footprint','Opis'])
        for r in L: q=P[r]; m=rozne[w][r]; wart=q['Val'] if len({rozne[v][r] for v in war[r]})==1 else m[2]; c.writerow([r,f"{float(q['PosX']):.3f}",f"{float(q['PosY']):.3f}",'Top' if q['Side']=='top' else 'Bottom',f"{float(q['Rot'])%360:g}",wart,m[1],m[0],q['Package'],m[2]])
    print(f'wariant {n_}: obsadzonych {len(L)}, góra {sum(P[r]["Side"]=="top" for r in L)}, spód {sum(P[r]["Side"]!="top" for r in L)}')
open(os.path.join(WY,'zrodlo.txt'),'w',encoding='utf-8',newline='\n').write(f'sha256 {N}.kicad_pcb (końce wierszy LF): {skrot}\n')
print(f'nieobsadzone w żadnym wariancie: {sum(v=="" for v in war.values())}; modeli 3D bez pliku: {brak}'); print('\n'.join(f'{os.path.getsize(q)/1e6:7.2f} MB  {os.path.basename(q)}' for q in sorted(glob.glob(WY+'/*')) if os.path.isfile(q)))
