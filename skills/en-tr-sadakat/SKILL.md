---
name: en-tr-sadakat
description: Türkçe çeviriyi İngilizce kaynağıyla karşılaştırıp yalnız anlam sadakatine bakar; atlama, ekleme, ters anlam, olumsuzluk, kesinlik derecesi, sayı, tarih, özne ve gönderim hatalarını alıntılı liste olarak verir, üslup önermez ve düzeltme yapmaz. Checks an English-to-Turkish translation for accuracy only. Use when the user asks for sadakat kontrolü, kaynakla karşılaştırma, “atlama var mı”, “anlam kayması var mı”, or an accuracy, omission or fidelity check of a Turkish translation.
license: CC-BY-4.0 (metin), MIT (scripts/)
compatibility: Betik için Python 3.9 ya da üstü gerekir, ağ erişimi gerekmez. Betik çalıştırılamazsa beceri yalnız okuyarak uygulanabilir.
metadata:
  version: "0.5.0"
---

# Sadakat denetimi

Tek soru var: Kaynağın söylediği çeviride söyleniyor mu? Akıcı bir cümle yanlış olabilir, kötü Türkçeli bir cümle doğru olabilir. Türkçenin güzelliği bu denetimin konusu değildir.

Redaksiyonu yapan oturum kendi kurduğu cümleyi doğru sayma eğilimindedir. Mümkünse bu denetimi yeni bir oturumda, redaksiyondan sonra ve son tashihten önce yap.

## Bağlayıcı kurallar

1. Kaynak metin yoksa denetim yapma, “kaynak verilmedi” de.
2. Her bulguda hem kaynaktan hem çeviriden alıntı ver. Alıntılayamadığını yazma.
3. Düzeltme önerme, yalnız farkı söyle: “Kaynakta şu var, çeviride yok.”
4. Türkçenin gerektirdiği yeniden kurmayı bulgu sayma: bölünen ya da birleşen cümle, etkene dönen edilgen, yer değiştiren öge. Bilgi kaybı yoksa geç.
5. Projenin bilinçli kararlarını bulgu diye getirme.
6. Kaynağın kendi hatasını ayrı listeye yaz.
7. Okumadığın yer için hüküm verme. Okuyamadığını “bakılamayan” diye bildir.

## Akış

1. **Adayları çıkar.** Metin hizalıysa iki sütunlu dosya yap ve çalıştır:

   ```bash
   python3 scripts/sadakat_adaylari.py metin.tsv
   ```

   Betik taşınmayan sayıları, yanlış ayları ve beklenenden çok kısa ya da uzun birimleri listeler. Her adayı kaynakta kontrol et: gerçek, yanlış alarm ya da bilinçli karar.
2. **Paragraf paragraf oku.** Bir kaynak paragrafını karşılığıyla yan yana koy. Her kaynak cümlesinin çevirideki yerini göster. Gösteremediğin cümle bulgudur. Kısa birimlerle çalış, bütün bölümü bir kerede okuyup genel hüküm verme.
3. **Riskli sözleri yeniden tara.** [risk-siniflari.md](references/risk-siniflari.md) listesindeki sözleri kaynak paragrafında bul, her birinin karşılığını göster. En kolay kaçan tür, tek sözcüklük çekinceler ve sıklık zarflarıdır.
4. **Bekleyen düzeltmelere bak.** Dosyada henüz kabul edilmemiş öneri varsa, onun da anlam ekleyip eklemediğini denetle.
5. **Raporla.**

## Rapor

```
Okunan: 18 kaynak paragrafı, 19 çeviri paragrafı
Bulgu: 1 kesin, 0 şüpheli · Betik adayı: 3 (1 gerçek, 2 yanlış alarm) · Bakılamayan: yok

1. OLUMSUZLUK · yüksek · kesin
   Yer: 4. paragraf, 2. cümle
   Kaynak: The baker hardly ever refused credit
   Çeviri: Fırıncı veresiyeyi çoğu kez reddederdi
   Fark: Kaynakta reddetmediği söyleniyor, çeviride reddettiği.
```

Kodlar: ATLAMA, EKLEME, TERS ANLAM, OLUMSUZLUK, KESİNLİK, SAYI, ÖZNE, ZAMAN, BAĞLAÇ, ALINTI, SÖZCÜK ANLAMI.

Önem: yüksek (olgu değişiyor), orta (ayrıntı kayboluyor), düşük (nüans).

Bulgu yoksa “bulgu yok” de ve okuduğun paragraf sayısını yine yaz. Kaynağın kendi hatalarını sonda ayrı ver.
