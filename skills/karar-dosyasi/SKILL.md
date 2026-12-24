---
name: karar-dosyasi
description: Kitap ya da uzun metin çevirisinde alınan terim, ad, yazım ve üslup kararlarını, bölüm durumunu ve açık soruları kalıcı dosyalarda tutar; yeni oturumun kaldığı yerden ve aynı kararlarla sürmesini sağlar. Keeps a decision log, term list and progress ledger for a long translation or editing project. Use when the user starts or resumes a book-length translation or editing job, records a term or style decision, or asks for karar dosyası, terim listesi or tutarlılık.
license: CC-BY-4.0
metadata:
  version: "0.5.0"
---

# Karar dosyası

Yapay zekâ önceki oturumu hatırlamaz, uzun bir metinde kendi seçimini de unutabilir. Kitap boyunca tutarlılık belleğe değil dosyaya dayanmalıdır.

## Dosyalar

İşe başlarken [assets](assets/) klasöründeki şablonları projeye kopyala. Var olan dosyanın üstüne yazma.

| Dosya | Ne tutar |
|---|---|
| [karar-dosyasi.md](assets/karar-dosyasi.md) | Eser, okur, ses, yazım tercihleri, dokunulmayacaklar ve tarihli kararlar |
| [terimler.csv](assets/terimler.csv) | Kaynak terim, karşılığı, izin verilen ve kullanılmayan biçimler |
| [kapsam-defteri.md](assets/kapsam-defteri.md) | Hangi bölüm hangi aşamada |
| [acik-sorular.md](assets/acik-sorular.md) | Kullanıcının kararını bekleyen konular |

## Kurallar

1. **Kararı kullanıcı verir.** Sen seçenek ve öneri sunarsın. Onaylanmamış tercihi karar diye yazma, açık sorulara koy.
2. **Karar silinmez.** Değişirse yeni satır açılır ve `yerine geçer: K-004` yazılır. Eski satır geçersizdir ama durur.
3. **Gerekçe zorunludur.** Aylar sonra çıkan yeni bir örneğin karara girip girmediğini yalnız gerekçe söyler.
4. **Reddedilen yer kaydedilir.** Kullanıcı kararın bir yerde uygulanmasını istemediyse `istisna:` yazılır ve o yer yeniden önerilmez.
5. **Yeni karar geriye işler.** Bitmiş bölümler “yeniden bakılacak” olur ve yalnız o karar için taranır.
6. **Karar her şeyin üstündedir.** Sözlük, kılavuz ve metinde baskın olan biçim karardan sonra gelir.

## Oturum başında

1. Dört dosyayı oku. Eksik varsa söyle.
2. Tek cümleyle durumu bildir: hangi bölüm, hangi aşama, kaç açık soru.
3. Geçersiz kılınmış kararları ele, yalnız yürürlüktekilere uy.

## Oturum sonunda

1. Alınan kararları ve reddedilen önerileri işle.
2. Kapsam defterini güncelle. Okunmayan yeri bitmiş gösterme.
3. Açık soruları, her birine bir öneri ekleyerek yaz.

## İşe başlarken sorulacaklar

Metinden anlaşılanı sorma. En çok dört soruyu bir arada sor ve her birine metinden örnek ver:

- Yazım kılavuzu hangisi, yayınevinin ayrı kuralı var mı?
- Özel adlarda hangi kaynak izlenecek, çeviri yazı işaretleri kullanılacak mı?
- Müdahale ne kadar olsun: yalnız yanlışlar mı, doğallık da mı?
- Dokunulmayacak bir şey var mı: alıntılar, yazarın bilerek kullandığı biçimler, belli terimler?
