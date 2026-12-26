#!/usr/bin/env python3
"""Denetim betiklerini, tabloları ve belgelerdeki yerel bağlantıları sınar."""
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
for beceri in ("en-tr-tashih", "en-tr-sadakat", "en-tr-redaksiyon", "dipnot-dizin",
               "kalip-kaydi", "tr-noktalama", "tr-yazim"):
    sys.path.insert(0, str(KOK / "skills" / beceri / "scripts"))
from degismez_denetle import karsilastir  # noqa: E402
from deyim_ad_tara import tablo_oku, tara  # noqa: E402
import dizin_denetle  # noqa: E402
import not_denetle  # noqa: E402
import kararlar  # noqa: E402
from denetle import durum_onerisi  # noqa: E402
from ipucu_tara import birlestir, katalog_oku, tara as ipucu  # noqa: E402
import noktalama_tara  # noqa: E402
from sadakat_adaylari import birim_denetle, denetle  # noqa: E402
import sozluk_sor  # noqa: E402
import yazim_tara  # noqa: E402
import yayilma_tara  # noqa: E402

# (kaynak, çeviri, beklenen aday değerleri)
SAYI = [
    ("The fire of 1874 destroyed 1,500 barrels.", "1874 yangını 1.500 fıçıyı yok etti.", []),
    ("The fire of 1874 destroyed the mill.", "1847 yangını değirmeni yok etti.", ["1874", "1847"]),
    ("A nineteenth-century bakery", "19. yüzyıldan kalma bir fırın", []),
    ("A nineteenth-century bakery", "XIX. yüzyıldan kalma bir fırın", []),
    ("A nineteenth-century bakery", "on sekizinci yüzyıldan kalma bir fırın", ["19"]),
    ("Two hundred and fifty thousand bricks", "İki yüz elli bin tuğla", []),
    ("Some 2.5 million bricks", "Yaklaşık 2,5 milyon tuğla", []),
    ("Some 2.5 million bricks", "Yaklaşık 2,5 milyar tuğla", ["2500000", "2500000000"]),
    ("Prices rose 38.6 percent.", "Fiyatlar %38,6 arttı.", []),
    ("The lease ran 1914–18.", "Kira 1914-1918 arasını kapsıyordu.", []),
    ("See pp. 112–18.", "Bkz. s. 112-118.", []),
    ("The shop opened at 5:30.", "Dükkân 5.30'da açıldı.", []),
    ("The shop opened at 5:30.", "Dükkân 17.30'da açıldı.", ["5.3", "17.3"]),
    ("It opened on May 14, 1931.", "14 Mayıs 1931'de açıldı.", []),
    ("It opened on May 14, 1931.", "14.05.1931 tarihinde açıldı.", []),
    ("It opened on May 14, 1931.", "14 Mart 1931'de açıldı.", ["mayıs"]),
    ("They may march at dawn.", "Şafakta yürüyebilirler.", []),
    ("The first visitor waited a second.", "İlk ziyaretçi bir an bekledi.", []),
    ("The twenty-second visitor paid double.", "Yirmi ikinci ziyaretçi iki kat ödedi.", []),
    ("All three keys were lost.", "Anahtarların üçü de kaybolmuştu.", []),
    ("All ten keys were lost.", "Anahtarları ona vermişti.", ["10"]),
    ("Charles XII ordered a clock.", "XII. Charles bir saat ısmarladı.", []),
    ("In 1492 two clocks stopped.", "1492'de iki saat durdu.", []),
    ("A third of the forty-one clocks stopped.", "Kırk bir saatin üçte biri durdu.", []),
    ("Four of the hundred clocks stopped.", "Yüz saatten dördü durdu.", []),
]
DEGISMEZ = [
    ('Saat 3\'te "gelirim" dedi.', "Saat 3’te “gelirim” dedi.", 0),
    ("Bkz. https://example.org/a.", "Bkz. https://example.org/b.", 2),
    ("1.500 fıçı", "1.050 fıçı", 2),
    ("“Hiç gelmedi” dedi.", "“Gelmedi” dedi.", 2),
    ("fırın", "fı\u200brın", 1),
]

