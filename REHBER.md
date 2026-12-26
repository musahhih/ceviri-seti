# Yapay zekâyla çevrilen kitabı yayına hazırlama

Bu rehber çevirmen ve editör içindir. Yapay zekâ bir kitabı kısa sürede çevirebilir. Zaman alan, çevirinin doğru ve tutarlı olduğundan emin olmaktır.

## Başlamadan önce

1. **İzin.** Metni bir yapay zekâ hizmetine yüklemeden önce yayınevine ya da hak sahibine sorun ve cevabı yazılı alın. Hizmetin metni saklayıp saklamadığına, eğitimde kullanıp kullanmadığına bakın.
2. **Bildirim.** Yapay zekânın hangi aşamada kullanıldığını yayınevine söyleyin. Kitapta belirtilip belirtilmeyeceğine sözleşmeye bakarak birlikte karar verin.
3. **Yedek.** Özgün dosyayı ayrı tutun, yalnız bir çalışma dosyası üzerinde ilerleyin.
4. **Örnek bölüm.** Uzun işte önce tek bölümü bitirin. Müdahalenin ölçüsünü orada görün, sonra devam edin.

## Aşamalar

| Aşama | Soru | Kullanılacak | Sizin kararınız |
|---|---|---|---|
| 1. Hazırlık | Kim için, hangi kurallarla? | [karar-dosyasi](skills/karar-dosyasi/SKILL.md) | Yazım, ad ve terim kuralları |
| 2. Çeviri | | [Kısa istem](CEVIRMEN-ISTEMI.md) ya da kendi aracınız | Örnek bölümün onayı |
| 3. Redaksiyon | Türkçe mi? | [en-tr-redaksiyon](skills/en-tr-redaksiyon/SKILL.md) | Cümle değişikliklerinin onayı, sonda [kalıp seyreltme](skills/en-tr-redaksiyon/references/kalip-seyreltme.md) |
| 4. Sadakat | Kaynağın dediğini diyor mu? | [en-tr-sadakat](skills/en-tr-sadakat/SKILL.md) | Bulguların düzeltilmesi |
| 5. Tashih | Yanlış kaldı mı? | [en-tr-tashih](skills/en-tr-tashih/SKILL.md) | Önerilerin kabulü ya da reddi |
| 6. Yazım ve noktalama | Yazım sözlüğe uyuyor mu, İngilizcenin noktalaması kalmış mı? | [tr-yazim](skills/tr-yazim/SKILL.md), [tr-noktalama](skills/tr-noktalama/SKILL.md) | Şapka, kesme, çizgi ve tırnak tercihleri |
| 7. Dipnot ve dizin | Not düşmüş mü, sayfalar doğru mu? | [dipnot-dizin](skills/dipnot-dizin/SKILL.md), dizgiden önce ve sonra | Eksik notlar, madde yazımı |
| 8. Son okuma | Okur nerede takılır? | Siz, mümkünse metni ilk kez gören biri | Baskı onayı |

Sadakat denetimi redaksiyondan sonra gelir, çünkü cümleyi güzelleştiren düzeltme anlamı da değiştirebilir. Her aşamayı yeni bir oturumda yapın: model kendi yazdığını doğru sayma eğilimindedir.

Her aşamada verdiğiniz kabul ve ret kararlarını [kalip-kaydi](skills/kalip-kaydi/SKILL.md) ile saklayın. Sonraki bölümde aynı gereksiz öneriler yeniden gelmez.

## İnsana kalan

- Her değişikliğin onayı. Modelin “kesin” dediği de buna dahildir.
- Özel adların ve terimlerin kaynağından doğrulanması. Model olmayan bir dayanak uydurabilir. “TDK’ye göre” diyorsa hangi madde başına, hangi gün baktığını sorun.
- Dizgiden sonra betiğin bulamadığı dizin sayfalarının okunması. Kaynak kitabın dizinindeki sayfa numaraları çeviride geçerli değildir.

## Yanlış beklentiler

- Bu denetimlerden geçen metin “insan çevirisi” olmaz ve öyle sunulmamalıdır.
- “Bulgu yok” sonucu metnin kusursuz olduğunu göstermez, yalnız bu denetimde bir şey bulunmadığını söyler.
- Bir metnin yapay zekâ ürünü olduğu buradaki kalıplarla kanıtlanamaz. İnsan çevirmenler de aynı hataları yapar.
