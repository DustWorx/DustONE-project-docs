"""Ścieżki projektu płytki ECU (względem repozytorium)."""
import os
NARZ=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(NARZ)); PROJ=os.path.join(REPO,'pcb','DustONE-ECU')
TMP=os.path.join(NARZ,'.robocze'); os.makedirs(TMP,exist_ok=True)
