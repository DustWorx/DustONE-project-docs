"""Ścieżki projektu płytki (względem repozytorium). Zmienna środowiskowa PLYTA=HMI: narzędzia ścieżek pracują na płytce HMI, bez niej na ECU."""
import os, sys
NARZ=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(NARZ)); PLYTA=os.environ.get('PLYTA','ECU'); PROJ=os.path.join(REPO,'pcb','DustONE-'+PLYTA); PLIK=PROJ+'/DustONE-'+PLYTA
TMP=os.path.join(NARZ,'.robocze'); os.makedirs(TMP,exist_ok=True)
TRASY=NARZ+('/trasy.txt' if PLYTA=='ECU' else '/hmi/trasy.txt'); ROZMIAR=(80,112) if PLYTA=='ECU' else (100,60); PLASZCZYZNY=(1,5) if PLYTA=='ECU' else (1,2); MIEDZ=('F','In1','In2','B','In3','In4') if PLYTA=='ECU' else ('F','In1','In2','B')   # wynik prowadzenia, pole siatki w mm, numery warstw z ciągłą masą; MIEDZ: warstwy w kolejności z dane.json
def reczna():
    """miedź rysowana ręcznie: miedz.py (ECU) albo hmi/miedz_hmi.py"""
    import importlib
    if PLYTA!='ECU' and NARZ+'/hmi' not in sys.path: sys.path.append(NARZ+'/hmi')
    return importlib.import_module('miedz' if PLYTA=='ECU' else 'miedz_hmi')
