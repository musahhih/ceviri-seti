#!/usr/bin/env python3
"""Kataloğu ve alan paketlerini sınar, okunur listeyi üretir, kanıta göre durum önerir.

Durumu kendisi değiştirmez: onaylı ve emekli kararı editöründür.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
BECERI = KOK / "skills" / "en-tr-tashih"
sys.path.insert(0, str(BECERI / "scripts"))
from ipucu_tara import katalog_oku, tara  # noqa: E402

SINIF = {
    "derece": "Derece ve olasılık", "esdizim": "Eşdizim", "anlam": "Çok anlamlı söz",
    "gonderim": "Gönderim", "bos-fiil": "Boş fiil", "dizim": "Cümle kuruluşu",
    "deyim-ad": "Deyim ve yerleşik ad",
}
GRUP = {
    "anlam-kapsam": "A. Anlam ve kapsam", "dogal-ifade": "B. Türkçenin doğal ifade yapısı",
    "baglam-soylem": "C. Bağlam, söylem ve anlatım",
    "deyim-tarih": "D. Deyim, mecaz ve tarih terimleri",
}
ALANLAR = {"id", "durum", "grup", "sinif", "kusur", "baslik", "tetik_en", "supheli_tr", "haric_tr", "soru",
           "ornek", "dokunma", "gerekce", "ilke", "koken"}
KUSUR = {"yanlis": "Kötü", "mekanik": "Mekanik"}
DURUM = {"aday", "onayli", "emekli"}
KOKEN = {"llm", "karisik", "insan", "bilinmiyor", "derleme"}
EN_COK_KALIP = 60  # dosya başına: uzun liste yanlış alarmı artırır
EN_COK_SOZCUK = 25  # örnek başına: uzun örnek alıntı olabilir


def alan_sina(k):
    ad, hata = k.get("id", "?"), []
    if set(k) != ALANLAR:
        return [f"{ad}: eksik ya da fazla alan: {sorted(set(k) ^ ALANLAR)}"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", ad):
        hata.append(f"{ad}: id yalnız küçük harf, rakam ve kısa çizgi içerebilir")
    if k["durum"] not in DURUM or k["sinif"] not in SINIF or k["kusur"] not in KUSUR or (
            k["grup"] not in GRUP) or k["koken"] not in KOKEN:
        hata.append(f"{ad}: bilinmeyen durum, grup, sınıf, kusur ya da köken")
    if bool(k["tetik_en"]) != bool(k["supheli_tr"]):
        hata.append(f"{ad}: tetik_en ve supheli_tr birlikte dolu ya da birlikte boş olmalı")
    if set(k["ornek"]) != {"en", "kotu", "iyi"} or not all(k["ornek"].values()):
        hata.append(f"{ad}: örnekte en, kotu ve iyi dolu olmalı")
    if not (k["soru"] and k["gerekce"] and k["ilke"]):
        hata.append(f"{ad}: soru, gerekçe ve ilke zorunlu")
    if k["dokunma"] and set(k["dokunma"]) != {"en", "tr", "neden"}:
        hata.append(f"{ad}: dokunma alanında en, tr ve neden olmalı")
    for m in [*k["ornek"].values(), *(k["dokunma"] or {}).values()]:
        if len(m.split()) > EN_COK_SOZCUK:
            hata.append(f"{ad}: örnek {EN_COK_SOZCUK} sözcüğü aşıyor")
    for a in ("tetik_en", "supheli_tr", "haric_tr"):
        try:
            re.compile(k[a] or "")
        except re.error as e:
            hata.append(f"{ad}: {a} geçersiz: {e}")
    return hata


def tetik_sina(katalog):
    hata = []
    etkin = [k for k in katalog if k["durum"] != "emekli"]
    for k in etkin:
        o = k["ornek"]
        if k["tetik_en"] and k["id"] not in [
                a["id"] for a in tara(o["en"], o["kotu"], etkin, 99)]:
            hata.append(f"{k['id']}: kötü örnekte tetiklenmedi")
        for a in tara(o["en"], o["iyi"], etkin, 99):
            hata.append(f"{k['id']}: iyi örnekte {a['id']} tetiklendi")
    return hata


def kanit_oku(kimlikler):
    """{id: {gönderen: (kabul, ret)}}"""
    kanit, hata = defaultdict(dict), []
    with open(KOK / "olcum" / "kanit.jsonl", encoding="utf-8") as f:
        for no, satir in enumerate(f, 1):
            k = json.loads(satir)
            if k["kalip"] not in kimlikler:
                hata.append(f"kanit.jsonl {no}. satır: bilinmeyen kalıp {k['kalip']}")
            elif k["gonderen"] in kanit[k["kalip"]]:
                hata.append(f"kanit.jsonl {no}. satır: gönderen yineleniyor, sayıları birleştirin")
            else:
                kanit[k["kalip"]][k["gonderen"]] = (k["kabul"], k["ret"])
    return kanit, hata


def durum_onerisi(durum, sayilar):
    """Eşikler CONTRIBUTING.md dosyasında açıklanır."""
    kabul, ret = (sum(s[i] for s in sayilar) for i in (0, 1))
    if durum == "aday" and len(sayilar) >= 2 and kabul >= 5 and ret <= 0.3 * (kabul + ret):
        return "onaya hazır"
    if durum != "emekli" and kabul + ret >= 10 and ret >= 0.5 * (kabul + ret):
        return "emekliye ayrılabilir"
    return None


def liste_yaz(katalog):
    md = ["# Hata kalıpları", "",
          "Bu dosya `hata-kaliplari.jsonl` dosyasından üretilir, elle değiştirmeyin.",
          "Bütün örnekler bu set için yazılmıştır, hiçbiri bir kitaptan alınmamıştır.", "",
          "“İyi” satırı tek doğru değildir, o cümleye uyan bir çözümdür. Başka cümlede ilkeyi uygulayın.",
          "Başlıktaki okun sağında önerilen değil, **şüpheli** karşılık durur. O karşılık her yerde yanlış değildir.",
          "“Kötü” anlamı bozan ya da Türkçede kurulmayan çeviridir. “Mekanik” olan yanlış değildir, ağır ya da "
          "kaynağa yapışık kalır.",
          ""]
    for kod, ad in GRUP.items():
        md += [f"## {ad}", ""]
        for k in (k for k in katalog if k["grup"] == kod and k["durum"] != "emekli"):
            o = k["ornek"]
            md += [f"### {k['baslik']}", "",
                   f"- Kaynak: {o['en']}", f"- {KUSUR[k['kusur']]}: {o['kotu']}", f"- İyi: {o['iyi']}",
                   f"- Neden: {k['gerekce']}", f"- İlke: {k['ilke']}",
                   f"- Sorulacak: {k['soru']}"]
            if k["dokunma"]:
                d = k["dokunma"]
                md.append(f"- Dokunma ({d['neden']}): {d['en']} → {d['tr']}")
            md += [f"- Durum: {'onaylı' if k['durum'] == 'onayli' else 'aday'} · "
                   f"Köken: {k['koken']} · id: `{k['id']}`", ""]
    (BECERI / "references" / "hata-kaliplari.md").write_text("\n".join(md), encoding="utf-8")


def main():
    cekirdek = katalog_oku()
    paketler = {p.name: katalog_oku(p) for p in sorted((KOK / "paketler").glob("*.jsonl"))}
    hata = []
    for ad, katalog in {"çekirdek": cekirdek, **paketler}.items():
        hata += [h for k in katalog for h in alan_sina(k)]
        if sum(k.get("durum") != "emekli" for k in katalog) > EN_COK_KALIP:
            hata.append(f"{ad}: en çok {EN_COK_KALIP} etkin kalıp olabilir")
    hepsi = cekirdek + [k for p in paketler.values() for k in p]
    if len({k.get("id") for k in hepsi}) != len(hepsi):
        hata.append("yinelenen id")
    if not hata:
        for katalog in [cekirdek] + [cekirdek + p for p in paketler.values()]:
            hata += [h for h in tetik_sina(katalog) if h not in hata]
    kanit, kanit_hata = kanit_oku({k.get("id") for k in hepsi})
    if hata + kanit_hata:
        sys.exit("\n".join(hata + kanit_hata))

    liste_yaz(cekirdek)
    print(f"{len(hepsi)} kalıp, {sum(bool(k['tetik_en']) for k in hepsi)} tetikli, "
          f"{sum(k['durum'] == 'onayli' for k in hepsi)} onaylı: sorun yok")
    for k in hepsi:
        oneri = durum_onerisi(k["durum"], kanit[k["id"]].values())
        if oneri:
            print(f"  {k['id']}: {oneri}")


if __name__ == "__main__":
    main()
