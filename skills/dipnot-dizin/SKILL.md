---
name: dipnot-dizin
description: Çevrilmiş kitapta dipnotları, başlıkları, şekil ve sayfa göndermelerini kaynakla karşılaştırır, dizini Türk alfabesine göre düzenler ve dizgiden sonra dizindeki sayfa numaralarını doğrular. Checks footnotes, headings, cross-references and the index of a translated Turkish book. Use when the user asks for dipnot kontrolü, eksik not, başlık düzeni, dizin hazırlama, dizin sayfa numaraları, or footnote and index checks in a Turkish translation.
license: CC-BY-4.0 (metin), MIT (scripts/)
compatibility: Betikler için Python 3.9 ya da üstü gerekir, ağ erişimi gerekmez. Dizin sayfalarını doğrulamak için dizgi PDF'inin metni gerekir (örneğin pdftotext ile).
metadata:
  version: "0.7.0"
---

# Dipnot ve dizin denetimi

Çeviride en geç bakılan ve en çok hata kalan yerler bunlardır. Cümlelerin diliyle ilgilenme, iskeletin tam ve doğru olmasına bak.

## Bağlayıcı kurallar

1. Eksik notu uydurma ve kendiliğinden çevirme. Kaynaktaki yerini göster, listele.
2. Kaynak yoksa “not eksik” deme, yalnız metnin kendi içindeki tutarsızlığı bildir.
3. Kaynak kitabın dizinindeki sayfa numaralarını çeviriye taşıma. Çevirinin sayfaları farklıdır.
4. Doğrulamadığın sayfa numarasını değiştirme.
5. Dizin metni izler. Bir ad metinde nasıl yazılıyorsa dizinde de öyle yazılır.
6. Onay almadan dosyayı değiştirme.

## Dipnot ve gönderme

1. Notları çıkar ve karşılaştır. İki dosya da Word ise:

   ```bash
   python3 scripts/not_denetle.py ceviri.docx --kaynak kaynak.docx
   ```

   Betik boş notu, metinde göndermesi olmayan notu ve kaynakla tutmayan yerleri listeler. Eşlemeyi notlardaki yıl ve sayfa sayılarına göre yapar, bu yüzden sonuç adaydır. Kaynak yalnız PDF ise bölüm bölüm say ve elle eşle.
2. Her farkı oku ve ayır: düşmüş, birleşmiş, bölünmüş, çevirmen notu ya da yanlış eşleme.
3. Not içinde şunlara bak: *Ibid.* ve kısaltmalar tek biçimde mi, eser adlarının italiği korunmuş mu, çevirmen notu işaretli mi (`çev. notu`)?
4. “Bkz. 4. bölüm”, “Şekil 3”, “s. 120” gibi göndermelerin hedefini bul. Kaynağın sayfasını gösteren gönderme dizgiden sonra yenilenmelidir, işaretle.
5. Başlıkları kaynakla yan yana diz. Eksik başlığı, atlanan düzeyi ve İçindekiler'le uyuşmayanı listele.

## Dizin, dizgiden önce

1. Kaynak dizini girintileriyle al. Sayfa numaralarını sil, madde ve alt madde yapısını koru.
2. Maddeleri karar dosyasındaki ya da metindeki biçimle yaz. İkisinde de yoksa sor.
3. “see” yerine “bkz.”, “see also” yerine “ayrıca bkz.” yaz.
4. Türk alfabesine göre sırala. Baştaki “el-” takısını sıralamada sayma.
5. Metinde bulunmayan maddeyi araştır. Yazımı farklı olabilir, madde gereksiz olabilir ya da o paragraf çeviride düşmüş olabilir. Sonuncusu önemlidir.
6. Denetle:

   ```bash
   python3 scripts/dizin_denetle.py dizin.txt
   ```

   Dosyada satır başına bir madde bulunur, alt madde girintiyle yazılır: `Değirmen, 12, 45-47`.

## Dizin, dizgiden sonra

1. Dizgi PDF'ini sayfa sonlarını koruyarak metne çevir (`pdftotext -layout kitap.pdf kitap.txt`).
2. Basılı sayfa ile PDF sayfası arasındaki farkı bul. PDF'in 15. sayfasında 1 yazıyorsa fark 14'tür.
3. Bütün maddeleri doğrula:

   ```bash
   python3 scripts/dizin_denetle.py dizin.txt --kitap kitap.txt --fark 14
   ```

4. Betiğin bulamadığı her çift için sayfayı oku. Çekim, satır sonunda bölünme ya da farklı anlatım aramayı kaçırabilir. Karar: doğru, komşu sayfa, yanlış ya da belirsiz.
5. Örneklemle yetinme. Seyrek hata örneklemde görünmez.
6. Hatalar hep aynı yönde bir sayfa kayıyorsa tek tek düzeltme, kaymanın başladığı yeri bul.
7. Dizgi değişirse doğrulamayı baştan yap.

## Rapor

```
Not: kaynak 48, çeviri 47 · Dizin: 312 madde, 890 madde-sayfa çifti, 6 sorun

1. DÜŞMÜŞ NOT · 3. bölüm
   Kaynak: 12. not, “See the harbour accounts for 1871, 44.”
   Çeviri: karşılığı yok, 11. nottan sonra gelmeli
2. KOMŞU SAYFA
   Dizin: Değirmen, 45 · Metinde: 46
```

Sonunda karar bekleyenleri ve bakılamayan yerleri ayrı listele.
