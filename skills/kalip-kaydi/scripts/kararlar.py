#!/usr/bin/env python3
"""Öneriler için verilen kabul ve ret kararlarını kaydeder, özetler ve kalıp adayı çıkarır.

Kayıt dosyası metinden cümle içerir, kullanıcının bilgisayarında kalmalıdır.
"paylas" çıktısında cümle yoktur: yalnız kalıp kimlikleri ve sayılar bulunur.

Kullanım:
  python3 kararlar.py ekle   kararlar.csv yeni.jsonl    kararları dosyanın sonuna ekler
  python3 kararlar.py ozet   kararlar.csv [--en-az 3]   kalıpları, adayları, sık reddedilenleri yazar
  python3 kararlar.py paylas kararlar.csv               paylaşılabilir sayıları yazar

yeni.jsonl satırı: {"kaynak", "mevcut", "oneri", "karar", "son"?, "kalip"?, "neden"?, "tarih"?}
  karar: kabul, ret ya da degisti (kullanıcı kendi biçimini yazdı; "son" zorunlu)
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import csv
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ALANLAR = ["tarih", "kaynak", "mevcut", "oneri", "son", "karar", "kalip", "neden"]
TR_DOLGU = set("için bir olarak daha gibi kadar ile olan çok ise ama".split())
KARARLAR = {"kabul", "ret", "degisti"}
EN_DOLGU = set(
    "the a an and or but of to in on at by for from with as is are was were be been being has have "
    "had do does did it its he she they his her their him them this that these those who which what "
    "not no so than then there into over about out up more most some any all would could should will "
    "can may might must one own such only just even also when while where how if i you we our your my "
    "s t".split())


def tr_kucult(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def oku(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f))
    for no, s in enumerate(satirlar, 2):
        if s.get("karar") not in KARARLAR:
            sys.exit(f"{no}. satır: karar kabul, ret ya da degisti olmalı: {s.get('karar')!r}")
    return satirlar


def ekle(yol, girdi):
    yeni = []
    with open(girdi, encoding="utf-8-sig") as f:
        for no, satir in enumerate(f, 1):
            if not satir.strip():
                continue
            k = json.loads(satir)
            eksik = [a for a in ("kaynak", "mevcut", "oneri", "karar") if not k.get(a)]
            if eksik or k["karar"] not in KARARLAR or set(k) - set(ALANLAR):
                sys.exit(f"{no}. satır geçersiz, hiçbir şey yazılmadı: eksik {eksik}, "
                         f"karar {k.get('karar')!r}, fazla {sorted(set(k) - set(ALANLAR))}")
            if k["karar"] == "degisti" and not k.get("son"):
                sys.exit(f"{no}. satır: degisti kararında son zorunlu, hiçbir şey yazılmadı")
            k.setdefault("son", k["oneri"] if k["karar"] == "kabul" else k["mevcut"])
            k.setdefault("tarih", datetime.date.today().isoformat())
            yeni.append({a: k.get(a, "") for a in ALANLAR})
    var = Path(yol).exists() and Path(yol).stat().st_size > 0
    if var:
        oku(yol)  # bozuk dosyaya ekleme yapma
    with open(yol, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ALANLAR)
        if not var:
            w.writeheader()
        w.writerows(yeni)
    return len(yeni)


def en_kok(s):
    s = re.sub(r"(?:ly|ing|ed|es|s)$", "", s) if len(s) > 5 else s
    return s[:7]


def tr_kok(s):
    return s if len(s) <= 5 else s[:max(5, min(7, len(s) - 3))]


def sozcukler(metin, kok, dolgu=frozenset()):
    """{kök: metindeki biçim}"""
    return {kok(s): s for s in re.findall(r"[^\W\d_]{3,}", metin) if s not in dolgu}


def kalip_sayimi(kararlar):
    sayim = defaultdict(Counter)
    for k in kararlar:
        if k["kalip"]:
            sayim[k["kalip"]]["ret" if k["karar"] == "ret" else "kabul"] += 1
    return sayim


def adaylar(kararlar, en_az):
    """Kalıbı belirtilmemiş kararlarda birlikte yinelenen EN sözcük + çıkarılan TR sözcük."""
    ciftler, tekler, bicim = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    for k in kararlar:
        if k["kalip"]:
            continue
        yon = "ret" if k["karar"] == "ret" else "kabul"
        yeni = sozcukler(tr_kucult(k["oneri"] if yon == "ret" else k["son"]), tr_kok)
        cikan = {r: b for r, b in sozcukler(tr_kucult(k["mevcut"]), tr_kok, TR_DOLGU).items()
                 if r not in yeni}
        en = sozcukler(k["kaynak"].lower(), en_kok, EN_DOLGU)
        for t, tb in cikan.items():
            tekler[t][yon] += 1
            bicim[t][tb] += 1
            for e, eb in en.items():
                ciftler[e, t][yon] += 1
                bicim[e, t][eb] += 1
    aday = [{"en": [b for b, _ in bicim[e, t].most_common(3)],
             "tr": [b for b, _ in bicim[t].most_common(3)], "kabul": n["kabul"], "ret": n["ret"]}
            for (e, t), n in ciftler.items()
            if n["kabul"] >= en_az and n["kabul"] >= 0.7 * sum(n.values())]
    sus = [{"tr": [b for b, _ in bicim[t].most_common(3)], "kabul": n["kabul"], "ret": n["ret"]}
           for t, n in tekler.items()
           if sum(n.values()) >= en_az and n["ret"] >= 0.6 * sum(n.values())]
    return sorted(aday, key=lambda a: -a["kabul"]), sorted(sus, key=lambda a: -a["ret"])


def ozet(kararlar, en_az):
    print(json.dumps({"karar": len(kararlar), **Counter(k["karar"] for k in kararlar)},
                     ensure_ascii=False))
    for kimlik, n in sorted(kalip_sayimi(kararlar).items()):
        toplam = n["kabul"] + n["ret"]
        cikti = {"tur": "kalıp", "kalip": kimlik, "kabul": n["kabul"], "ret": n["ret"]}
        if toplam >= 5 and n["ret"] >= 0.6 * toplam:
            cikti["oneri"] = "kişisel katmanda kapatmayı sor"
        print(json.dumps(cikti, ensure_ascii=False))
    aday, sus = adaylar(kararlar, en_az)
    for a in aday:
        print(json.dumps({"tur": "kalıp adayı", **a}, ensure_ascii=False))
    for a in sus:
        print(json.dumps({"tur": "sık reddedilen", **a}, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    alt = p.add_subparsers(dest="komut", required=True)
    e = alt.add_parser("ekle")
    e.add_argument("dosya")
    e.add_argument("yeni")
    o = alt.add_parser("ozet")
    o.add_argument("dosya")
    o.add_argument("--en-az", type=int, default=3, help="aday için en az yineleme")
    alt.add_parser("paylas").add_argument("dosya")
    a = p.parse_args()
    if a.komut == "ekle":
        print(f"{ekle(a.dosya, a.yeni)} karar eklendi")
    elif a.komut == "ozet":
        ozet(oku(a.dosya), a.en_az)
    else:
        for kimlik, n in sorted(kalip_sayimi(oku(a.dosya)).items()):
            print(json.dumps({"kalip": kimlik, "kabul": n["kabul"], "ret": n["ret"]},
                             ensure_ascii=False))


if __name__ == "__main__":
    main()
