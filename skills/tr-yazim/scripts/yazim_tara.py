#!/usr/bin/env python3
"""Türkçe metinde sözlüğe sorulması gereken sözcükleri çıkarır. Karar vermez, metni değiştirmez.

Kullanım: python3 yazim_tara.py ceviri.txt [--sozcukler]
          python3 yazim_tara.py ceviri.docx
Çıktı   : aday başına bir JSON satırı. “sor” alanı sözlüğe sorulacak biçimlerdir.
          --sozcukler yalnız bu biçimleri yazar, sozluk_sor.py --dosya ile kullanılır.
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

SOZCUK = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
KORUNAN = re.compile(r"(?:https?://|www\.)\S+|\S+@\S+\.\w+", re.I)
# Yanlış bölünmüş sözcükten artakalan ekler: “doğası nın”
EK = re.compile(r"[dt][ae]n|l[ae]r\w*|[ns][ıiuü]n?|n[ıiuü]n|[dt][ıiuü]r|[dt][ıiuü]ğ\w*|y?[dm][ıiuü]\w?")
DUZ = str.maketrans("âîû", "aiu")
# Bitişik yazılınca her yerde yanlış olanlar. Ek alabilirler.
AYRI = {"herşey": "her şey", "birşey": "bir şey", "hiçbirşey": "hiçbir şey", "herzaman": "her zaman",
        "hergün": "her gün", "heryer": "her yer", "birdaha": "bir daha", "yada": "ya da",
        "varmı": "var mı", "yokmu": "yok mu", "değilmi": "değil mi", "pekçok": "pek çok"}
# İkinci ögesi yüzünden bitişik mi ayrı mı olduğu sözcükten sözcüğe değişenler
OGE = re.compile(r"^([^\W\d_]{3,})(dışı|içi|üstü|altı|arası|ötesi|birliği|bilimi)$")
SIK = {"herkez": "herkes", "yanlız": "yalnız", "yalnış": "yanlış", "orjinal": "orijinal",
       "süpriz": "sürpriz", "klavuz": "kılavuz", "tesbit": "tespit", "makina": "makine",
       "laboratuar": "laboratuvar", "şöför": "şoför", "muhattap": "muhatap", "egsoz": "egzoz",
       "insiyatif": "inisiyatif", "entellektüel": "entelektüel", 
       "unvan": "ünvan", "kollektif": "kolektif", "proğram": "program", "sarmısak": "sarımsak"}


def kucult(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def govde_bul(sozcuk, tablo):
    """Tablodaki en uzun başlangıç. Kısa gövdede rastlantı çok olduğu için en az beş harf."""
    adaylar = [g for g in tablo if sozcuk == g or (len(g) >= 5 and sozcuk.startswith(g))]
    return max(adaylar, key=len, default=None)


def tara(paragraflar):
    """paragraflar: (yer, metin) listesi."""
    sayim, yerler, ikililer = Counter(), {}, Counter()
    for yer, metin in paragraflar:
        sozcukler = []
        for m in SOZCUK.finditer(KORUNAN.sub(" ", metin)):
            ham = re.split("['’]", m.group())[0]
            ozel = ham[:1].isupper() and not re.search(r"(?:^|[.!?…:]\s*[“\"]?)$", metin[:m.start()])
            s = kucult(ham)
            sozcukler.append(s)
            if ozel:
                continue  # özel adın yazımı sözlükten değil, ad otoritesinden sorulur
            sayim[s] += 1
            yerler.setdefault(s, []).append(yer)
        ikililer.update(zip(sozcukler, sozcukler[1:]))

    def aday(kod, bulunan, sor, soru):
        return {"kod": kod, "bulunan": bulunan, "yer": [y for b in bulunan
                for y in yerler.get(b, [])][:3], "sor": sor, "soru": soru}

    ciftler = {a + b: (f"{a} {b}", n) for (a, b), n in ikililer.items()
               if len(a) >= 2 and a not in ("de", "da", "ne", "ki", "bu") and len(b) >= 3
               and not EK.fullmatch(b)}
    gruplar = {}
    for s in sorted(sayim):
        duz = s.translate(DUZ)
        if duz != s and sayim[duz]:
            yield aday("sapka-ikili", {s: sayim[s], duz: sayim[duz]}, [s, duz],
                       "İkisi aynı sözcük mü? “dini” hem dinî hem din+i olabilir, geçişleri ayrı oku.")
        if ciftler.get(s):
            yield aday("bitisik-ikili", {s: sayim[s], ciftler[s][0]: ciftler[s][1]},
                       [s, ciftler[s][0]], "Metinde iki biçim de var. Hangisi madde başı?")
        elif m := OGE.match(s):
            yield aday("birlesik", {s: sayim[s]}, [s, f"{m.group(1)} {m.group(2)}"],
                       "Bitişik mi, ayrı mı? Benzer sözcüğe bakarak karar verme.")
        if (g := govde_bul(s, AYRI)) and not re.match(r"varmış|yokmuş", s):
            yield aday("ayri-yazilir", {s: sayim[s]}, [AYRI[g]], "Ayrı yazılması gerekmez mi?")
        if g := govde_bul(s, SIK):
            gruplar.setdefault(g, {})[s] = sayim[s]
    for g, bulunan in gruplar.items():
        yield aday("sik-yanlis", bulunan, [g, SIK[g]], "Hangi biçim madde başı?")


def oku(yol):
    if not yol.lower().endswith(".docx"):
        with open(yol, encoding="utf-8-sig") as f:
            return [(str(i), s.rstrip("\n")) for i, s in enumerate(f, 1) if s.strip()]
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    sonuc = []
    with zipfile.ZipFile(yol) as z:
        for ad, on in (("document", ""), ("footnotes", "dipnot "), ("endnotes", "sonnot ")):
            if f"word/{ad}.xml" in z.namelist():
                for i, p in enumerate(ET.fromstring(z.read(f"word/{ad}.xml")).iter(w + "p"), 1):
                    metin = "".join(o.text or "" if o.tag == w + "t" else " "
                                    for o in p.iter() if o.tag in (w + "t", w + "tab", w + "br"))
                    if metin.strip():
                        sonuc.append((f"{on}{i}", metin))
    return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dosya")
    p.add_argument("--sozcukler", action="store_true", help="yalnız sorulacak biçimleri yaz")
    a = p.parse_args()
    adaylar = list(tara(oku(a.dosya)))
    if a.sozcukler:
        print("\n".join(dict.fromkeys(s for x in adaylar for s in x["sor"])))
        return
    for x in adaylar:
        print(json.dumps(x, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
