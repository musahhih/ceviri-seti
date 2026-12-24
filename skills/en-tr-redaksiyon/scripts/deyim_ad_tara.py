#!/usr/bin/env python3
"""Harfî çevrilmiş deyimleri ve İngilizceden geri çevrilmiş yerleşik adları sorar.

Yalnız kaynakta deyim ya da ad VE çeviride onun harfî karşılığı birlikte varsa satır üretir.
Sonuç bulgu değil adaydır; metni değiştirmez.

Girdi   : sekmeyle ayrılmış iki sütun (İngilizce <TAB> Türkçe), satır başına bir birim.
Kullanım: python3 deyim_ad_tara.py metin.tsv [--baglam osmanli,islam | --baglam yok]
          "genel" adlar hep taranır. Varsayılan ek bağlam: osmanli.
Çıktı   : JSONL {"satir", "tur", "en", "tr", "karsilik", "not"}
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

TABLOLAR = Path(__file__).resolve().parent.parent / "references"
BAGLAMLAR = {"osmanli", "islam"}


def tr_kucult(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def tablo_oku(baglamlar=("osmanli",)):
    satirlar = []
    with open(TABLOLAR / "deyimler.csv", encoding="utf-8", newline="") as f:
        satirlar += [("deyim", s) for s in csv.DictReader(f) if s["durum"] == "sor"]
    with open(TABLOLAR / "yerlesik-adlar.csv", encoding="utf-8", newline="") as f:
        satirlar += [("ad", s) for s in csv.DictReader(f)
                     if s["baglam"] == "genel" or s["baglam"] in baglamlar]
    return [(tur, re.compile(rf"\b(?:{s['kaynak']})\b"), re.compile(rf"\b(?:{s['harfi']})"), s)
            for tur, s in satirlar]


def tara(en, tr, tablo):
    en_k, tr_k = en.lower().replace("’", "'"), tr_kucult(tr).replace("’", "'")
    adaylar = []
    for tur, kaynak, harfi, s in tablo:
        e, t = kaynak.search(en_k), harfi.search(tr_k)
        if e and t:
            adaylar.append({"tur": tur, "en": e.group(0), "tr": t.group(0),
                            "karsilik": s["karsilik"], "not": s["not"]})
    return adaylar


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dosya")
    p.add_argument("--baglam", default="osmanli", help="osmanli, islam ya da yok; virgülle ayrılır")
    a = p.parse_args()
    baglamlar = set() if a.baglam == "yok" else set(a.baglam.split(","))
    if baglamlar - BAGLAMLAR:
        p.error(f"bilinmeyen bağlam: {', '.join(sorted(baglamlar - BAGLAMLAR))}")
    tablo = tablo_oku(baglamlar)
    with open(a.dosya, encoding="utf-8-sig") as f:
        for no, satir in enumerate(f, 1):
            satir = satir.rstrip("\r\n")
            if not satir.strip():
                continue
            sutun = satir.split("\t")
            if len(sutun) != 2:
                sys.exit(f"{no}. satırda iki sütun bekleniyordu, {len(sutun)} bulundu")
            for aday in tara(*sutun, tablo):
                print(json.dumps({"satir": no, **aday}, ensure_ascii=False))


if __name__ == "__main__":
    main()
