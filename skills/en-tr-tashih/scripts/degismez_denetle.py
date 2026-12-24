#!/usr/bin/env python3
"""Düzeltmeden önceki ve sonraki Türkçe metinde değişmemesi gerekenleri karşılaştırır.

Bakılanlar: sayılar, web adresleri ve DOI'ler, tırnak içleri, görünmez karakterler.
Özel adlara bakmaz. Fark hata demek değildir: onaylanmış bir düzeltme olabilir.

Kullanım: python3 degismez_denetle.py eski.txt yeni.txt
Çıktı   : fark başına bir JSON satırı. Fark varsa çıkış kodu 1, yoksa 0.
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter

ADRES = re.compile(r"(?:https?://|www\.)[^\s<>”\"]+|\b10\.\d{4,9}/[^\s<>”\"]+", re.I)
SAYI = re.compile(r"\d+(?:[.,:/]\d+)*")
TIRNAK = re.compile(r"“([^”]*)”|«([^»]*)»|\"([^\"\n]*)\"")
KESME = str.maketrans({"’": "'", "‘": "'"})
# Bidi denetimleri, sıfır genişlikli karakterler, yumuşak tire, BOM
GORUNMEZ = re.compile("[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")


def ogeler(metin):
    adresler = [a.rstrip(".,;:)]") for a in ADRES.findall(metin)]
    kalan = ADRES.sub(" ", metin)
    return {
        "adres": Counter(adresler),
        "sayı": Counter(SAYI.findall(kalan)),
        "tırnak içi": Counter(
            " ".join(next(g for g in m.groups() if g is not None).translate(KESME).split())
            for m in TIRNAK.finditer(kalan)),
        "görünmez karakter": Counter(
            f"U+{ord(c):04X} {unicodedata.name(c, '')}".strip() for c in GORUNMEZ.findall(metin)),
    }


def karsilastir(eski, yeni):
    e, y = ogeler(eski), ogeler(yeni)
    farklar = []
    for tur in e:
        for durum, fark in (("kayboldu", e[tur] - y[tur]), ("eklendi", y[tur] - e[tur])):
            farklar += [{"tur": tur, "durum": durum, "deger": d, "adet": n}
                        for d, n in fark.items()]
    return farklar


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("eski")
    p.add_argument("yeni")
    a = p.parse_args()
    metinler = []
    for yol in (a.eski, a.yeni):
        with open(yol, encoding="utf-8-sig") as f:
            metinler.append(f.read())
    farklar = karsilastir(*metinler)
    for fark in farklar:
        print(json.dumps(fark, ensure_ascii=False))
    sys.exit(1 if farklar else 0)


if __name__ == "__main__":
    main()
