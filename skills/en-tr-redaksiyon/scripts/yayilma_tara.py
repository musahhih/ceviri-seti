#!/usr/bin/env python3
"""Bütün kitaba yayılmış çeviri kalıplarını kaynaktaki karşılıklarıyla kıyaslar, ağır cümleleri listeler.

Kullanım: python3 yayilma_tara.py ceviri.docx --kaynak kaynak.txt [--ozet]
Girdi   : .txt ya da .docx. Hizalama gerekmez, iki dosya da kitabın aynı kısmını kapsamalıdır.
Çıktı   : satır başına bir JSON aday. “tur” alanı:
          yayilma  kalıp çeviride, kaynaktaki karşılıklarının toplamından belirgin biçimde çok
          kume     aynı kalıp birkaç paragraf içinde yineleniyor
          zincir   uzun cümlede üst üste binmiş -diği, -eceği, -mesi, -mek yapıları. “puan” ağırlığıdır
          edilgen  art arda edilgen yüklemle biten cümleler
          uzak     uzun cümlede okur tek yüklemi sona kadar bekliyor
Aday bulgu değildir. Her yer kaynakla okunur, toplu değiştirme yapılmaz.
Yalnız standart kütüphane, ağ erişimi yok. Dosyaları değiştirmez.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

# ad: (çevirideki biçimler, kaynakta doğrudan bu kalıbı isteyen sözler). İkincisi None ise
# kaynaktaki karşılık (as, by, on, -ly) sayılamayacak kadar geneldir, yalnız yığılmaya bakılır.
KALIPLAR = {
    "söz konusu": (r"söz konusu", r"in question|at issue|at stake|concerned|the said"),
    "ne var ki, bununla birlikte": (
        r"ne var ki|bununla birlikte|bununla beraber|yine de|gelgelelim",
        r"however|nevertheless|nonetheless|yet|even so|all the same|that said|still"),
    "dolayısıyla, bu nedenle": (
        r"dolayısıyla|bu nedenle|bu yüzden|bu sebeple|bundan dolayı|sonuç olarak",
        r"thus|therefore|hence|consequently|accordingly|as a result|for this reason|"
        r"that is why|which is why|and so"),
    "öte yandan": (r"öte yandan|diğer yandan|diğer taraftan",
                   r"on the other hand|on the other|by contrast|conversely|meanwhile"),
    "ayrıca, üstelik": (r"ayrıca|üstelik|bunun yanı sıra|bunun yanında|buna ek olarak",
                        r"also|moreover|furthermore|in addition|besides|as well"),
    "bakımından, açısından": (
        r"bakımından|açısından",
        r"in terms of|with regard to|with respect to|as regards|in respect of|"
        r"(?:point of view|perspective|standpoint|viewpoint)s?"),
    "bir tür, bir çeşit": (r"bir (?:tür|çeşit|nevi)", r"(?:kind|sort|type|form) of|something of"),
    "bir ölçüde, büyük ölçüde": (
        r"(?:bir|belli|belirli|büyük|önemli) ölçüde|bir dereceye kadar",
        r"to (?:some|a certain|a large|a great|a considerable) (?:extent|degree)|somewhat|partly|"
        r"largely|in part|in some measure|considerably|greatly|significantly|substantially"),
    "belirgin, kayda değer": (
        r"belirgin (?:bir )?(?:biçimde|şekilde|olarak)|kayda değer|dikkat çekici\w*",
        r"marked(?:ly)?|notabl[ey]|noteworthy|remarkabl[ey]|striking(?:ly)?|considerabl[ey]|"
        r"distinct(?:ly|ive|ively)|significant(?:ly)?"),
    "rol oynamak, yer tutmak": (
        r"rol(?:ü|ünü)? (?:oyna|üstlen)\w*|yer (?:tut|işgal et|edin)\w*",
        r"(?:play|occup|assum)\w* \w+ (?:\w+ )?(?:role|part|place|position)s?|roles?"),
    "bizzat, kendisi": (r"bizzat|\w+(?:ın|in|un|ün) kendisi\w*",
                        r"himself|herself|itself|themselves|in person|the very"),
    "ilişkin, dair, yönelik": (r"ilişkin|dair|yönelik", None),
    "bir biçimde, bir şekilde": (r"bir (?:biçimde|şekilde)", None),
    "tarafından": (r"tarafından", None),
    "olarak görülmek, nitelenmek": (
        r"olarak (?:gör|nitele|değerlendir|kabul|tanımla|betimle)\w*", None),
    "gerçekleştirmek, bulunmakta": (r"gerçekleştir\w*|teşkil et\w*|bulunmakta\w*", None),
}
EN_AZ = 10       # çeviride bundan az geçen kalıp yayılmış sayılmaz
KAT = 1.5        # çeviri sayısı, kaynaktaki karşılıkların toplamının en az bu katı
KUME_ADET, KUME_ARALIK = 5, 5  # bu kadar geçiş, bu kadar paragraf içinde
EDILGEN, UZAK = 3, 35
ZINCIR, ZINCIR_PUAN = 3, 7  # en az yapı ve en az puan: sözcük/10 + yapı + virgül/2

SOZCUK = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
CUMLE = re.compile(r"(?<=[.!?…])[”’\"')\]]*\d*\s+(?=[“‘\"'(\[]?[A-ZÇĞİÖŞÜÂÎÛ])|"
                   r"(?<=[^\W\d_]\.)\s+(?=\d{4}\D)|(?<=[)”]\.)\s+(?=\d{4}\D)")
AD_FIIL = re.compile(
    r"\w{2,}(?:[dt][ıiuü]ğ[ıiuü]\w*|[ae]c[ae]ğ[ıi]\w*|m[ae](?:s[ıi]|l[ae]r[ıi])\w*|m[ae]k(?:t[ae]n?|s[ıi]z[ıi]n)?)")
AD_FIIL_DEGIL = re.compile(r"(?:kelime|mahkeme|tema|sinema|deneme|makine|mesele|cümle|dram|"
                           r"program|gündem|görme|değme|elma|arma|firma|hurma|yazma)(?:s[ıi]|l[ae]r)|"
                           r"(?:ek|ye|e|par|ır|kay|bas|tok|çak)m[ae]k")
EDILGEN_EK = re.compile(
    r"\w{2,}(?:[ıiuü]l|[aeıiuü]n|l[ae]n)(?:[ıiuü]r|m[ae]z|[ıiuü]yor(?:du)?|m[ae]kt[ae]d[ıi]r|"
    r"m[ıiuü]şt[ıiuü]r?|d[ıiuü]|m[ıiuü]ş|m[ae]l[ıi](?:d[ıi]r)?|[ae]bilir|[ae]c[ae]kt[ıi]r)")
EDILGEN_DEGIL = re.compile(
    r"(?:düşün|kullan|kazan|inan|dayan|davran|öğren|görün|uzan|kaçın|savun|bulun|benimsen|tanın|"
    r"katlan|yararlan|dokun|sakın|edin|özen|güven|yan|dön|sun|dinlen|hoşlan|evlen|uyan|in|don|ol)"
    r"(?:[ıiuü]r|m[ae]z|[ıiuü]yor|m[ae]k|m[ıiuü]ş|d[ıiuü]|m[ae]l|[ae]b|[ae]c)")
# Cümle içinde tamamlanan yargı: çekimli yüklem ve ardından bir ayırıcı ya da bağlaç
YUKLEM = re.compile(
    r"\w{2,}(?:[ıiuü]yor(?:du|l[ae]r)?|m[ae]kt[ae](?:d[ıi]r|yd[ıi])|m[ıiuü]şt[ıiuü]r?|m[ae]z(?:d[ıi])?|"
    r"[dt][ıiuü](?:r|l[ae]r)?|[ıiuüae]r(?:d[ıi])?|değil\w*|var|yok)"
    r"[”’\"')\]]*\d*(?:[,;:–—]| (?:ve|ama|ancak|fakat|oysa|çünkü)\b)")


def kucult(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def say(desen, metin):
    return len(re.findall(rf"(?<!\w)(?:{desen})(?!\w)", metin, re.I))


def yayilma(paragraflar, kaynak):
    """paragraflar: (yer, metin) listesi. kaynak: tek parça metin ya da None."""
    kucuk = [(yer, kucult(m)) for yer, m in paragraflar]
    for ad, (tr, en) in KALIPLAR.items():
        desen = re.compile(rf"(?<!\w)(?:{tr})(?!\w)")
        gecis = [(i, yer) for i, (yer, m) in enumerate(kucuk) for _ in desen.findall(m)]
        if len(gecis) >= EN_AZ:
            karsilik = say(en, kaynak) if kaynak and en else None
            yield {"tur": "yayilma", "kalip": ad, "ceviri": len(gecis), "kaynak": karsilik,
                   "aday": karsilik is not None and len(gecis) >= KAT * karsilik,
                   "yer": [y for _, y in gecis]}
        bas = 0
        while bas + KUME_ADET <= len(gecis):
            son = bas
            while son + 1 < len(gecis) and gecis[son + 1][0] - gecis[bas][0] < KUME_ARALIK:
                son += 1
            if son - bas + 1 >= KUME_ADET:
                yield {"tur": "kume", "kalip": ad, "adet": son - bas + 1,
                       "yer": list(dict.fromkeys(y for _, y in gecis[bas:son + 1]))}
                bas = son + 1
            else:
                bas += 1


def cumle_adaylari(paragraflar):
    for yer, metin in paragraflar:
        dizi = []

        def kapat():
            if len(dizi) >= EDILGEN:
                yield {"tur": "edilgen", "yer": yer, "adet": len(dizi), "yuklemler": list(dizi)}
            dizi.clear()
        for c in CUMLE.split(metin):
            s = [kucult(x) for x in SOZCUK.findall(c)]
            if len(s) < 2:
                continue
            zincir = [x for x in s if AD_FIIL.fullmatch(x) and not AD_FIIL_DEGIL.match(x)]
            puan = len(s) / 10 + len(zincir) + c.count(",") / 2
            if len(zincir) >= ZINCIR and puan >= ZINCIR_PUAN:
                yield {"tur": "zincir", "yer": yer, "adet": len(zincir), "puan": round(puan, 1),
                       "cumle": c.strip()}
            elif len(s) >= UZAK and not YUKLEM.search(kucult(c)):
                yield {"tur": "uzak", "yer": yer, "adet": len(s), "cumle": c.strip()}
            if EDILGEN_EK.fullmatch(s[-1]) and not EDILGEN_DEGIL.match(s[-1]):
                dizi.append(s[-1])
            else:
                yield from kapat()
        yield from kapat()


def oku(yol):
    """(yer, paragraf) listesi. Word dosyasında dipnot ve sonnotlar da okunur."""
    if not yol.lower().endswith(".docx"):
        with open(yol, encoding="utf-8-sig") as f:
            return [(str(i), s.rstrip("\n")) for i, s in enumerate(f, 1) if s.strip()]
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    sonuc = []
    with zipfile.ZipFile(yol) as z:
        for ad, on in (("document", ""), ("footnotes", "dipnot "), ("endnotes", "sonnot ")):
            if f"word/{ad}.xml" not in z.namelist():
                continue
            for i, p in enumerate(ET.fromstring(z.read(f"word/{ad}.xml")).iter(w + "p"), 1):
                metin = "".join(o.text or "" if o.tag == w + "t" else " "
                                for o in p.iter() if o.tag in (w + "t", w + "tab", w + "br"))
                if metin.strip():
                    sonuc.append((f"{on}{i}", metin))
    return sonuc


def duzle(paragraflar):
    """Kaynağı tek metne çevirir. PDF'ten gelen satır sonu tirelerini kapatır."""
    metin = "\n".join(m for _, m in paragraflar)
    return re.sub(r"\s+", " ", re.sub(r"(?<=\w)-\n(?=[a-z])", "", metin))