# (kaynak, çeviri, aday beklenir mi)
DEYIM_AD = [
    ("The mayor threw his clerk under the bus.", "Başkan kâtibini otobüsün altına attı.", True),
    ("The mayor threw his clerk under the bus.", "Başkan kâtibini harcadı.", False),
    ("They broke the ice with a song.", "Bir şarkıyla buzları kırdılar.", False),
    ("The cat slept under the bus.", "Kedi otobüsün altında uyudu.", False),
    ("The Grand Vizier signed the order.", "Emri Büyük Vezir imzaladı.", True),
    ("The Grand Vizier signed the order.", "Emri sadrazam imzaladı.", False),
    ("A merchant from Aleppo", "Aleppo'lu bir tüccar", True),
    ("A merchant from Aleppo", "Halepli bir tüccar", False),
    ("The board reached a consensus.", "Kurul uzlaşıya vardı.", False),
]
DIZIN = """0-9
A
Ahır, 3, 5
B
Çatı, 4
Çeşme, 2-1
Değirmen, 2, 4
    yel, 4
    su, 2
el-Fırın, bkz. Ekmek
Harman, bkz. Değirmen
Ilgaz, 1
İnek, 2, 2
Kâtip, Ali, 3n
Kasap, 5
"""
DIZIN_SORUN = [(6, "ters aralık"), (9, "sıra bozuk"), (10, "göndermenin hedefi dizinde yok"),
               (13, "sayfalar sıralı değil ya da yineleniyor"), (15, "sıra bozuk")]
KITAP = ["kapak", "Ilgaz", "Değirmenin çarkı, inek", "Kâtip geldi. Ahır", "yel değir-\nmeni", "çatı"]


def docx(yol, notlar, gondermeler):
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    with zipfile.ZipFile(yol, "w") as z:
        z.writestr("word/document.xml", f"<w:document {ns}><w:body><w:p>" + "".join(
            f'<w:r><w:footnoteReference w:id="{i}"/></w:r>' for i in gondermeler)
            + "</w:p></w:body></w:document>")
        z.writestr("word/footnotes.xml", f'<w:footnotes {ns}><w:footnote w:type="separator" '
                   'w:id="0"/>' + "".join(
                       f'<w:footnote w:id="{i}"><w:p><w:r><w:t>{m}</w:t></w:r></w:p></w:footnote>'
                       for i, m in enumerate(notlar, 1)) + "</w:footnotes>")


def not_sina():
    with tempfile.TemporaryDirectory() as k:
        en, tr = Path(k) / "en.docx", Path(k) / "tr.docx"
        docx(en, ["Ledger 1871, 44.", "Map 12.", "Letter, 1902.", "Ibid., 7."], [1, 2, 3, 4])
        docx(tr, ["Defter 1871, 44.", "Mektup, 1920.", "", "Agy., 7.", "Artık"], [1, 2, 3, 4])
        ceviri, sorun = not_denetle.notlar(tr)
        kaynak, _ = not_denetle.notlar(en)
        turler = [s["tur"] for s in sorun]
        if turler != ["boş dipnot", "metinde göndermesi olmayan dipnot"]:
            return [f"not: {turler}"]
        cift = [(s["kaynak_no"], s["ceviri_no"])
                for s in not_denetle.karsilastir(kaynak["dipnot"], ceviri["dipnot"])]
        eksik = not_denetle.karsilastir(kaynak["dipnot"], [
            (n, m) for n, m in kaynak["dipnot"] if n != 2])
        if cift != [(2, 2), (3, 3)] or [s["kaynak_no"] for s in eksik] != [[2]]:
            return [f"not eşleme: {cift} {eksik}"]
    return []


def dizin_sina():
    maddeler = dizin_denetle.oku(DIZIN.splitlines())
    sorun = [(s["satir"], s["tur"]) for s in dizin_denetle.bicim_denetle(maddeler)]
    hata = [] if sorun == DIZIN_SORUN else [f"dizin: {sorun}"]
    sayfa, _ = dizin_denetle.sayfa_denetle(maddeler, KITAP, 1)
    yerler = [(s["satir"], s["sayfa"], s["tur"][:5]) for s in sayfa]
    beklenen = [(3, 5, "sayfa"), (5, 4, "komşu"), (6, 1, "sayfa"), (6, 2, "sayfa"),
                (15, 5, "sayfa")]
    return hata + ([] if yerler == beklenen else [f"dizin sayfası: {yerler}"])


