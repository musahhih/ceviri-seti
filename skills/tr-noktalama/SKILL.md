---
name: tr-noktalama
description: Türkçe metnin noktalamasını TDK kurallarına ve projenin kendi kararlarına göre denetler; İngilizceden kalan virgül, tırnak, çizgi ve sayı biçimlerini bulur, her öneriyi kuralıyla gösterir. Checks Turkish punctuation, especially habits carried over from English. Use when the user asks for noktalama kontrolü, virgül hataları, kesme işareti, tırnak, or to check or fix punctuation in a Turkish text or translation.
license: CC-BY-4.0 (metin), MIT (scripts/)
compatibility: Betik için Python 3.9 ya da üstü gerekir, ağ erişimi gerekmez. Betik çalıştırılamazsa beceri yalnız okuyarak uygulanabilir.
metadata:
  version: "0.9.0"
---

# Türkçede noktalama denetimi

Yalnız noktalamaya bak. Yazım (`tr-yazim`), üslup ve anlam önerisi yazma, gördüğün ağır bir hatayı ayrı listele.

## Bağlayıcı kurallar

1. Kuralı söylenemeyen öneri yazılmaz. Dayanak ya bir koddur ya da kitabın kararı.
2. Betiğin çıktısı aday listesidir. Her adayı cümlesiyle oku, uygun olmayanı ele.
3. Emin olmadığın virgülü ne koy ne kaldır.
4. Virgül anlamı değiştiriyorsa kaynağa bak. Kaynak yoksa sor.
5. Alıntının, dizenin ve kaynakçanın kendi noktalamasına dokunma.
6. Onay almadan dosyayı değiştirme.

## 1. Kararları öğren

Karar dosyası varsa oku. Yoksa ve metin gerektiriyorsa yalnız şunları, tek seferde sor:

- Kurum adına gelen ek kesmeli mi? (TDK: kesmesiz)
- Ara söz virgülle mi, ayraçla mı, çizgiyle mi ayrılacak?
- Sayı aralığında kısa çizgi mi (1914-1918), orta çizgi mi (1914–1918)?
- Alıntı cümlesinin noktası tırnağın içinde mi? (TDK: içinde)

Öncelik sırası: kitabın kararı, yayınevinin kılavuzu, TDK.

## 2. Tara

```bash
python3 scripts/noktalama_tara.py ceviri.docx --ozet
python3 scripts/noktalama_tara.py ceviri.docx > adaylar.jsonl
```

Düz metin ve Word dosyası okur, Word'de dipnot ve sonnotlara da bakar. `yer` alanı düz metinde satır, Word'de paragraf numarasıdır.

- Önce özete bak. Bir kod çok sayıda çıkıyorsa tek tek sorma: birkaç örnek göster, kural olarak karar iste.
- Kitabın kararına aykırı kodu kapat: `--kapat kurum-kesme,ara-soz-cizgi`.
- `--genis` zarf-fiil virgülünü, tırnak dışındaki noktayı ve noktalı virgülü de listeler. Yanlış alarmı çoktur, kısa bölümde kullan.
- İzlenen değişiklik içeren Word dosyasında silinmiş metin okunmaz, eklenmiş metin okunur.

## 3. Ayıkla

Her aday için [kural listesindeki](references/noktalama-kurallari.md) “Dokunma” sütununa bak ve birini seç:

- **Uygula:** kural açık, istisna yok.
- **Ele:** istisnaya giriyor. Rapora yalnız sayısını yaz.
- **Sor:** kitabın kararı gerekiyor.

## 4. Oku

Metni bir kez yalnız noktalama için baştan sona oku. Betik uzak özneyi, düşen “Bu,” virgülünü, tek kalmış ara söz virgülünü ve yersiz iki noktayı göremez. Bunlar aynı dosyanın “Yalnız okuyarak bulunanlar” bölümündedir.

## 5. Raporla

```
Noktalama: 214 aday, 31 öneri, 180 elendi, 3 soru

1. ve-virgul · ¶42
   Şimdi: Ekmek, tuz, ve çay aldı.
   Öneri: Ekmek, tuz ve çay aldı.
2. okuyarak · uzak özne · ¶57
   Şimdi: …
   Öneri: …
   Neden: Virgül olmayınca yan cümlenin öznesi sanılıyor.

SORU: Sayı aralığında 12 kısa, 340 orta çizgi var. Hangisi kalsın?
```

Bulgu yoksa bunu yaz, liste uzatma.

## 6. Onaylananı uygula

- Kesme, tırnak ve çizgi dönüşümünde önce say, sonra uygula, yeniden say. Bazı düzenleyicilerin bul-değiştir aracı düz ve kıvrık kesmeyi aynı sayar, bunun için kullanma.
- Kaynakça, web adresi ve alıntıyı dönüşümün dışında tut.
- Uyguladıktan sonra taramayı yinele. Yalnız elediğin adaylar kalmalı.
- `en-tr-tashih` kuruluysa onun `degismez_denetle.py` betiğiyle sayıların ve tırnak içlerinin değişmediğini doğrula. Sayı biçimini bilerek düzelttiysen o farklar beklenir.
