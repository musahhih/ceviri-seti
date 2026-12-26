#!/usr/bin/env python3
"""Kaynak tetikli ipucu tarayıcısı (EN→TR).

Yalnız kaynakta tetikleyici söz VE çeviride şüpheli karşılık birlikte varsa
bir soru üretir. Sonuç bulgu değil adaydır; metni değiştirmez.

Girdi : sekmeyle ayrılmış iki sütun (İngilizce <TAB> Türkçe), satır başına bir birim.
Kullanım: python3 ipucu_tara.py metin.tsv [--en-cok 4] [--ek paket.jsonl ...] [--yalniz-onayli]
          --ek: alan paketi ya da kişisel kalıplar. Aynı id sonrakinin sözüyle geçer,
          {"id": "...", "durum": "emekli"} satırı o kalıbı kapatır.
Çıktı : JSONL {"satir", "id", "en", "tr", "soru"}
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import json
import re
import sys
from pathlib import Path

KATALOG = Path(__file__).resolve().parent.parent / "references" / "hata-kaliplari.jsonl"
ONCELIK = {"derece": 0, "anlam": 1, "deyim-ad": 2, "esdizim": 3, "bos-fiil": 4,
           "dizim": 5, "gonderim": 6}


def tr_kucult(metin):
    """Türkçe küçük harf: I→ı, İ→i. str.lower() bunu yanlış yapar."""
    return metin.replace("İ", "i").replace("I", "ı").lower()


def katalog_oku(yol=KATALOG):
    with open(yol, encoding="utf-8") as f:
        return [json.loads(s) for s in f if s.strip()]


def birlestir(*kataloglar):
    """Sonraki katalog öncekini ezer, emekli kalıplar düşer."""
    sonuc = {}
    for katalog in kataloglar:
        for k in katalog:
            sonuc[k["id"]] = {**sonuc.get(k["id"], {}), **k}
    return [k for k in sonuc.values() if k.get("durum") != "emekli"]


def tara(en, tr, katalog, en_cok=4):
    en_k, tr_k = en.lower(), tr_kucult(tr)
    adaylar = []
    for k in katalog:
        if not k["tetik_en"]:
            continue  # yapısal kalıp: yalnız okuyarak bulunur
        e = re.search(k["tetik_en"], en_k)
        t = re.search(k["supheli_tr"], tr_k)
        if not (e and t):
            continue
        if k["haric_tr"] and re.search(k["haric_tr"], tr_k):
            continue
        adaylar.append({"id": k["id"], "sinif": k["sinif"],
                        "kusur": k.get("kusur", "yanlis"), "en": e.group(0),
                        "tr": t.group(0), "soru": k["soru"]})
    adaylar.sort(key=lambda a: ONCELIK[a["sinif"]])
    return adaylar[:en_cok]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dosya")
    p.add_argument("--en-cok", type=int, default=4, help="birim başına en çok ipucu")
    p.add_argument("--ek", action="append", default=[], help="ek katalog, yinelenebilir")
    p.add_argument("--yalniz-onayli", action="store_true", help="aday kalıpları atla")
    a = p.parse_args()
    katalog = birlestir(katalog_oku(), *map(katalog_oku, a.ek))
    eksik = [k["id"] for k in katalog if "tetik_en" not in k]
    if eksik:
        sys.exit(f"ek katalogda alanları eksik kalıp: {', '.join(eksik)}")
    if a.yalniz_onayli:
        katalog = [k for k in katalog if k["durum"] == "onayli"]
    with open(a.dosya, encoding="utf-8-sig") as f:
        for no, satir in enumerate(f, 1):
            satir = satir.rstrip("\r\n")
            if not satir.strip():
                continue
            sutun = satir.split("\t")
            if len(sutun) != 2:
                sys.exit(f"{no}. satırda iki sütun bekleniyordu, {len(sutun)} bulundu")
            for ipucu in tara(sutun[0], sutun[1], katalog, a.en_cok):
                print(json.dumps({"satir": no, **ipucu}, ensure_ascii=False))


if __name__ == "__main__":
    main()