def dongu_sina():
    """Karar → aday → kişisel katman → durum önerisi."""
    hata = []
    def k(en, mevcut, oneri, karar, **ek):
        return {"kaynak": en, "mevcut": mevcut, "oneri": oneri, "karar": karar, **ek}
    yeni = [
        k("a quaint harbour", "antika bir liman", "şirin bir liman", "kabul"),
        k("the quaint lanes", "antika sokaklar", "şirin sokaklar", "kabul"),
        k("quaint little inns", "antika küçük hanlar", "küçük hanlar", "degisti",
          son="şirin küçük hanlar"),
        k("a rapid tide", "hızlı bir gelgit", "süratli bir gelgit", "ret"),
        k("a rapid cart", "hızlı bir araba", "süratli bir araba", "ret"),
        k("rapid steps", "hızlı adımlar", "süratli adımlar", "ret"),
    ] + [k("a striking view", "çarpıcı bir manzara", "göz alan bir manzara", "ret",
           kalip="strikingly-carpici")] * 5
    with tempfile.TemporaryDirectory() as d:
        dosya, girdi = Path(d) / "kararlar.csv", Path(d) / "yeni.jsonl"
        for parca in (yeni[:4], yeni[4:]):
            girdi.write_text("\n".join(json.dumps(y, ensure_ascii=False) for y in parca),
                             encoding="utf-8")
            kararlar.ekle(dosya, girdi)
        okunan = kararlar.oku(dosya)
    aday, sus = kararlar.adaylar(okunan, 3)
    if [(a["en"], a["tr"], a["kabul"]) for a in aday] != [(["quaint"], ["antika"], 3)]:
        hata.append(f"döngü adayı: {aday}")
    if [s["tr"] for s in sus] != [["hızlı"]]:
        hata.append(f"döngü, sık reddedilen: {sus}")
    if kararlar.kalip_sayimi(okunan)["strikingly-carpici"]["ret"] != 5:
        hata.append("döngü: kalıp sayımı")
    en, tr = "strikingly similar", "çarpıcı biçimde benzer"
    kapali = birlestir(katalog_oku(), [{"id": "strikingly-carpici", "durum": "emekli"}])
    if not ipucu(en, tr, birlestir(katalog_oku())) or ipucu(en, tr, kapali):
        hata.append("döngü: kişisel katman kalıbı kapatmadı")
    durumlar = [durum_onerisi("aday", [(5, 0)]), durum_onerisi("aday", [(3, 1), (2, 1)]),
                durum_onerisi("onayli", [(5, 5)]), durum_onerisi("onayli", [(6, 3)])]
    if durumlar != [None, "onaya hazır", "emekliye ayrılabilir", None]:
        hata.append(f"döngü: durum önerileri {durumlar}")
    return hata


# Aday vermemesi gerekenler: istisnalar ve doğru kullanımlar
NOKTALAMA_TEMIZ = [
    "Bu ekmeği mi, şu çöreği mi istersin?",
    "Fırın yandı mı, yıkıldı mı, bilen yok.",
    "Kısa, yassı bir ekmekti.",
    "Avrupa Birliği’ne satılan un",
    "— Fırın açık mı?",
    "Belge 42a, s. xi–xii, 6. ve 18. bölümler",
    "Saat 09.15’te 1.500 çuval geldi.",
    "Bkz. https://example.org/a,b?c=1,500 adresi.",
    "1) Un eleyen çırak",
    "Defter Kâtip Osman’la Halepliler arasında kaldı.",
    "Kimi un taşıdı, kimi odun; ocak yine de yanmadı.",
]


