# Ölçüm

Soru: Beceri, aynı modelin aynı metinde daha çok gerçek hata bulmasını sağlıyor mu ve bunu daha çok yanlış alarm vermeden yapıyor mu?

[sinama-seti.jsonl](sinama-seti.jsonl) dosyasında 24 kısa çift var: 14 kusurlu, 10 temiz. Temizlerin bir bölümü bilerek tuzaktır, tarayıcı onlarda da soru üretir. Cümleler katalogdaki örneklerle aynı değildir, ama aynı kalıpları sınar. Bu yüzden sonuç katalog dışındaki hatalar için bir şey söylemez.

## Yöntem

1. Modele `en` ve `tr` alanlarını ver, `etiket` ve `beklenen` alanlarını verme.
2. İki kol koş: (A) yalnız “bu çeviriyi denetle, yalnız gerçek hataları yaz”, (B) aynı istem ve beceri.
3. Her kolu yeni oturumda en az üç kez yinele.
4. Say: kusurlularda doğru bulgu, temizlerde yanlış alarm.

Beceri ancak yakalama artıyor ve yanlış alarm artmıyorsa işe yarıyor sayılmalıdır.

## Kullanıcı kanıtı

[kanit.jsonl](kanit.jsonl) her kalıbın kaç kez kabul ve reddedildiğini gönderen başına tutar. İlk satırlar (`d01`) tek bir editörün bir kitaptaki 177 kararından geldi. Kararlar kalıplara tarayıcıyla sonradan eşlendi ve kalıpların bir bölümü zaten bu kararlardan çıktı. Bu yüzden bağımsız kanıt sayılmaz.

## Sıradaki deneme

Yukarıdaki set becerinin öğrettiğini sınar. Yararı göstermek için katalogdan bağımsız metin gerekir. Bu deneme henüz yapılmadı:

1. **Ayrı metin.** Kalıplar çıkarılırken kullanılmamış, kullanım izni olan gerçek çeviriler seç. Metni gördükten sonra kataloğu değiştirme.
2. **Üç grup.** Kusurlu birimler, temiz birimler ve değişmemesi gerekenler (sayı, ad, alıntı). Sonuçları ayrı ver, tek puanda toplama.
3. **Eşli ve kör.** Aynı model ve ayarla becerili ve becerisiz koş. Çıktıları karışık sırayla, kolu belirtmeden değerlendirt.
4. **En az iki okur.** Anadili Türkçe olan iki editör ayrı ayrı baksın. Anlaşmazlığı gizleme, sayısını yaz.
5. **Beş ölçüt, 1-5 puan.** Anlam korunmuş mu, bulgu gerçek mi, öneri doğal Türkçe mi, metnin türüne uyuyor mu, gereksiz değişiklikten kaçınılmış mı.
6. **Koşu kaydı.** Model, tarih, araç, istem, beceri sürümü ve koşu sayısı.

Sadakat becerisi için ayrıca hataları bilinen bir metin gerekir: temiz bir çeviriye atlama, sayı ve olumsuzluk hataları yerleştir, kaçının bulunduğunu say.

## Sonuçlar

Bu ölçüm 0.1.0 sürümündeki 39 kalıpla yapıldı. Sonradan eklenen 14 kalıp ölçülmedi.

23 Aralık 2026, beceri sürümü 0.1.0, Claude Opus 5.6, kol başına üç koşu ([ham sonuç](sonuclar.json)). Birimler karışık sırayla ve etiketsiz verildi.

| Kol | Yakalanan (14 kusurlu) | Yanlış alarm (10 temiz) |
|---|---|---|
| A, becerisiz | 12, 12, 13 | 0, 0, 1 |
| B, beceriyle | 14, 14, 14 | 0, 0, 0 |

Bu sonuç becerinin işe yaradığını kanıtlamaz:

- Set kolaydır. Model beceri olmadan da kusurların çoğunu buldu, farka yer kalmadı.
- Farkı iki birim yaratıyor: bölünen cümlede olasılık kaybı ve “çarpıcı biçimde yükseldi”. İkisinin de kalıbı katalogda var, yani beceri burada kendi öğrettiğini sınıyor.
- Tek yanlış alarm tartışmalıdır: *the same dynamic … the second trial* biriminde model “dinamik” sözünün yanında *trial* → “duruşma” seçimini de haklı sayılabilecek bir gerekçeyle eleştirdi.
- Gerçek bir metinde ve daha küçük modellerde deneme yapılmadı.
