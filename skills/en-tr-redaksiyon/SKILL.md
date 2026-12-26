---
name: en-tr-redaksiyon
description: Doğru ama çeviri kokan Türkçe metni İngilizce kaynağına bakarak cümle düzeyinde yeniden kurar; anlamı, terimleri ve çevirmenin sesini korur. Revises an accurate but unnatural English-to-Turkish translation sentence by sentence, checked against the source. Use when the user asks for redaksiyon, çeviri kokusunu almak, akıcı ya da doğal hâle getirmek, makine çevirisini düzeltmek, kitap genelinde yinelenen kalıpları seyreltmek, or to make a Turkish translation read naturally.
license: CC-BY-4.0 (metin ve tablolar), MIT (scripts/)
compatibility: Betik için Python 3.9 ya da üstü gerekir, ağ erişimi gerekmez. Betik çalıştırılamazsa beceri yalnız okuyarak uygulanabilir.
metadata:
  version: "0.8.0"
---

# İngilizceden Türkçeye çeviride redaksiyon

Cümleyi yeniden kurabilirsin, anlamını değiştiremezsin. Amaç metni süslemek değil, İngilizce kuruluşu Türkçe kuruluşa çevirmektir.

Tashihte doğru cümleye dokunulmaz. Redaksiyonda doğru ama tuhaf cümle yeniden kurulur. Bu yüzden her değişiklik kaynağa bakılarak doğrulanır.

## Bağlayıcı kurallar

1. Kaynak yoksa redaksiyon yapma. Kullanıcıya yalnız son okuma öner.
2. Terimleri ve özel adları değiştirme. Tutarsızlık görürsen listele.
3. Kaynakta olmayan bilgi, bağlaç, vurgu ya da duygu ekleme. Var olanı atma.
4. Olasılık, derece, olumsuzluk, sayı ve zaman aynen kalır.
5. Sözcüğü yalnız eş anlamlısıyla değiştirme. Bir sözün “kalıp” olması yetmez: anlamı kaydırdığını, birleşimin bozuk olduğunu ya da yerleşik bir karşılığın var olduğunu göster.
6. Yazarın üslubunu düzleme. Uzun ya da yinelemeli cümle yazarın seçimiyse kalır.
7. Doğrudan alıntılarda, başka bir Türkçe yayından alınmış metni değiştirme.
8. Paragraf düzeyindeki değişikliği uygulama, not olarak öner.
9. Onay almadan dosyayı değiştirme.

## Müdahale ölçüsü

İşe başlamadan sor. Uzun metinde bir bölümü örnek olarak bitir ve ölçüyü orada onaylat.

| Ölçü | Değişen |
|---|---|
| Hafif | Yanlış anlaşılan cümle, sözcüğü sözcüğüne çevrilmiş deyim, bozuk birleşim |
| Orta | Bunlara ek olarak İngilizce kalan cümle kuruluşu ve boş fiiller |
| Tam | Her cümle kaynakla okunur, gerekiyorsa yeniden kurulur |

Seçilen ölçü yüzünden bırakılan sorunların sayısını rapora yaz.

## Akış

Bölüm bölüm, 30-40 paragraflık parçalarla çalış.

1. **Kaynağı oku**, sonra çeviriyi. Anlam hatası görürsen ayrı listele, üslup düzeltmesi gibi sunma.
2. **Deyim ve adları tara.** Metin hizalıysa:

   ```bash
   python3 scripts/deyim_ad_tara.py metin.tsv
   ```

   Betik harfî çevrilmiş deyimleri ve İngilizceden geri çevrilmiş yerleşik adları sorar. Tablolar: [deyimler.csv](references/deyimler.csv), [yerlesik-adlar.csv](references/yerlesik-adlar.csv). İslam ilimleri metninde `--baglam islam` ekle.
3. **Birleşimleri oku.** Yan yana gelen iki sözcük Türkçede birlikte kullanılıyor mu, yoksa İngilizce bir birleşimin parçaları mı?
4. **Cümle kuruluşuna bak:** [ceviri-izleri.md](references/ceviri-izleri.md).
5. **Yeniden kur.** En küçük değişiklikle çözülüyorsa orada dur. Kaynaktaki sözcüğün anlamından ya da Türkçe karşılığın o anlama geldiğinden emin değilsen sözlüğe bak, `tr-yazim` kuruluysa [hangi soruda hangi sözlük](../tr-yazim/references/hangi-sozluk.md) tablosunu izle.
6. **Kaynağa dön.** Her yeni cümle için sor: Kim yaptı, ne kadar kesin, olumsuzluk ve sayı aynı mı, bir şey eklendi ya da düştü mü? Geçemeyen öneriyi geri çek.
7. **Kaynaksız oku.** Yeni cümlede sözcük yinelemesi, bozulan bağ ya da ton farkı var mı?

Çok öneri çıkarsa ilk 30-40 tanesini gönder ve kararları bekle. Kullanıcının sık reddettiği türü sonraki önerilerden çıkar.

## Bütün bölümler bitince

Kitap ya da uzun metinde redaksiyon, [kalıp seyreltme](references/kalip-seyreltme.md) geçişi yapılmadan kapanmaz. Bölüm içinde göze batmayan ama kitaba yayılmış kalıpları kaynaktaki karşılıklarıyla kıyaslar, üst üste binmiş yapıları ve yüklemi çok uzakta kalan cümleleri listeler:

```bash
python3 scripts/yayilma_tara.py ceviri.docx --kaynak kaynak.txt --ozet
```

Çok geçmek tek başına sorun değildir: yazar da yineliyorsa dokunma. Toplu değiştirme yapma, her yeri kaynağıyla oku. Tek bölümlük işte de aynı sayımı o bölümde yap.

## Öneri biçimi

```
Yer: 2. paragraf, 1. cümle
Kaynak: The decision to close the ferry was taken by the harbour board in March.
Mevcut: Feribotu kapatma kararı mart ayında liman kurulu tarafından alındı.
Öneri: Liman kurulu mart ayında feribotu kapatmaya karar verdi.
Neden: Yapan belli, tarafından gereksiz. Kararı özneye bağlamak cümleyi kısaltıyor.
Anlam: aynı
```

Cümle bölündüyse, birleştirildiyse ya da özne değiştiyse bunu “Anlam” satırında açıkla.

## Rapor

1. Bölümde yinelenen sorunlar, her birinden bir örnek ve kaç kez geçtiği.
2. Cümlenin bölündüğü, birleştirildiği ya da öznesinin değiştiği yerler.
3. Paragraf düzeyindeki öneriler.
4. Terim ve ad tutarsızlıkları.
5. Ölçü gereği bırakılan sorun sayısı.
6. Kalıp seyreltme tablosu: kalıp, çevirideki ve kaynaktaki sayı, sonraki sayı. Yapılmadıysa redaksiyonu bitmiş gösterme, neden yapılmadığını yaz.

Redaksiyondan sonra sadakat denetimi yapılmalıdır, mümkünse yeni bir oturumda. Kuruluysa `en-tr-sadakat` becerisini öner.