def noktalama_sina():
    """Kural listesindeki her “Yanlış” örneği aday vermeli, “Doğru” örneği hiç vermemeli."""
    hata, gorulen = [], set()
    belge = KOK / "skills" / "tr-noktalama" / "references" / "noktalama-kurallari.md"
    for satir in belge.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| `([a-z-]+)` \|", satir)
        if not m:
            continue
        kod, (yanlis, dogru) = m.group(1), [h[1:-1] for h in satir.split("|")[3:5]]
        gorulen.add(kod)
        if not yanlis.strip():
            continue
        if kod not in [b[0] for b in noktalama_tara.tara(yanlis, genis=True)]:
            hata.append(f"noktalama: {kod} kendi örneğini bulmadı")
        if kalan := [b[0] for b in noktalama_tara.tara(dogru, genis=True)]:
            hata.append(f"noktalama: {kod} doğru örneğinde {kalan}")
    if gorulen != set(noktalama_tara.KODLAR):
        hata.append(f"noktalama: belge ile betik kodları farklı: "
                    f"{sorted(gorulen ^ set(noktalama_tara.KODLAR))}")
    for metin in NOKTALAMA_TEMIZ:
        if bulunan := [b[0] for b in noktalama_tara.tara(metin, genis=True)]:
            hata.append(f"noktalama, yanlış alarm: {metin}: {bulunan}")
    bicim = [k["isaret"] for k in noktalama_tara.karisik(["Rıza’nın", "Osman'ın", "1914-1918"])]
    if bicim != ["kesme"]:
        hata.append(f"noktalama, karışık biçim: {bicim}")
    with tempfile.TemporaryDirectory() as k:
        yol = Path(k) / "tr.docx"
        docx(yol, ["Un, tuz, ve su"], [1])
        yerler = [(y, b[0]) for y, m in noktalama_tara.oku(str(yol)) for b in noktalama_tara.tara(m)]
        if yerler != [("dipnot 1", "ve-virgul")]:
            hata.append(f"noktalama, Word: {yerler}")
    return hata


# (metin, beklenen (kod, bulunan biçimler) listesi)
YAZIM = [
    ("Bu dinî tören. O da dini savundu.", [("sapka-ikili", ["dinî", "dini"])]),
    ("İki kurum işbirliği yaptı. Eski iş birliği bitti.",
     [("bitisik-ikili", ["işbirliği", "iş birliği"])]),
    ("Bu, yasadışı bir satıştı.", [("birlesik", ["yasadışı"])]),
    ("Orada herşeyi yaktılar.", [("ayri-yazilir", ["herşeyi"])]),
    ("Bir klavuzu, iki klavuz.", [("sik-yanlis", ["klavuz", "klavuzu"])]),
    ("Un depoda kaldı. Bir depo da yandı.", []),
    ("Ocağı yakmıştı. Sabah varmış.", []),
    ("Bir köyde Dinî Bey, dini anlattı.", []),
    ("Adres: https://example.org/klavuz", []),
]


def yazim_sina():
    """Aday çıkarma ve sözlük yanıtının yorumu. Sözlüğe bağlanmaz, yanıtlar burada kurulur."""
    hata = []
    for metin, beklenen in YAZIM:
        bulunan = [(a["kod"], list(a["bulunan"])) for a in yazim_tara.tara([("1", metin)])]
        if bulunan != beklenen:
            hata.append(f"yazım: {metin}: {bulunan}")

    def madde(ad, tur="isim"):
        return {"madde": ad, "lisan": "", "anlamlarListe": [
            {"anlam": "deneme", "ozelliklerListe": [{"tam_adi": tur}]}]}
    yanit = {"dinî": [madde("dinî", "sıfat")], "dükkan": [madde("dükkân")],
             "makina": [madde("makina") | {"anlamlarListe": [{"anlam": "343 makine"}]}],
             "ahenkçe": {"error": "Sonuç bulunamadı"}, "bozuk": {"baska": 1}}
    istenen = []

    def getir(s):
        istenen.append(s)
        if s not in yanit:
            raise OSError("kapalı")
        return yanit[s]

    def sonuclar(sozcukler, kayit=None):
        return [k["sonuc"] for k in sozluk_sor.sor(sozcukler, kayit or {}, 0, getir)]
    if (s := sonuclar(["dinî", "dükkan", "makina", "ahenkçe", "bozuk", "dinî"])) != [
            "VAR", "FARKLI", "GONDERME", "YOK", "ERISILEMEDI"]:
        hata.append(f"sözlük: {s}")
    istenen.clear()
    kayitli = {"sozcuk": "kasa", "sonuc": "VAR"}
    if sonuclar(["kasa", "a", "b", "dinî"], {"kasa": kayitli}) != ["VAR"] + ["ERISILEMEDI"] * 3 \
            or istenen != ["a", "b"]:
        hata.append(f"sözlük: kayıt ya da durma kuralı çalışmadı: {istenen}")
    return hata


