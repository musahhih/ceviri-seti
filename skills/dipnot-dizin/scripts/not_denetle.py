#!/usr/bin/env python3
"""Word dosyasındaki dipnot ve sonnotları denetler, verilirse kaynakla karşılaştırır.

Eşleme, notlardaki sayılara (yıl, cilt, sayfa) göre yapılır; sonuç bulgu değil adaydır.
Kabul edilmemiş izlenen değişikliklerde eklenen metin sayılır, silinen metin sayılmaz.

Kullanım: python3 not_denetle.py ceviri.docx [--kaynak kaynak.docx]
Çıktı   : ilk satırda sayım, sonra sorun başına bir JSON satırı.
Yalnız standart kütüphane, ağ erişimi yok. Dosyaları değiştirmez.
"""
import argparse
import difflib
import json
import re
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def metin(oge):
    parca = []
    for e in oge.iter():
        if e.tag == W + "t":
            parca.append(e.text or "")
        elif e.tag in (W + "tab", W + "br", W + "p"):
            parca.append(" ")
    return " ".join("".join(parca).split())


def silinmis(kok):
    return {id(e) for d in kok.iter(W + "del") for e in d.iter()}


def notlar(yol):
    """{"footnote": [...], "endnote": [...]}: metindeki sırayla (no, metin); sorunlar ayrı."""
    sonuc, sorun = {}, []
    with zipfile.ZipFile(yol) as z:
        govde = ET.fromstring(z.read("word/document.xml"))
        silik = silinmis(govde)
        for tur, ad in (("footnote", "dipnot"), ("endnote", "sonnot")):
            dosya = f"word/{tur}s.xml"
            icerik = {}
            if dosya in z.namelist():
                for n in ET.fromstring(z.read(dosya)).iter(W + tur):
                    if n.get(W + "type") in (None, "normal"):
                        icerik[n.get(W + "id")] = metin(n)
            sira = [e.get(W + "id") for e in govde.iter(W + tur + "Reference")
                    if id(e) not in silik]
            silinen = {e.get(W + "id") for e in govde.iter(W + tur + "Reference")
                       if id(e) in silik}
            sonuc[ad] = [(no, icerik.get(i, "")) for no, i in enumerate(sira, 1)]
            sorun += [{"tur": f"boş {ad}", "no": no} for no, m in sonuc[ad] if not m]
            sorun += [{"tur": f"metinde göndermesi olmayan {ad}", "metin": m[:80]}
                      for i, m in icerik.items() if i not in sira and i not in silinen]
    return sonuc, sorun


def imza(m):
    return tuple(sorted(re.findall(r"\d+", m)))


def karsilastir(kaynak, ceviri, ad="not"):
    e = difflib.SequenceMatcher(None, [imza(m) for _, m in kaynak],
                                [imza(m) for _, m in ceviri], autojunk=False)
    fark = []
    for islem, a, b, c, d in e.get_opcodes():
        if islem == "equal":
            continue
        k, t = kaynak[a:b], ceviri[c:d]
        if len(k) == len(t):
            fark += [{"tur": f"{ad}: sayılar tutmuyor", "kaynak_no": x[0], "ceviri_no": y[0],
                      "kaynak": x[1][:80], "ceviri": y[1][:80]} for x, y in zip(k, t)]
        else:
            tur = "çeviride eksik ya da birleşmiş" if len(k) > len(t) else "çeviride fazla"
            fark.append({"tur": f"{ad}: {tur}", "kaynak_no": [x[0] for x in k],
                         "ceviri_no": [y[0] for y in t],
                         "kaynak": [x[1][:80] for x in k], "ceviri": [y[1][:80] for y in t]})
    return fark


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("ceviri")
    p.add_argument("--kaynak")
    a = p.parse_args()
    ceviri, sorunlar = notlar(a.ceviri)
    sayim = {"çeviri": {k: len(v) for k, v in ceviri.items()}}
    if a.kaynak:
        kaynak, _ = notlar(a.kaynak)
        sayim["kaynak"] = {k: len(v) for k, v in kaynak.items()}
        for ad in kaynak:
            sorunlar += karsilastir(kaynak[ad], ceviri[ad], ad)
    print(json.dumps(sayim, ensure_ascii=False))
    for s in sorunlar:
        print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