def ozetle(adaylar):
    print("kalıp | çeviri | kaynak | aday")
    for a in adaylar:
        if a["tur"] == "yayilma":
            kaynak = "-" if a["kaynak"] is None else a["kaynak"]
            print(f"{a['kalip']} | {a['ceviri']} | {kaynak} | {'evet' if a['aday'] else ''}")
    sayim = Counter(a["tur"] for a in adaylar)
    print(", ".join(f"{t}: {sayim[t]}" for t in ("kume", "zincir", "edilgen", "uzak")))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("ceviri")
    p.add_argument("--kaynak", help="kaynağın aynı kısmı, .txt ya da .docx")
    p.add_argument("--ozet", action="store_true", help="yalnız sayım tablosu")
    a = p.parse_args()
    paragraflar = oku(a.ceviri)
    kaynak = duzle(oku(a.kaynak)) if a.kaynak else None
    if not kaynak:
        print("uyarı: kaynak verilmedi, kalıplar kıyaslanmadı", file=sys.stderr)
    govde = [(yer, m) for yer, m in paragraflar if yer.isdigit()]  # künyeli notlar cümle sayılmaz
    adaylar = list(yayilma(paragraflar, kaynak)) + list(cumle_adaylari(govde))
    if a.ozet:
        ozetle(adaylar)
        return
    for x in adaylar:
        if x["tur"] != "yayilma" or x["aday"] or not kaynak:
            print(json.dumps(x, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
