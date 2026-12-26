# Kalıp seyreltme: kitap geneli son geçiş

Bölüm bölüm çalışırken her cümle tek başına doğru görünür. Aynı kalıbın kitapta elli kez geçtiği, üst üste binmiş yapıların okuru yorduğu ancak bütüne bakınca anlaşılır. Bu geçiş redaksiyonun sonunda, bütün bölümler bittikten sonra yapılır ve atlanmaz.

## Sıklık tek başına kanıt değildir

Yazar da kendini yineler. Ölçü, çevirinin kaynaktan **ne kadar fazla** yinelediğidir.

| Çeviride | Kaynakta | Karar |
|---|---|---|
| “söz konusu” 40 kez | *in question, at issue* toplam 8 kez | Çoğunu çeviri eklemiş. Her yeri oku |
| “bir tür” 50 kez | *a kind of, a sort of* toplam 120 kez | Yazarın sözü. Dokunma |
| “bununla birlikte” 60 kez | *however, nevertheless* toplam 65 kez | Sayı yazarın. Yalnız yığıldığı paragraflara bak |

## Tara

```bash
python3 scripts/yayilma_tara.py ceviri.docx --kaynak kaynak.txt --ozet
python3 scripts/yayilma_tara.py ceviri.docx --kaynak kaynak.txt > adaylar.jsonl
```

Hizalama gerekmez, ama iki dosya da kitabın aynı kısmını kapsamalıdır. Birinde dizin ve kaynakça varsa ötekinde de olsun.

| `tur` | Ne bulur | Nasıl okunur |
|---|---|---|
| `yayilma` | Kaynaktaki karşılıklarından en az bir buçuk kat fazla geçen kalıp | `yer` listesindeki her geçiş kaynakla okunur |
| `kume` | Beş paragraf içinde en az beş kez geçen kalıp | Kaynak da orada yineliyorsa ve okur takılmıyorsa geç |
| `zincir` | Bir cümlede en az üç “-diği, -eceği, -mesi, -mek” yapısı ve en az 7 puan (sözcük/10 + yapı + virgül/2) | Önce yüksek puanlılara bak. Bölmek ya da birini çekimli yüklem yapmak yetiyor mu? |
| `edilgen` | Art arda en az üç edilgen yüklem | Kaynakta yapan belliyse etkene çevir |
| `uzak` | En az otuz beş sözcükte tek yüklem | Okur özneyi yükleme kadar aklında tutabiliyor mu? |

Eşikler tek bir akademik kitapta ayarlandı, genel ölçü değildir. Kısa ya da kurgu metinde değiştirmeniz gerekebilir. Betikteki kalıp listesi de başlangıçtır: metinde başka bir sözün yığıldığını görürsen aynı kıyası onun için elle yap.

## Oku ve karar ver

Her aday için kaynaktaki cümleyi aç ve birini seç:

- **Seyrelt:** Kalıp hiçbir şey taşımıyor. Çoğu yerde silmek yeter, yerine başka bir kalıp koyma.
- **Yeniden kur:** Cümle ağır. Böl ya da adlaşmış eylemi yükleme çevir.
- **Bırak:** Kalıbı yazar istiyor, terim ya da bağ taşıyor.

Örnekler:

- Kaynak: The guild closed the bridge. The decision angered the millers.
  Kötü: Lonca köprüyü kapattı. Söz konusu karar değirmencileri kızdırdı.
  İyi: Lonca köprüyü kapattı. Bu karar değirmencileri kızdırdı.
- Kaynak: The price in question was never paid.
  Mevcut: Söz konusu bedel hiç ödenmedi.
  Dokunma: Kaynak da belli bir bedeli gösteriyor.
- Kaynak: For the ferryman, winter meant hunger.
  Kötü: Kış, kayıkçı bakımından açlık anlamına geliyordu.
  İyi: Kış, kayıkçı için açlık demekti.
- Kaynak: The bell plays an important role in the life of the village.
  Kötü: Çan, köyün yaşamında önemli bir rol oynar.
  İyi: Çan, köyün yaşamında önemlidir.
- Kaynak: She knew that the baker had hidden the letter because he feared that his son would read it.
  Kötü: Fırıncının, oğlunun okuyacağından korkması nedeniyle mektubu sakladığını biliyordu.
  İyi: Fırıncının mektubu oğlu okur korkusuyla sakladığını biliyordu.

## Dokunulmayacaklar

- Yazarın kendi mecazı. Türkçede tuhaf duruyorsa önce kaynağa bak: yazar da bilerek tuhaf bir imge kurmuş olabilir.
- Yazarın alışkanlığı: “bana kalırsa” gibi çekinceler, okura yöneltilen sorular, konuşur gibi kurulan cümleler. Çekinceyi silmek yargıyı kesinleştirir.
- Karara bağlanmış terimler ve doğrudan alıntılar.
- Bağlacın kurduğu mantık. “Bununla birlikte” silinince karşıtlık kayboluyorsa kalır.

Toplu değiştirme yapma. Bir kalıbı her yerde aynı sözle değiştirmek yeni bir kalıp yaratır.

## Kapanış

Raporda şunlar yoksa redaksiyon bitmiş sayılmaz:

```
Kalıp seyreltme: bütün kitap, kaynakla
Kalıp            çeviri  kaynak  sonra
söz konusu           40       8     11
Kümeler: 22 okundu, 9 yerde değişiklik
Ağır cümle: 48 okundu, 30 yeniden kuruldu, 18 bırakıldı
```

Kaynak yoksa kıyas yapılamaz. O zaman sayıları ver, “kaynakla kıyaslanmadı” yaz ve düzeltme önerme. Değişen cümleler için sadakat denetimini yinele, çünkü bölünen cümlede bağ ve çekince kolay düşer.
