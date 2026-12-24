#!/usr/bin/env python3
"""Dizini sıra, gönderme ve sayfa numarası bakımından denetler.

Dizin dosyası: satır başına bir madde, alt madde girintili.
  Değirmen, 12, 45-47
      su değirmeni, 46
  Fırın, bkz. Ekmek
  Kâtip, Ali, 30n
Kitap metni: sayfaları form feed (\\f) ile ayrılmış düz metin, örneğin pdftotext çıktısı.

Kullanım: python3 dizin_denetle.py dizin.txt [--kitap kitap.txt --fark 14]
  --fark  PDF sayfası eksi basılı sayfa
Çıktı   : ilk satırda sayım, sonra sorun başına bir JSON satırı. Sonuçlar adaydır.
Yalnız standart kütüphane, ağ erişimi yok. Dosyaları değiştirmez.
"""
import argparse
import json
import re
import unicodedata

ALFABE = {h: i for i, h in enumerate("0123456789abcçdefgğhıijklmnoöpqrsştuüvwxyz")}
SAYFA = re.compile(r"(\d+)(?:[-–](\d+))?n?(?:\d+)?$")
TAKI = re.compile(r"^(?:el|er|es|eş|et|ez|en|ed)-")
BKZ = re.compile(r"[,.;]?\s*\(?\b(ayrıca\s+)?bkz\.\s*([^)]+)\)?\s*$", re.I)


def kucult(m):
    """Türkçe küçük harf; â, é gibi işaretli harfleri sadeleştirir, ç ğ ı ö ş ü kalır."""
    sonuc = []
    for h in unicodedata.normalize("NFC", m.replace("İ", "i").replace("I", "ı").lower()):
        sonuc.append(h if h in ALFABE else unicodedata.normalize("NFD", h)[0])
    return "".join(sonuc)


def anahtar(madde):
    return [[ALFABE[h] for h in s if h in ALFABE]
            for s in re.split(r"[\s,/-]+", TAKI.sub("", kucult(madde))) if s]


def oku(satirlar):
    maddeler, ust = [], None
    for no, ham in enumerate(satirlar, 1):
        satir = ham.strip()
        if not satir or len(satir) == 1 or satir in ("0-9", "0–9"):
            continue  # boş satır ya da harf başlığı
        gonderme = BKZ.search(satir)
        if gonderme:
            satir = satir[:gonderme.start()]
        parca, sayfalar = [x.strip() for x in satir.split(",")], []
        while len(parca) > 1 and SAYFA.fullmatch(parca[-1]):
            sayfalar.insert(0, parca.pop())
        m = {"no": no, "ad": ", ".join(parca).rstrip(" :"), "sayfa": sayfalar,
             "bkz": [h.strip() for h in gonderme.group(2).split(";")] if gonderme else [],
             "yalniz_bkz": bool(gonderme) and not gonderme.group(1)}
        if ham[0].isspace() and ust:
            m["ust"] = ust
        else:
            m["ust"], ust = None, m["ad"]
        maddeler.append(m)
    return maddeler


def cift(sayfa):
    a, b = SAYFA.fullmatch(sayfa).groups()
    if b and len(b) < len(a):
        b = a[:len(a) - len(b)] + b  # 145-47
    return int(a), int(b or a)


def bicim_denetle(maddeler):
    sorun, onceki, adlar = [], {}, {kucult(m["ad"]) for m in maddeler if not m["ust"]}
    gorulen = set()
    for m in maddeler:
        def ekle(tur, **k):
            sorun.append({"satir": m["no"], "tur": tur, "madde": m["ad"], **k})
        if (m["ust"], kucult(m["ad"])) in gorulen:
            ekle("yinelenen madde")
        gorulen.add((m["ust"], kucult(m["ad"])))
        once = onceki.get(m["ust"])
        if once and anahtar(m["ad"]) < anahtar(once):
            ekle("sıra bozuk", onceki=once)
        onceki[m["ust"]] = m["ad"]
        ciftler = [cift(s) for s in m["sayfa"]]
        if any(b < a for a, b in ciftler):
            ekle("ters aralık", sayfa=m["sayfa"])
        if ciftler != sorted(ciftler) or len(set(m["sayfa"])) < len(m["sayfa"]):
            ekle("sayfalar sıralı değil ya da yineleniyor", sayfa=m["sayfa"])
        if m["yalniz_bkz"] and m["sayfa"]:
            ekle("hem sayfa hem “bkz.” var, “ayrıca bkz.” olabilir")
        for hedef in m["bkz"]:
            if kucult(hedef) not in adlar:
                ekle("göndermenin hedefi dizinde yok", hedef=hedef)
    return sorun


def govde(ad):
    """Aranacak kök: ilk virgüle kadarki en uzun sözcüğün başı (çekim ekleri için)."""
    sozcukler = re.findall(r"\w+", kucult(ad.split(",")[0]))
    s = max(sozcukler, key=len, default="")
    return s if len(s) <= 4 else s[:max(4, len(s) - 2)]


def sayfa_denetle(maddeler, sayfalar, fark):
    temiz = [kucult(re.sub(r"[-\u00ad]\s*\n\s*", "", s)) for s in sayfalar]
    sorun, toplam = [], 0

    def var(kokler, basili):
        i = basili + fark - 1
        return 0 <= i < len(temiz) and any(
            k and re.search(rf"\b{re.escape(k)}", temiz[i]) for k in kokler)

    for m in maddeler:
        kokler = [govde(m["ad"])] + ([govde(m["ust"])] if m["ust"] else [])
        for s in m["sayfa"]:
            for basili in sorted(set(cift(s))):
                toplam += 1
                if var(kokler, basili):
                    continue
                komsu = [k for k in (basili - 1, basili + 1) if var(kokler, k)]
                sorun.append({"satir": m["no"], "madde": m["ad"], "sayfa": basili,
                              "tur": "komşu sayfada bulundu" if komsu else "sayfada bulunamadı",
                              **({"komsu": komsu} if komsu else {})})
    return sorun, toplam


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dizin")
    p.add_argument("--kitap")
    p.add_argument("--fark", type=int, default=0)
    a = p.parse_args()
    with open(a.dizin, encoding="utf-8-sig") as f:
        maddeler = oku(f.read().splitlines())
    sorunlar, sayim = bicim_denetle(maddeler), {"madde": len(maddeler)}
    if a.kitap:
        with open(a.kitap, encoding="utf-8-sig") as f:
            ek, sayim["madde-sayfa çifti"] = sayfa_denetle(maddeler, f.read().split("\f"), a.fark)
        sorunlar += ek
    print(json.dumps(sayim, ensure_ascii=False))
    for s in sorunlar:
        print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
