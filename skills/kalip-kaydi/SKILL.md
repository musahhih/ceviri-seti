---
name: kalip-kaydi
description: Çeviri önerilerine verilen kabul ve ret kararlarını kullanıcının bilgisayarında kaydeder, yinelenen kararlardan kişisel kalıp ve paylaşılabilir aday çıkarır. Records accepted and rejected Turkish translation edits locally and turns recurring decisions into personal rules or shareable pattern candidates. Use after the user accepts or rejects tashih or redaksiyon suggestions, or asks to öğren, kararlarımı kaydet, kalıp çıkar, bu öneriyi bir daha getirme, or to contribute a pattern.
license: CC-BY-4.0 (metin), MIT (scripts/)
compatibility: Betik için Python 3.9 ya da üstü gerekir, ağ erişimi gerekmez.
metadata:
  version: "0.8.0"
---

# Kalıp kaydı

Kural listesi değil, kararlar birikir. Kalıplar kararlardan çıkar ve reddedildikçe düşer.

## Bağlayıcı kurallar

1. Hiçbir şeyi kendiliğinden gönderme. Paylaşılacak metni kullanıcıya göster, göndermeyi kullanıcı yapar.
2. `kararlar.csv` metinden cümleler içerir. Bu dosyayı ve içindeki cümleleri paylaşma.
3. Paylaşılacak örneği sıfırdan yaz: başka konu, başka kişi, başka cümle. Metindeki cümlenin sözcüklerini değiştirmek yetmez.
4. Kullanıcının söylemediği kararı kaydetme. Yanıtsız öneri ne kabul ne rettir.
5. Kişisel kalıbı da kullanıcı onaylar.

## Kararları kaydet

Kullanıcı önerilere karar verince her karar için bir satır hazırla ve ekle:

```json
{"kaynak": "She was a striking dancer", "mevcut": "Çarpıcı bir dansçıydı", "oneri": "Göz alıcı bir dansçıydı", "karar": "ret", "kalip": "strikingly-carpici", "neden": "çarpıcı burada doğru"}
```

```bash
python3 scripts/kararlar.py ekle kararlar.csv yeni.jsonl
```

- `karar`: `kabul`, `ret` ya da `degisti`. Kullanıcı kendi biçimini yazdıysa `degisti` ve `son` alanı.
- `kalip`: Öneri katalogdaki bir kalıptan geldiyse onun kimliği. Değilse boş bırak, aday buradan çıkar.
- `neden`: Yalnız kullanıcı söylediyse.

Dosyayı projenin yanında tut. Proje bir Git deposundaysa `.gitignore` dosyasına eklenmesini öner.

## Öğren

Bölüm bitince ya da 30-40 karardan sonra:

```bash
python3 scripts/kararlar.py ozet kararlar.csv
```

| Çıktı | Yapılacak |
|---|---|
| kalıp, “kapatmayı sor” | Kullanıcı bu kalıbı sık reddediyor. Kişisel katmanda kapatmayı öner |
| kalıp adayı | Aynı İngilizce ve Türkçe söz birlikte yineleniyor. Kararları oku, ortak bir neden varsa kalıp yaz |
| sık reddedilen | Bu söze dokunulmasını istemiyor. Sonraki önerilerde sus |

Betik yalnız sayar. Rastlantıyla yinelenen sözcükler de çıkar, ortak neden bulamadığın adayı at.

## Kişisel katman

Onaylanan kalıpları `kisisel.jsonl` dosyasına yaz. Alanlar ortak katalogla aynıdır. Bir kalıbı kapatmak için kısa satır yeter:

```json
{"id": "strikingly-carpici", "durum": "emekli"}
```

Tashih taraması bu dosyayı ortak kataloğun üstüne koyar:

```bash
python3 ipucu_tara.py metin.tsv --ek kisisel.jsonl
```

`ipucu_tara.py`, `en-tr-tashih` becerisindedir. Kurulu değilse kişisel kalıpları okuyarak uygula.

## Paylaş

Kullanıcı katkı vermek isterse iki şey hazırla:

1. **Sayılar.** `python3 scripts/kararlar.py paylas kararlar.csv` çıktısı. İçinde cümle yoktur.
2. **Yeni kalıp.** Ortak kataloğun alanlarıyla tek satır, `"durum": "aday"`. Örnek ve “dokunma” cümleleri sıfırdan yazılmış olmalıdır. Kitap, kişi ya da yayınevi adı geçmemelidir.

İkisini de kullanıcıya göster. Projenin GitHub sayfasındaki “Kalıp öner” formuna kendisi yapıştırır.
