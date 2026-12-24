#!/usr/bin/env python3
"""İngilizce kaynak ile Türkçe çeviri arasında sayı, ay ve uzunluk farklarını listeler.

Sonuç bulgu değil adaydır, okumanın yerini tutmaz. Yazıyla yazılmış sayılar iki dilde de
tanınır (nineteenth century = 19. yüzyıl). "one", "first" ve "second" aranmaz: çoğu kez
sayı bildirmezler.

Girdi   : sekmeyle ayrılmış iki sütun (İngilizce <TAB> Türkçe), satır başına bir birim.
Kullanım: python3 sadakat_adaylari.py metin.tsv
Çıktı   : JSONL {"satir", "tur", "deger"}
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import json
import re
import statistics
import sys

EN_BIRLER = ("two three four five six seven eight nine ten eleven twelve thirteen fourteen "
             "fifteen sixteen seventeen eighteen nineteen").split()
EN_ONLAR = "twenty thirty forty fifty sixty seventy eighty ninety".split()
EN = {s: i for i, s in enumerate(EN_BIRLER, 2)} | {s: i * 10 for i, s in enumerate(EN_ONLAR, 2)}
EN |= {s + "th": n for s, n in EN.items()}
EN |= {s[:-1] + "ieth": n for s, n in EN.items() if s in EN_ONLAR}
EN |= {"third": 3, "fifth": 5, "eighth": 8, "ninth": 9, "twelfth": 12}
EN_ZAYIF = {"one": 1, "first": 1, "second": 2}
EN_CARPAN = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9,
             "hundredth": 100, "thousandth": 1000}

TR = {s: i for i, s in enumerate("bir iki üç dört beş altı yedi sekiz dokuz".split(), 1)}
TR |= {s: i * 10 for i, s in enumerate(
    "on yirmi otuz kırk elli altmış yetmiş seksen doksan".split(), 1)}
TR["dörd"] = 4
TR_CARPAN = {"yüz": 100, "bin": 1000, "milyon": 10**6, "milyar": 10**9}
SIRA = r"[iıuü]?nc[iıuü]\w*"
TR_EK = re.compile(rf"(?:{SIRA}|[sy]?[iıuüae](?:n\w*|yl[ae])?|[dt][ea]n?|l[ea]r\w*|[şs]?[ae]r)?")
ON_EK = re.compile(rf"(?:{SIRA}|ar)?")  # "ona", "onu", "onlar" sayı değildir

AYLAR = {"january": "ocak", "february": "şubat", "march": "mart", "april": "nisan",
         "may": "mayıs", "june": "haziran", "july": "temmuz", "august": "ağustos",
         "september": "eylül", "october": "ekim", "november": "kasım", "december": "aralık"}
AY_SIRA = list(AYLAR.values())
SOZCUK = re.compile(r"\d+(?:[.,]\d+)*|[^\W\d_]+")
ROMA = re.compile(r"\b(?=[IVX]{2})X{0,3}(?:IX|IV|V?I{0,3})\b")
ROMA_TR = re.compile(r"\b(?=[IVX])X{0,3}(?:IX|IV|V?I{0,3})\b(?=\.)|" + ROMA.pattern)


def tr_kucult(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def roma(s):
    d = [{"I": 1, "V": 5, "X": 10}[c] for c in s]
    return sum(-a if a < b else a for a, b in zip(d, d[1:] + [0]))


def rakam(s, dil):
    """'1,500' (en) ve '1.500' (tr) aynı sayıdır."""
    binlik, ondalik = (",", ".") if dil == "en" else (".", ",")
    if re.fullmatch(rf"\d{{1,3}}(?:\{binlik}\d{{3}})+(?:\{ondalik}\d+)?", s):
        s = s.replace(binlik, "")
    parca = s.replace(ondalik, ".")
    return [float(parca)] if re.fullmatch(r"\d+(?:\.\d+)?", parca) else [
        float(x) for x in re.findall(r"\d+", s)]


def tr_coz(s):
    for tablo, carpan in ((TR, False), (TR_CARPAN, True)):
        for kok in sorted(tablo, key=len, reverse=True):
            if s.startswith(kok) and (ON_EK if kok == "on" else TR_EK).fullmatch(s[len(kok):]):
                return tablo[kok], carpan
    return None


def en_coz(s):
    if s in EN_CARPAN:
        return EN_CARPAN[s], True
    deger = EN.get(s, EN_ZAYIF.get(s))
    return None if deger is None else (deger, False)


def sayilar(metin, dil):
    """[(değer, rakamla mı, zayıf mı)]"""
    metin = re.sub(r"\b(\d{1,2})(\d{2})[–-](\d{2})(?!\d)", r"\1\2 | \1\3", metin)  # 1914–18
    metin = re.sub(r"\b(\d{1,2}):(\d{2})\b", r"\1.\2", metin)  # saat
    sonuc = [(float(roma(m)), False, False)
             for m in (ROMA if dil == "en" else ROMA_TR).findall(metin)]
    kucuk = metin.lower() if dil == "en" else tr_kucult(metin)
    coz = en_coz if dil == "en" else tr_coz
    toplam, simdi, rakamla, sozler, son = 0, None, False, [], 0

    def bitir():
        nonlocal toplam, simdi, rakamla, sozler
        if simdi is not None or toplam:
            zayif = len(sozler) == 1 and sozler[0] in EN_ZAYIF
            sonuc.append((float(toplam + (simdi or 0)), rakamla, zayif))
        toplam, simdi, rakamla, sozler = 0, None, False, []

    for m in SOZCUK.finditer(kucuk):
        s, ara = m.group(0), kucuk[son:m.start()]
        son = m.end()
        if ara.strip(" -\u00a0\t"):
            bitir()  # noktalama sayıyı böler
        if s[0].isdigit():
            bitir()
            degerler = rakam(s, dil)
            sonuc += [(d, True, False) for d in degerler[:-1]]
            simdi, rakamla = degerler[-1], True
            continue
        if dil == "en" and s == "and" and simdi and simdi % 100 == 0 and not rakamla:
            continue
        c = coz(s)
        if c is None:
            bitir()
            continue
        deger, carpan = c
        if carpan and deger == 100 and rakamla:
            bitir()
        if carpan and deger >= 1000:
            toplam += (1 if simdi is None else simdi) * deger
            simdi = None
        elif carpan:
            if simdi is not None and simdi >= 100:
                bitir()
            simdi = (simdi or 1) * deger
        else:
            basamak = 10 if deger < 10 else 100
            if simdi is not None and (rakamla or simdi % basamak):
                bitir()
            simdi = (simdi or 0) + deger
        sozler.append(s)
    bitir()
    return sonuc


def aylar_en(metin):
    k = metin.lower()
    bulunan = {a for a in AYLAR if a not in ("may", "march") and re.search(rf"\b{a}\b", k)}
    for a in ("May", "March"):  # fiil olabilir: yalnız sayıya bitişikse ay say
        if re.search(rf"\d(?:st|nd|rd|th)?(?: of)? {a}\b|\b{a},? \d", metin):
            bulunan.add(a.lower())
    return {AYLAR[a] for a in bulunan}


def birim_denetle(en, tr):
    aday = []
    tarih = re.compile(r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b")
    tr_ay = {AY_SIRA[int(a) - 1] for _, a, _ in tarih.findall(tr) if 1 <= int(a) <= 12}
    tr = tarih.sub(r"\1 | \3", tr)
    e, t = sayilar(en, "en"), sayilar(tr, "tr")
    ed, td = {x[0] for x in e}, {x[0] for x in t}
    for deger in sorted({d for d, _, zayif in e if not zayif} - td):
        aday.append({"tur": "kaynaktaki sayı çeviride yok", "deger": f"{deger:.12g}"})
    for deger in sorted({d for d, rakamla, _ in t if rakamla} - ed):
        aday.append({"tur": "çevirideki sayı kaynakta yok", "deger": f"{deger:.12g}"})
    k = tr_kucult(tr)
    for ay in sorted(aylar_en(en)):
        if ay not in tr_ay and not re.search(rf"\b{ay}", k):
            aday.append({"tur": "kaynaktaki ay çeviride yok", "deger": ay})
    return aday


def uzunluk_adaylari(birimler):
    """Metnin kendi ortancasına göre çok kısa ya da çok uzun çeviriler."""
    oran = [(no, len(tr.split()) / len(en.split())) for no, en, tr in birimler
            if len(en.split()) >= 8]
    if len(oran) < 8:
        return []
    orta = statistics.median(o for _, o in oran)
    return [{"satir": no, "tur": "olası atlama" if o < orta else "olası ekleme",
             "deger": f"uzunluk oranı {o:.2f}, ortanca {orta:.2f}"}
            for no, o in oran if o < orta * 0.6 or o > orta * 1.7]


def denetle(birimler):
    aday = [{"satir": no, **a} for no, en, tr in birimler for a in birim_denetle(en, tr)]
    return sorted(aday + uzunluk_adaylari(birimler), key=lambda a: a["satir"])


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dosya")
    a = p.parse_args()
    birimler = []
    with open(a.dosya, encoding="utf-8-sig") as f:
        for no, satir in enumerate(f, 1):
            satir = satir.rstrip("\r\n")
            if not satir.strip():
                continue
            sutun = satir.split("\t")
            if len(sutun) != 2:
                sys.exit(f"{no}. satırda iki sütun bekleniyordu, {len(sutun)} bulundu")
            birimler.append((no, *sutun))
    for aday in denetle(birimler):
        print(json.dumps(aday, ensure_ascii=False))


if __name__ == "__main__":
    main()
