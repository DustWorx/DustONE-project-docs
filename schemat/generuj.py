#!/usr/bin/env python3
"""Generuje PDF arkuszy, netlistę CSV i uruchamia kontrolę. Uruchomienie: python3 schemat/generuj.py"""
import os, sys
from matplotlib.backends.backend_pdf import PdfPages
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU); sys.path.insert(0, os.path.join(TU, 'ecu')); sys.path.insert(0, os.path.join(TU, 'lib'))
import arkusz_1_1_wejscie, arkusz_1_2_pmic, arkusz_1_3_podtrzymanie, arkusz_2_1_mcu_zasilanie, arkusz_2_2_mcu_piny, arkusz_3_1_cdi, arkusz_3_2_bramka, arkusz_3_3_pomiary_wn, arkusz_3_4_tci, arkusz_3_5_tci_moc, arkusz_4_1_vr, arkusz_4_2_analogowe, arkusz_4_3_cyfrowe, arkusz_4_4_pomiary, arkusz_5_1_profet, arkusz_5_2_rozrusznik, arkusz_5_3_lampa, arkusz_5_4_hmi_zasilanie, arkusz_5_5_wtrysk, arkusz_6_1_can, arkusz_6_2_usb, arkusz_7_1_pamiec_czujniki, arkusz_8_1_zlacze, arkusz_9_1_diody

ARKUSZE = [arkusz_1_1_wejscie, arkusz_1_2_pmic, arkusz_1_3_podtrzymanie, arkusz_2_1_mcu_zasilanie, arkusz_2_2_mcu_piny, arkusz_3_1_cdi, arkusz_3_2_bramka, arkusz_3_3_pomiary_wn, arkusz_3_4_tci, arkusz_3_5_tci_moc, arkusz_4_1_vr, arkusz_4_2_analogowe, arkusz_4_3_cyfrowe, arkusz_4_4_pomiary, arkusz_5_1_profet, arkusz_5_2_rozrusznik, arkusz_5_3_lampa, arkusz_5_4_hmi_zasilanie, arkusz_5_5_wtrysk, arkusz_6_1_can, arkusz_6_2_usb, arkusz_7_1_pamiec_czujniki, arkusz_8_1_zlacze, arkusz_9_1_diody]

WYDANIE = max(m.DATA for m in ARKUSZE)      # wydanie = data najnowszego arkusza

def main():
    out = os.path.join(TU, 'wynik'); os.makedirs(out, exist_ok=True)
    from arkusz import strona_spisu
    import arkusz
    sys.path.insert(0, os.path.join(TU, 'dane'))
    import bom
    arkusz.NUMER_BOM = bom.numer_na_arkusz
    gotowe = [m.rysuj() for m in ARKUSZE]
    with PdfPages(os.path.join(out, 'ECU-schemat.pdf')) as pdf:
        strona_spisu(pdf, gotowe, WYDANIE)
        for a in gotowe:
            a.zapisz(pdf)
    import csv
    with open(os.path.join(out, 'ECU-netlista.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter=';', lineterminator='\n'); w.writerow(['arkusz', 'siec', 'element', 'pin'])
        for a in gotowe:
            for s, r, p in a.netlista():
                w.writerow([a.nr, s, r, p])
    from kontrola_schematu import kontroluj
    bledy, otwarte = kontroluj(gotowe)
    print(f'Arkusze: {len(gotowe)}, elementy: {sum(len(a.elementy) for a in gotowe)}, '
          f'połączenia: {sum(len(a.piny) for a in gotowe)}')
    print('Pojemność na szynach PMIC: ' + ', '.join(f'{s} {c*1e6:.2f} µF' for s, c in sorted(kontroluj.pojemnosci.items())))
    for s, c in sorted(getattr(kontroluj, 'opcje', {}).items()):
        print(f'  opcja montażu na {s}: +{c*1e6:.2f} µF nieobsadzone → {(kontroluj.pojemnosci.get(s, 0) + c)*1e6:.2f} µF po obsadzeniu')
    print(f'Pozycje otwarte (⚠): {len(otwarte)}')
    for o in otwarte:
        print('  ⚠ ' + o)
    for b in bledy:
        print('  ✗ ' + b)
    print('Kontrola schematu: OK' if not bledy else f'Kontrola schematu: {len(bledy)} błędów')
    return 0 if not bledy else 1

if __name__ == '__main__':
    sys.exit(main())
