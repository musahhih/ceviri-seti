---
name: tr-yazim
description: Türkçe metnin yazımını TDK kurallarına göre denetler ve karar anında sözlüğe danışır; bitişik ayrı yazım, düzeltme işareti, nispet î'si, büyük harf, ekler ve ikili yazımlar için dayanağı tarihiyle kaydeder, bulamadığında uydurmaz. Checks Turkish spelling against the TDK dictionary instead of model memory. Use when the user asks for yazım denetimi, imla kontrolü, TDK'ya göre kontrol, sözlükten bak, bitişik mi ayrı mı, dinî mi dini mi, or when another editing task depends on how a Turkish word is spelled or defined.
license: CC-BY-4.0 (metin), MIT (scripts/)
compatibility: Betikler için Python 3.9 ya da üstü gerekir. sozluk_sor.py sozluk.gov.tr adresine bağlanır, yazim_tara.py bağlanmaz. Betik çalıştırılamazsa sözlüğe tarayıcıdan ya da kullanıcı eliyle bakılır.
metadata:
  version: "0.7.0"
---

# Türkçede yazım denetimi ve sözlüğe danışma

Yapay zekâ yazımı hatırladığını sanır, ama eski baskıyı, yaygın yanlışı ve doğru biçimi birbirine karıştırır. Örnek: uzun süre “unvan” diye yazılan sözcüğün madde başı TDK sözlüğünde artık “ünvan”dır (bakıldı: 24.12.2026). Bu beceride yazım kararını belleğin değil, o gün bakılmış sözlük verir.

## Bağlayıcı kurallar

1. Bakmadığın sözlüğü dayanak gösterme. “TDK'ye göre” yazabilmek için bu işte bakmış ya da kayıtta bulmuş olman gerekir.
2. Bakamadıysan “doğrulanamadı” yaz ve metne dokunma. Benzer sözcükten sonuç çıkarma.
3. “Sözlükte yok” yanlış demek değildir. Önce ekleri at, kökü sor. Terim, özel ad ve yeni türetme sözlükte bulunmayabilir.
4. “Sözlükte var” cümlede doğru demek değildir. Anlamı ve türü de oku: “dini” ile “dinî” ayrı sözcüklerdir.
5. Kitabın kararı sözlükten önce gelir. Sözlük kararla çelişiyorsa yazımı değiştirme, bir kez haber ver.
6. Alıntıya, eser adına ve özel ada sözlük yazımı uygulama.
7. Sözlüğe yalnız sözcük gönder, cümle ya da kitap adı gönderme.
8. Onay almadan dosyayı değiştirme.

## Hangi soruda sözlüğe bakılır

Her sözcüğe bakma. Şunlarda bak:

- Metinde aynı sözcüğün iki yazımı varsa
- Bitişik mi, ayrı mı sorusu kuralla kapanmıyorsa
- Şapka ya da nispet î'si söz konusuysa
- Bir yazımı düzeltmeyi önereceksen: önerdiğin biçimi de sor
- Bir sözcüğün Türkçede o anlama gelip gelmediğinden emin değilsen
- Kaynaktaki sözcüğün beklemediğin bir anlamı olabilirse

Kaynağı soruya göre seç: [hangi soruda hangi sözlük](references/hangi-sozluk.md).

## Akış

### 1. Kararları öğren

Karar dosyasını oku. Yoksa ve metin gerektiriyorsa tek seferde sor: şapka politikası, yayınevinin kılavuzu, özel adlarda izlenen otorite.

### 2. Adayları çıkar

```bash
python3 scripts/yazim_tara.py ceviri.docx
python3 scripts/yazim_tara.py ceviri.docx --sozcukler > sozcukler.txt
```

Betik iki yazımlı sözcükleri, bitişikliği sözcüğe göre değişenleri ve sık yanlışları bulur. Çekimli biçimleri olduğu gibi yazar: listeyi okuyup köke indir, ilgisizleri sil. Betik “de”, “ki”, “mi” ve büyük harf hatalarını göremez, bunları [yazım kurallarıyla](references/yazim-kurallari.md) okuyarak bul.

### 3. Sor

```bash
python3 scripts/sozluk_sor.py --dosya sozcukler.txt --kayit sozluk-kaydi.csv
```

| Sonuç | Ne yap |
|---|---|
| `VAR` | Tür ve anlam cümleye uyuyor mu, bak. “hala” sorusuna “hala” ve “hâlâ” birlikte gelir, cümledekini seç |
| `FARKLI` | `madde` alanındaki yazımı oku. Fark yalnız büyük harf ya da şapka olabilir |
| `GONDERME` | Sözlük başka yazıma gönderiyor: “makina” için “makine”. Gönderilen biçimi öner |
| `YOK` | Kökü, sonra öteki yazımı sor. İkisi de yoksa öneri yazma |
| `ERISILEMEDI` | “Doğrulanamadı” yaz. Israr etme, başlıkları değiştirip tarayıcı taklidi yapma, siteyi tarayıcıda aç ya da kullanıcıdan iste |

Kayıt dosyasını kitabın klasöründe tut. Aynı sözcük ikinci kez sorulmaz, sonraki bölümde de aynı dayanak kullanılır.

### 4. Cümlede karar ver

Aynı görünen her geçişi ayrı oku. “Dini terk etti” ile “dinî tören” aynı bul-değiştire girmez. İkili yazımda hangisinin kalacağı sözlükten açıkça çıkmıyorsa sayılarıyla sor.

### 5. Raporla

```
Yazım: 41 aday, 28 sözcük soruldu, 9 öneri, 2 doğrulanamadı

1. bitişik ayrı · ¶88, ¶140
   Şimdi: iş birliği (4), işbirliği (2)
   Öneri: iş birliği
   Dayanak: TDK Güncel Türkçe Sözlük, madde başı “iş birliği”, 12.03.2027

DOĞRULANAMADI: “kıyıcılaşma” sözlükte yok, kökü var. Metindeki hâliyle bırakıldı.
```

Dayanak satırında kaynağın adı, bulunan biçim ve bakılan tarih olur. Bulgu yoksa bunu yaz, liste uzatma.

### 6. Onaylananı uygula

Yer yer uygula, sözcüğü bütün metinde toptan değiştirme. Yineleneceğini gördüğün kararı `karar-dosyasi` kuruluysa oraya dayanağıyla yaz.

## Öteki becerilerle

Redaksiyon ya da tashih sırasında yazıma ya da sözcük anlamına dayanan bir öneri çıkarsa bu becerideki 3. adımı yalnız o sözcük için uygula. Noktalama için `tr-noktalama` vardır.
