---
name: en-tr-tashih
description: İngilizceden Türkçeye çevrilmiş bir metni kaynağıyla karşılaştırarak son okumadan geçirir; derece ve olasılık kaymalarını, oturmayan eşdizimi, yanlış anlamı ve çeviri kokan kuruluşları bulur, doğru cümleye dokunmaz. Proofreads English-to-Turkish translations against the source. Use when the user asks for tashih, son okuma, çeviri kontrolü, or to review, proofread or check a Turkish translation, including AI translations.
license: CC-BY-4.0 (metin), MIT (scripts/)
compatibility: Betik için Python 3.9 ya da üstü gerekir, ağ erişimi gerekmez. Betik çalıştırılamazsa beceri yalnız okuyarak uygulanabilir.
metadata:
  version: "0.9.0"
---

# İngilizceden Türkçeye çeviride tashih

Var olan çeviriyi denetle, yeniden çevirme. Az ama kesin bulgu, uzun bir öneri listesinden iyidir: yanlış alarm hem çevirmenin sesini bozar hem gerçek hatayı gizler.

## Bağlayıcı kurallar

1. Doğru cümleye dokunma. “Ben olsam başka söylerdim” bulgu değildir.
2. Tek gerekçesi eş anlamlı sözcük olan öneri yazma (neden/sebep, tüm/bütün, cevap/yanıt).
3. Her bulguya dayanak göster: kaynak cümle, TDK, kurumun kendi kullanımı ya da projenin kararı.
4. Kaynak yoksa anlam hatası hükmü verme. “Türkçede belirsiz” de, “çeviri yanlış” deme.
5. Kaynağın kendi hatasını çeviri hatası sayma, ayrı listele.
6. Yazımı ve özel adı bellekten düzeltme. Yazım önerisinden önce sözlüğe bak ve baktığın günü yaz, `tr-yazim` kuruluysa onun sorgusunu kullan. Bakamadığını “doğrulanamadı” diye bırak.
7. Metindeki sözcüğü tek başına yasaklama. Aynı sözcük bir yerde hata, başka yerde doğrudur.
8. Bilgi ekleme, kesinliği değiştirme. Kaynakta olmayan sayı, ad, tarih ya da neden yazma. Eksik görünen bilgiyi tamamlama, sor.
9. Onay almadan dosyayı değiştirme. Önce raporu ver.

## Çalışma biçimi

Kullanıcı söylemediyse “tam denetim” uygula ve hangisini uyguladığını ilk satırda yaz.

| Biçim | Ne yapılır | Ne yapılmaz |
|---|---|---|
| Yalnız yazım | Harf, ek, noktalama, yinelenen ya da düşen sözcük | Üslup ve sözcük önerisi |
| Tam denetim | Aşağıdaki akışın tamamı | Yeniden çeviri |
| Uygulama | Onaylanan öneriler dosyaya işlenir, sonra değişmezlik denetimi koşulur | Onaylanmamış değişiklik |

Yalnız anlam denetimi isteniyorsa ve kuruluysa `en-tr-sadakat`, yalnız yazım isteniyorsa `tr-yazim`, yalnız noktalama isteniyorsa `tr-noktalama` becerisini kullan.

## Akış

1. **Tanı.** Kaynak var mı, projenin terim listesi ve yazım kararları var mı, bak. Projenin kararı bu dosyadaki her tercihten üstündür. Yazım tercihleri için: [karar-kurallari.md](references/karar-kurallari.md).
2. **Koru.** Doğrudan alıntıları, eser adlarını, künyeleri, URL'leri ve arşiv kodlarını ayır. Bunlara arama sonucu diye dokunma.
3. **Anlamı oku.** Her birimde önce kaynağa bak: Kim yaptı? Oldu mu, olabilir mi, iddia mı? Olumsuzluk nereye bağlı? Sayı, tarih ve derece aynı mı? Atlanan ya da eklenen bir şey var mı?
4. **İpuçlarını tara.** Kaynak ve çeviri hizalıysa iki sütunlu bir dosya yap ve çalıştır:

   ```bash
   python3 scripts/ipucu_tara.py metin.tsv
   ```

   Kişisel kalıplar ya da alan paketi varsa `--ek kisisel.jsonl` ekle. Her satır bir sorudur, bulgu değildir. Kaynak cümle sorunu doğrulamıyorsa geç. Betik çalışmıyorsa [hata-kaliplari.md](references/hata-kaliplari.md) dosyasındaki soruları kullan.
5. **Türkçeyi oku.** Betiğin göremediği yapısal kalıplara bak: yanlış kişiyi gösteren “onu”, boş “Bu durum”, yapan belliyken “tarafından”, bölünen cümlede kaybolan olasılık.
6. **Ele.** Her öneriyi [dokunma.md](references/dokunma.md) ile sına. Geçemeyeni sil.
7. **Raporla.** Önem sırasıyla yaz: anlam, sayı ve ad, kesin yazım hatası, eşdizim ve kalıp, tutarlılık. Bulgu yoksa “bulgu yok” de.

## Bulgu biçimi

```
Yer: 3. paragraf, 2. cümle
Kaynak: He barely glanced at the contract
Mevcut: sözleşmeye güçlükle göz attı
Öneri: sözleşmeye ancak şöyle bir göz attı
Dayanak: barely burada bakışın kısalığını bildiriyor, çaba değil
Önem: orta
Güven: kesin
```

En küçük müdahaleyi öner: cümleyi değil, sorunlu sözü değiştir.

- **Önem:** yüksek (olgu değişiyor), orta (ayrıntı kayboluyor ya da cümle yanlış anlaşılabiliyor), düşük (yalnız doğallık). İpucunun `kusur` alanı `mekanik` ise önem en çok düşüktür: çeviri yanlış değildir, metnin türüne uyuyorsa bırak.
- **Güven:** kesin (dayanağı gösterilebiliyor), sorulacak (karar editörün). Emin olmadığını kesin diye yazma.

## Uygulama

1. Yalnız onaylanan önerileri işle, özgün dosyayı sakla.
2. Eski ve yeni metni düz metin olarak kaydedip karşılaştır:

   ```bash
   python3 scripts/degismez_denetle.py eski.txt yeni.txt
   ```

   Betik değişen sayıları, adresleri, tırnak içlerini ve görünmez karakterleri listeler. Her satır ya onaylanmış bir düzeltmeye karşılık gelmeli ya da geri alınmalıdır.
3. Özel adları betik denetlemez, değişen cümlelerde kendin bak.
4. Reddedilen öneriyi kaydet ve sonraki turda yeniden sunma.

## Uzun metin

Bölüm bölüm çalış. Her bölümün sonunda nerede kalındığını, açık soruları ve alınan kararları yaz. Yeni bir karar bitmiş bölümleri de ilgilendiriyorsa yalnız o karar için geri dön. Kayıt için kuruluysa `karar-dosyasi` becerisini kullan.

## Aşırı düzeltme belirtileri

Şunlardan birini görüyorsan dur ve önerileri yeniden ele:

- Önerilerin çoğu düşük önemde ya da bütün cümleyi yeniden yazıyor.
- Aynı sözü her yerde aynı yeni sözle değiştiriyorsun. Eski kalıbın yerine yenisini koyuyorsun.
- Yerleşik bir sözcüğü yalnız yabancı kökenli diye değiştiriyorsun.
- Yazarın bilerek kurduğu yinelemeyi ya da devrik cümleyi düzeltiyorsun.
