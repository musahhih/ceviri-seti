#!/usr/bin/env python3
"""Sözcükleri TDK Güncel Türkçe Sözlük'e sorar ve yanıtı tarihiyle kaydeder.

Kullanım: python3 sozluk_sor.py "iş birliği" dinî
          python3 sozluk_sor.py --dosya sozcukler.txt --kayit sozluk-kaydi.csv
Çıktı   : sözcük başına bir JSON satırı. “sonuc” alanı:
          VAR         sorulan biçim madde başıdır
          FARKLI      yanıt geldi ama madde başı başka yazılmış, “madde” alanına bak
          GONDERME    biçim sözlükte var ama sözlük başka bir madde başına gönderiyor
          YOK         sözlük bu biçimi bulamadı. Yanlış demek değildir: çekimli biçim de bulunmaz
          ERISILEMEDI yanıt alınamadı. YOK gibi yorumlanmaz
Kayıtta yanıtı bulunan sözcük yeniden sorulmaz. --tazele ile yeniden sorulur.

Bu adres TDK'nin belgelenmiş bir hizmeti değildir, değişebilir ya da kapanabilir. Betik kendini
tarayıcı gibi göstermez, sorgular arasında bekler, iki kez üst üste yanıt alamazsa durur.
Yalnız sorulan sözcükler gönderilir, metin gönderilmez. Yalnız standart kütüphane.
"""
import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ADRES = "https://sozluk.gov.tr/gts?ara="
ALANLAR = ["sozcuk", "sonuc", "madde", "tur", "koken", "anlam", "tarih", "kaynak"]
GONDERME = re.compile(r"^343\s+")  # sözlüğün ham verisinde “bakınız” işaretinin kodu
KAYNAK = "TDK Güncel Türkçe Sözlük"


def indir(sozcuk):
    istek = urllib.request.Request(ADRES + urllib.parse.quote(sozcuk),
                                   headers={"User-Agent": "tr-yazim-sozluk/0.7",
                                            "Accept": "application/json"})
    with urllib.request.urlopen(istek, timeout=20) as y:
        return json.loads(y.read().decode("utf-8"))


def yorumla(sozcuk, veri):
    """Sözlüğün yanıtını kayıt satırına çevirir. Tanınmayan yanıtta ValueError verir."""
    kayit = dict.fromkeys(ALANLAR, "") | {"sozcuk": sozcuk, "tarih": date.today().isoformat(),
                                          "kaynak": KAYNAK}
    if isinstance(veri, dict) and "error" in veri:
        return kayit | {"sonuc": "YOK"}
    if not (isinstance(veri, list) and veri and all(isinstance(m, dict) and m.get("madde")
                                                    for m in veri)):
        raise ValueError("beklenmeyen yanıt")
    turler, anlamlar = [], []
    for m in veri:
        ilk = (m.get("anlamlarListe") or [{}])[0]
        turler.append(", ".join(o.get("tam_adi", "") for o in ilk.get("ozelliklerListe") or []))
        anlamlar.append((ilk.get("anlam") or "").strip()[:100])
    maddeler = [m["madde"].strip() for m in veri]
    kendi = [a for ad, a in zip(maddeler, anlamlar) if ad == sozcuk]
    sonuc = "FARKLI" if not kendi else "GONDERME" if all(map(GONDERME.match, kendi)) else "VAR"
    anlamlar = [GONDERME.sub("bk. ", a) for a in anlamlar]
    return kayit | {
        "sonuc": sonuc,
        "madde": " | ".join(dict.fromkeys(maddeler)), "tur": " | ".join(filter(None, turler)),
        "koken": " | ".join(filter(None, (m.get("lisan") or "" for m in veri))),
        "anlam": " | ".join(filter(None, anlamlar))}


def kayit_oku(yol):
    if not yol or not Path(yol).exists():
        return {}
    with open(yol, encoding="utf-8-sig", newline="") as f:
        return {s["sozcuk"]: s for s in csv.DictReader(f)}


def sor(sozcukler, kayit, bekle=1.0, getir=indir):
    """Yanıtları sırayla verir. İki ardışık erişim hatasından sonra ağa çıkmaz."""
    hata = 0
    for s in dict.fromkeys(filter(None, map(str.strip, sozcukler))):
        if s in kayit:
            yield kayit[s]
            continue
        neden = "önceki iki sorgu yanıtsız kaldı, sorulmadı"
        if hata < 2:
            try:
                sonuc = yorumla(s, getir(s))
                hata = 0
                yield sonuc
                time.sleep(bekle)
                continue
            except (OSError, ValueError) as e:
                hata += 1
                neden = str(e)
        yield dict.fromkeys(ALANLAR, "") | {"sozcuk": s, "sonuc": "ERISILEMEDI", "anlam": neden,
                                            "tarih": date.today().isoformat(), "kaynak": KAYNAK}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("sozcukler", nargs="*")
    p.add_argument("--dosya", help="satır başına bir sözcük")
    p.add_argument("--kayit", help="yanıtların saklandığı CSV")
    p.add_argument("--tazele", action="store_true", help="kayıtta olanı da yeniden sor")
    p.add_argument("--bekle", type=float, default=1.0, help="sorgular arası saniye, en az 0,5")
    a = p.parse_args()
    liste = a.sozcukler + (Path(a.dosya).read_text(encoding="utf-8-sig").splitlines()
                           if a.dosya else [])
    if not liste:
        p.error("sözcük verilmedi")
    kayit = kayit_oku(a.kayit)
    eksik = False
    for k in sor(liste, {} if a.tazele else dict(kayit), max(a.bekle, 0.5)):
        print(json.dumps(k, ensure_ascii=False), flush=True)
        if k["sonuc"] == "ERISILEMEDI":
            eksik = True
        elif a.kayit and kayit.get(k["sozcuk"]) != k:
            kayit[k["sozcuk"]] = k
            with open(a.kayit, "w", encoding="utf-8", newline="") as f:
                yaz = csv.DictWriter(f, ALANLAR)
                yaz.writeheader()
                yaz.writerows(kayit.values())
    return 1 if eksik else 0


if __name__ == "__main__":
    sys.exit(main())
