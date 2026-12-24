# Musahhih — Araç Yönergesi

Bu depo, İngilizceden Türkçeye çeviriyi yayına hazırlamak için sekiz modüler beceri içerir. Kuralları, katalogları ve betikleri burada yineleme; görev geldiğinde yalnızca ilgili becerinin `SKILL.md` dosyasını ve onun yönlendirdiği `references/`, `scripts/` veya `assets/` dosyalarını oku.

## Beceriler

| Görev | Beceri dosyası |
|---|---|
| Doğru ama çeviri kokan cümleyi kaynağa göre yeniden kurma (redaksiyon) | [en-tr-redaksiyon](skills/en-tr-redaksiyon/SKILL.md) |
| Son okuma: anlam, eşdizim, derece/olasılık, çeviri kokusu, yazım | [en-tr-tashih](skills/en-tr-tashih/SKILL.md) |
| Yalnız anlam sadakati: atlama, ekleme, sayı, tarih, olumsuzluk | [en-tr-sadakat](skills/en-tr-sadakat/SKILL.md) |
| Yazım: bitişik ayrı, şapka, nispet î’si, büyük harf, TDK sözlüğüne danışma | [tr-yazim](skills/tr-yazim/SKILL.md) |
| Noktalama: virgül, kesme, tırnak, çizgi, sayı biçimi | [tr-noktalama](skills/tr-noktalama/SKILL.md) |
| Dipnot, başlık, gönderme ve dizin denetimi | [dipnot-dizin](skills/dipnot-dizin/SKILL.md) |
| Terim, yazım kararları ve bölüm durumu tutma | [karar-dosyasi](skills/karar-dosyasi/SKILL.md) |
| Kabul/ret kararlarını kaydetme ve kalıp adayı çıkarma | [kalip-kaydi](skills/kalip-kaydi/SKILL.md) |

## Depo kuralları

- Yazım ya da sözcük anlamı üzerine bir önerinin dayanağı bakılmış bir sözlüktür. Bakılamadıysa “doğrulanamadı” yaz, bellekten “TDK’ye göre” deme.
- Onay almadan çeviri dosyalarını değiştirme.
- [hata-kaliplari.md](skills/en-tr-tashih/references/hata-kaliplari.md) dosyasını elle düzenleme; `araclar/denetle.py` tarafından üretilir.
- Depo içinde değişiklik yaptıktan sonra `python3 araclar/denetle.py` ve `python3 araclar/sinama.py` komutlarını çalıştır.
