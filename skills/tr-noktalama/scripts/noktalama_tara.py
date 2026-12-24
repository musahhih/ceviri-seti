#!/usr/bin/env python3
"""Türkçe metinde noktalama adaylarını listeler. Metni değiştirmez.

Her aday bir soru taşır, kesin hata demek değildir. Kural kodlarının açıklaması ve
istisnaları references/noktalama-kurallari.md dosyasındadır.

Kullanım: python3 noktalama_tara.py ceviri.txt [--genis] [--ozet] [--kapat kod,kod]
          python3 noktalama_tara.py ceviri.docx
Çıktı   : aday başına bir JSON satırı. --ozet yalnız kod başına sayıları yazar.
Yalnız standart kütüphane, ağ erişimi yok.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

BUYUK, KUCUK = "A-ZÇĞİÖŞÜÂÎÛ", "a-zçğıöşüâîû"
KES = "['’‘]"
AY = "Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
KURUM = ("Kurumu|Kurulu|Bakanlığı|Başkanlığı|Müdürlüğü|Meclisi|Üniversitesi|Fakültesi|Bölümü|"
         "Dairesi|Derneği|Vakfı|Enstitüsü|Merkezi|Odası|Birliği|Ortaklığı|Şirketi|Bankası|"
         "Mahkemesi|Komisyonu|Komitesi|Konseyi|Ajansı|Ofisi|Teşkilatı|Örgütü|Kütüphanesi|Müzesi|"
         "Hastanesi|Okulu|Lisesi|Yayınları|Yayınevi|Kitabevi|Basımevi|Partisi|Belediyesi|Valiliği")
SAYI_EK = ("[ntdy][ae]|[td][ae]n|[td][ae]ki\\w*|n?[ıiuü]n|y?[ıiuü]|y?l[ae]|"
           "n?c[ıiuü]|[ıiuü]nc[ıiuü]\\w*|l[ıiuü]k?")
# -sa/-se ile biten ama şart eki almamış sözcükler ve kalıplaşmış bağlaçlar
SART_DEGIL = set("masa kasa kısa yasa anayasa tasa kese köse ense hisse borsa lise kilise neyse yoksa "
                 "oysa nedense bilhassa müessese hadise vesvese medrese kimse hiçkimse herkese "
                 "nese hamse".split())
KORUNAN = re.compile(r"(?:https?://|www\.)\S+|\b10\.\d{4,9}/\S+|\S+@\S+\.\w+", re.I)

# kod, desen, soru
DAR = [
    ("bosluk-once", r"(?<=\S)[ \u00a0]+[,;:.?!](?![.\d])", "İşaret önceki sözcüğe bitişmeli mi?"),
    ("bosluk-sonra", rf"[{KUCUK}][,;:?!][{BUYUK}{KUCUK}]|[{KUCUK}]{{3,}}\.[{BUYUK}][{KUCUK}]",
     "İşaretten sonra boşluk mu düşmüş?"),
    ("ayrac-bosluk", r"\(\s+|\s+\)", "Ayracın içindeki boşluk fazla mı?"),
    ("cift-bosluk", r"(?<=\S)[ \u00a0]{2,}(?=\S)", "Fazladan boşluk mu?"),
    ("uc-nokta-sayi", r"(?<![.?!…])\.\.(?!\.)|\.{4,}|…\.", "Üç nokta mı, tek nokta mı olmalı?"),
    ("soru-uc-nokta", r"[?!](?:\.{3,}|…)", "Soru ya da ünlemden sonra iki nokta yeter mi?"),
    ("ve-virgul", r",\s+(?:ve|veya|yahut|ya da)\b|\b(?:ve|veya|yahut)\s*,",
     "Virgül, önündeki ara sözü kapatıyor mu? Kapatmıyorsa gereksizdir."),
    ("tekrarli-baglac", r"(?i)\b(hem|ya|gerek|ister)\b(?! da\b)[^.;:!?,]{1,60},\s+\1\b",
     "Tekrarlı bağlacın arasındaki virgül gereksiz mi?"),
    ("de-virgul", r"(?<=\w)\s+d[ae],(?!\s*(?:\d|[ivxlc]+\b))", "“da/de” bağlacından sonraki virgül gereksiz mi?"),
    ("tirnak-ici-virgul", r"(?<=\w),[”\"](?=\s)", "İngilizce düzeni mi? Türkçede virgül alıntının "
     "sonuna girmez."),
    ("tirnak-ek", rf"[”\"»]{KES}[{KUCUK}]+", "Tırnaktan sonra gelen ekte kesme gereksiz mi?"),
    ("ayrac-ek", rf"\){KES}[{KUCUK}]+", "Ek, ayraçtan önceki ada mı gelmeli?"),
    ("kurum-kesme", rf"\b(?:{KURUM}){KES}[{KUCUK}]+",
     "Kurum ya da kuruluş adı mı? Öyleyse ek kesmesizdir."),
    ("yapim-kesme", rf"\b[{BUYUK}][{KUCUK}]+{KES}(?:l[ae]r|l[ıiuü]|[cç][ae]|[cç][ıiuü]|"
     rf"l[ae]ş)[{KUCUK}]*", "Çokluk ya da yapım eki mi? Öyleyse kesmesizdir."),
    ("sayi-ek", rf"(?<![\w.,])\d+(?:[.,]\d+)*(?:{SAYI_EK})\b(?![’'])",
     "Rakama gelen ek kesmeyle ayrılmalı mı?"),
    ("kisaltma-ek", rf"\b[{BUYUK}]{{2,}}(?:n[ıiuü]n|[dt][ae]n?|y[ıiuüae])\b",
     "Kısaltmaya gelen ek kesmeyle ayrılmalı mı?"),
    ("ondalik-nokta", r"(?:%\s?)\d+\.\d{1,2}(?![\d.])|(?<![\d.,])\d{1,3}\.\d(?![\d.])(?=\s+"
     r"(?:milyon|milyar|bin|kilo|metre|ton|puan|kat|yüzde|derece|litre|km|kg|cm|m)\b)",
     "Ondalık ayırıcı virgül mü olmalı?"),
    ("binlik-virgul", r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])",
     "Binlik ayırıcı nokta mı olmalı? Ondalık da olabilir, kaynağa bak."),
    ("tarih-duzeni", rf"\b(?:{AY})\s+\d{{1,2}},\s*\d{{4}}|\b\d{{1,2}}\.\s?(?:{AY})\b",
     "Tarih “gün ay yıl” düzeninde ve noktasız mı olmalı?"),
    ("sira-nokta", r"\b\d{1,3}\.,\s*\d{1,3}\.(?:,\s*\d{1,3}\.)*(?:\s*ve\s+\d{1,3}\.)?",
     "Sıralı rakamlarda nokta yalnız sonuncuda mı olmalı?"),
    ("ara-soz-cizgi", rf"(?<=[^\s—])\s?—\s?(?=[^\s—,])|(?<=[^\d\s])\s–\s(?=[^\d])|(?<=[{KUCUK}])–(?=[{KUCUK}])",
     "İngilizceden kalan çizgi mi? Virgül, ayraç ya da ayrı cümle daha doğal mı?"),
    ("ic-ice-tirnak", r"“[^”\n]*“", "İçteki tırnak tek tırnak mı olmalı, kapanış mı eksik?"),
]
GENIS = [
    ("zarf-fiil-virgul", rf"\b[{KUCUK}]{{2,}}(?:[ae]r[ae]k(?<!olarak)|(?<!düş)[ıiuü]nc[ae]|[dt][ıiuü]k[çc][ae]|(?:[rzşy]|[dt][ae])ken),",
     "Zarf-fiilden sonraki virgül gerekli mi? Art arda geliyorsa ya da ara söz varsa kalır."),
    ("tirnak-sonra-nokta", r"(?<=[\w])[”\"]\.(?!\d)",
     "Alıntı tam cümle mi? Tam cümleyse nokta tırnağın içinde kalır."),
    ("noktali-virgul", rf"(?:^|(?<=[.!?…]\s))[^,;.!?…]+;(?=\s[{KUCUK}])", "Türler ayrılmıyor, ögeler virgüllü değilse nokta ya da virgül mü olmalı?"),
]
BICIMLER = {
    "kesme": [("’", rf"(?<=[\w])’(?=[{KUCUK}])"), ("'", rf"(?<=[\w])'(?=[{KUCUK}])")],
    "çift tırnak": [("“ ”", r"[“”]"), ('" "', r'"'), ("« »", r"[«»]")],
    "üç nokta": [("…", r"…"), ("...", r"(?<!\.)\.\.\.(?!\.)")],
    "sayı aralığı": [("1914-1918", r"\d-\d"), ("1914–1918", r"\d–\d"),
                     ("1914 - 1918", r"\d\s+[-–]\s+\d")],
    "saat": [("09.15", r"\bsaat \d{1,2}\.\d{2}\b"), ("09:15", r"\b\d{1,2}:[0-5]\d\b")],
}
DERLI = {genis: [(k, re.compile(d), s) for k, d, s in liste]
         for genis, liste in ((False, DAR), (True, DAR + GENIS))}
KODLAR = [k for k, _, _ in DAR + GENIS] + ["sart-virgul", "mi-virgul", "eslesme", "bicim-karisik"]
SART = re.compile(rf"\b([{KUCUK}]{{2,}}(?:s[ae]|s[ae]yd[ıi]|s[ae]l[ae]r|s[ae]k|s[ae]n[ıi]z)),")
MI = re.compile(r"\sm[ıiuü],[^.!?…]*[.!?…]")


def tara(metin, genis=False, kapali=()):
    """Tek paragraftaki adaylar: (kod, konum, bulunan, soru)."""
    temiz = KORUNAN.sub(lambda m: "x" * len(m.group()), metin)
    bulunan = [(kod, m.start(), m.group().strip() or "boşluk", soru)
               for kod, desen, soru in DERLI[genis] for m in desen.finditer(temiz)]
    bulunan = [b for b in bulunan if not istisna(b, temiz)]
    for m in SART.finditer(temiz):
        if m.group(1) not in SART_DEGIL:
            bulunan.append(("sart-virgul", m.start(), m.group(),
                            "Şart ekinden sonraki virgül gerekli mi? Ara sözü kapatıyorsa kalır."))
    for m in MI.finditer(temiz):
        # “… mı, … mı” sıralamasında ve “… mı, diye” kuruluşunda virgül doğrudur
        onu = re.split(r"[.!?…]\s", temiz[:m.start()])[-1]
        if not re.search(r"\?$|\sm[ıiuü]\b|^ diye", onu + "\n" + m.group()[4:], re.M):
            bulunan.append(("mi-virgul", m.start(), m.group()[:4].strip(),
                            "“mı/mi” burada “-ınca” anlamında mı? Öyleyse virgül gereksizdir."))
    for ac, kapa in ("()", "[]", "“”"):
        # “1)” ve “a)” madde işaretidir, ayraç sayılmaz
        govde = re.sub(r"^\s*\w{1,3}\)", "", temiz) if ac == "(" else temiz
        if govde.count(ac) != govde.count(kapa):
            bulunan.append(("eslesme", 0, f"{govde.count(ac)} {ac} / {govde.count(kapa)} {kapa}",
                            "Açılan işaret kapanmış mı? Birkaç paragraf süren alıntıda doğrudur."))
    return sorted((b for b in bulunan if b[0] not in kapali), key=lambda b: b[1])


def istisna(b, metin):
    kod, konum, parca, _ = b
    if kod == "kurum-kesme":
        return re.search(r"(?:Avrupa|Sovyetler)\s$", metin[:konum]) is not None
    if kod == "bosluk-once":
        # “Fatih …” gibi üç noktadan önceki boşluk, alıntıda atlanan yeri gösterebilir
        return metin[konum:].lstrip().startswith("...")
    if kod == "ara-soz-cizgi":
        # satır başındaki konuşma çizgisi
        romen = re.search(r"\b[ivxlc]+$", metin[:konum]) and re.match(r"–[ivxlc]+\b", metin[konum:])
        return bool(romen) or not metin[:konum].strip()
    return False


def karisik(paragraflar):
    """Belgede aynı işaretin birden çok biçimi kullanılmışsa sayılarını verir."""
    metin = KORUNAN.sub(" ", "\n".join(paragraflar))
    for ad, bicimler in BICIMLER.items():
        sayim = {b: n for b, d in bicimler if (n := len(re.findall(d, metin)))}
        if len(sayim) > 1:
            yield {"kod": "bicim-karisik", "isaret": ad, "sayim": sayim,
                   "soru": "Hangi biçim kullanılacak? Karar verilince ötekiler eşitlenir."}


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
                metin = "".join(
                    o.text or "" if o.tag == w + "t" else
                    "\t" if o.tag == w + "tab" else "\n" if o.tag == w + "br" else
                    "-" if o.tag == w + "noBreakHyphen" else ""
                    for o in p.iter())
                if metin.strip():
                    sonuc.append((f"{on}{i}", metin))
    return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dosya")
    p.add_argument("--genis", action="store_true", help="çok yanlış alarm veren kuralları da aç")
    p.add_argument("--ozet", action="store_true", help="yalnız kod başına sayıları yaz")
    p.add_argument("--kapat", default="", help="aranmayacak kodlar, virgülle ayrılmış")
    a = p.parse_args()
    kapali = {k.strip() for k in a.kapat.split(",") if k.strip()}
    if kapali - set(KODLAR):
        p.error(f"bilinmeyen kod: {', '.join(sorted(kapali - set(KODLAR)))}")
    paragraflar = oku(a.dosya)
    satirlar = [] if "bicim-karisik" in kapali else list(karisik([m for _, m in paragraflar]))
    for yer, metin in paragraflar:
        for kod, i, parca, soru in tara(metin, a.genis, kapali):
            satirlar.append({"kod": kod, "yer": yer, "bulunan": parca,
                             "baglam": metin[max(0, i - 40):i + len(parca) + 40].strip(),
                             "soru": soru})
    if a.ozet:
        print(json.dumps(dict(Counter(s["kod"] for s in satirlar).most_common()),
                         ensure_ascii=False, indent=1))
        return
    for s in satirlar:
        print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