def yayilma_sina():
    """Yazarın yinelemesi aday olmamalı, çevirinin eklediği olmalı."""
    hata = []
    ceviri = [(str(i), "Söz konusu fırın bir tür ambardı.") for i in range(1, 61, 5)]
    kaynak = "The bakery was a kind of barn. " * 11 + "The oven in question was cold."
    aday = {a["kalip"]: (a["ceviri"], a["kaynak"], a["aday"])
            for a in yayilma_tara.yayilma(ceviri, kaynak) if a["tur"] == "yayilma"}
    if aday != {"söz konusu": (12, 1, True), "bir tür, bir çeşit": (12, 11, False)}:
        hata.append(f"yayılma: {aday}")
    if any(a.get("aday") for a in yayilma_tara.yayilma(ceviri, None)):
        hata.append("yayılma: kaynaksız aday gösterdi")
    sik = [(str(i), "Öte yandan un bitti.") for i in range(1, 6)]
    if [a["adet"] for a in yayilma_tara.yayilma(sik, None)] != [5]:
        hata.append("yayılma: küme bulunmadı")
    dolgu = "eski " * 36
    for metin, beklenen in (
            ("Çırağın geldiğini, unun bittiğini, suyun kesileceğini, ustanın gitmesini ve "
             "kapının kapanmasını anlattı.", ["zincir"]),
            ("Un elendi. Hamur yoğrulur. Ekmek pişirilmiştir.", ["edilgen"]),
            ("Usta ekmeği kullanır. Çırak öğrenir. Fırıncı düşünür.", []),
            (f"Fırıncı, {dolgu}bir ocağın başında bekledi.", ["uzak"]),
            (f"Fırıncı geldi, {dolgu}bir ocağın başında bekledi.", [])):
        turler = [a["tur"] for a in yayilma_tara.cumle_adaylari([("1", metin)])]
        if turler != beklenen:
            hata.append(f"cümle: {metin[:50]}: {turler}")
    return hata


def main():
    hata = []
    for en, tr, beklenen in SAYI:
        sonuc = [a["deger"] for a in birim_denetle(en, tr)]
        if sonuc != beklenen:
            hata.append(f"sayı: {en} | {tr}: {sonuc}, beklenen {beklenen}")
    for eski, yeni, adet in DEGISMEZ:
        if len(karsilastir(eski, yeni)) != adet:
            hata.append(f"değişmez: {eski} | {yeni}: {karsilastir(eski, yeni)}")
    uzun = [(i, "word " * 20, "söz " * (4 if i == 5 else 16)) for i in range(1, 11)]
    if [a["satir"] for a in denetle(uzun)] != [5]:
        hata.append("uzunluk: yalnız 5. satır beklenirdi")

    tablo = tablo_oku()
    for en, tr, beklenen in DEYIM_AD:
        if bool(tara(en, tr, tablo)) != beklenen:
            hata.append(f"deyim/ad: {en} | {tr}: {tara(en, tr, tablo)}")
    if not tara("a consensus", "uzlaşı", tablo_oku(("islam",))):
        hata.append("deyim/ad: islam bağlamı açılmadı")
    hata += not_sina() + dizin_sina() + dongu_sina() + noktalama_sina() + yazim_sina() + yayilma_sina()

    for md in KOK.rglob("*.md"):
        metin = md.read_text(encoding="utf-8")
        for hedef in re.findall(r"\]\((?!https?:|#)([^)#]+)", metin):
            if not (md.parent / hedef).exists():
                hata.append(f"kırık bağlantı: {md.relative_to(KOK)} → {hedef}")
        if md.name == "SKILL.md":
            ad = re.search(r"^name: (.+)$", metin, re.M).group(1)
            aciklama = re.search(r"^description: (.+)$", metin, re.M).group(1)
            if ad != md.parent.name or len(aciklama) > 1024:
                hata.append(f"beceri başlığı: {md.relative_to(KOK)}")
    if hata:
        sys.exit("\n".join(hata))
    print(f"{len(SAYI)} sayı, {len(DEGISMEZ)} değişmezlik, {len(DEYIM_AD)} deyim ve ad örneği, "
          f"{len(noktalama_tara.KODLAR)} noktalama kuralı, {len(YAZIM)} yazım örneği, "
          "sözlük sorgusu, kalıp yayılması, not, dizin, karar döngüsü ve bağlantılar: sorun yok")


if __name__ == "__main__":
    main()
