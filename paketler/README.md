# Alan paketleri

Ortak katalog her metinde işe yarayan az sayıda kalıp içindir. Yalnız bir alanda geçerli kalıplar burada, alan başına bir dosyada durur: `tarih.jsonl`, `hukuk.jsonl`, `tip.jsonl`, `edebiyat.jsonl`. Henüz paket yok.

Kullanıcı yalnız işine yarayanı açar:

```bash
python3 skills/en-tr-tashih/scripts/ipucu_tara.py metin.tsv --ek paketler/hukuk.jsonl
```

- Alanlar ortak katalogla aynıdır, `araclar/denetle.py` ikisini de sınar.
- Dosya başına en çok 60 etkin kalıp olur.
- Birden çok alanda onaylanan kalıp ortak kataloğa taşınır.
- Yeni bir paket, onu üstlenen bir editör olduğunda açılır.
