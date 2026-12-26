# Musahhih: İngilizceden Türkçeye çeviriyi yayına hazırlama seti

Çevrilmiş metni kaynağıyla denetleyip yayına hazırlamak için sekiz yapay zekâ becerisi, bir hata kalıpları kataloğu ve bir rehber. Kalıpların çoğu, gerçek kitapların yayına hazırlanmasında kabul ve reddedilen düzeltmelerden damıtıldı.

*English: eight agent skills (revision, accuracy check, proofreading, spelling with dictionary lookup, punctuation, footnotes and index, decision log, learning from accepted and rejected edits) for preparing English-to-Turkish translations for publication, and a machine-readable catalogue of 53 recurring English-to-Turkish translation errors, each with an original example, a reason, a check question and, where useful, a "leave it alone" counterexample. The content is in Turkish.*

> Sürüm 0.9.0, taslak. Yalnız tashih becerisiyle küçük bir ön deneme yapıldı, bkz. [Sınırlar](#sınırlar).

## İçindekiler

| Bölüm | Ne işe yarar |
|---|---|
| [en-tr-redaksiyon](skills/en-tr-redaksiyon/SKILL.md) | Doğru ama çeviri kokan cümleyi kaynağa bakarak yeniden kurar, kitaba yayılmış kalıpları kaynakla kıyaslayıp seyreltir |
| [en-tr-tashih](skills/en-tr-tashih/SKILL.md) | Son okuma: yanlış anlam, oturmayan eşdizim, çeviri kokusu, yazım |
| [en-tr-sadakat](skills/en-tr-sadakat/SKILL.md) | Yalnız anlam: atlama, ekleme, sayı, olumsuzluk, kesinlik |
| [tr-yazim](skills/tr-yazim/SKILL.md) | Yazım kararında belleğe değil sözlüğe bakar: TDK’ye sorar, dayanağı tarihiyle kaydeder, bulamadığında “doğrulanamadı” der |
| [tr-noktalama](skills/tr-noktalama/SKILL.md) | İngilizceden kalan virgül, tırnak, çizgi ve sayı biçimlerini bulur, kuralıyla gösterir |
| [dipnot-dizin](skills/dipnot-dizin/SKILL.md) | Eksik not, bozuk gönderme, dizin sırası ve sayfa numaraları |
| [karar-dosyasi](skills/karar-dosyasi/SKILL.md) | Terim ve yazım kararlarını, bölüm durumunu oturumlar arasında taşır |
| [kalip-kaydi](skills/kalip-kaydi/SKILL.md) | Kabul ve ret kararlarınızdan öğrenir, kişisel kalıp ve paylaşılabilir aday çıkarır |
| [Hata kalıpları](skills/en-tr-tashih/references/hata-kaliplari.md) | Örnekli ve gerekçeli 53 kalıp |
| [Deyimler](skills/en-tr-redaksiyon/references/deyimler.csv), [yerleşik adlar](skills/en-tr-redaksiyon/references/yerlesik-adlar.csv) | Harfî çevrilince bozulan deyim ve adlar, Türkçe karşılıklarıyla |

## Kime göre

| Siz | Buradan başlayın |
|---|---|
| Çevirmen ya da editör | [Rehber](REHBER.md), sonra [Nerede susmalı](skills/en-tr-tashih/references/dokunma.md) |
| Yapay zekâ asistanıyla çalışan | [Kurulum](#kurulum) ve [örnek istemler](ORNEK-ISTEMLER.md) |
| Çeviri aracı geliştiren | [Katalog (JSONL)](skills/en-tr-tashih/references/hata-kaliplari.jsonl), [tarayıcı](skills/en-tr-tashih/scripts/ipucu_tara.py), [çevirmen istemi](CEVIRMEN-ISTEMI.md) |

## Kurulum

Beceriler açık [Agent Skills](https://agentskills.io/specification) biçimindedir. Her biri tek başına da çalışır.

- **Antigravity:** Depoyu indirip klasörünü çalışma alanı olarak açın. Asistan [AGENTS.md](AGENTS.md) üzerinden ilgili beceriyi bulup okur; bu yol denendi. Depoda eklenti ve beceri listesi ayarları da var (`plugin.json`, `.agents/skills.json`), ama denememizde beceriler Antigravity'nin kendi listesinde görünmedi. Görünmezse ilgili `SKILL.md` dosyasının yolunu istemde verin.
- **Claude Code:** `skills` içindeki klasörleri `~/.claude/skills/` altına kopyalayın.
- **Gemini CLI, Cursor ve benzeri kodlama araçları:** Depo kökündeki [AGENTS.md](AGENTS.md), [GEMINI.md](GEMINI.md) ve [.cursor/rules/musahhih.mdc](.cursor/rules/musahhih.mdc) yönlendirme dosyaları aracı doğrudan `skills/` altındaki `SKILL.md` dosyalarına gönderir. Gemini CLI'da becerileri başka bir projede kullanmak için `skills` içindeki klasörleri o projenin `.agents/skills/` klasörüne kopyalayın.
- **Agent Skills destekleyen başka bir araç:** Aynı klasörleri o aracın beceri klasörüne kopyalayın. Yolu aracın belgelerinde yazar.
- **ChatGPT ve beceri klasörü olmayan sohbet araçları:** İlgili `SKILL.md` dosyasını ve onun bağladığı `references/` dosyalarını sohbete veya proje bilgisine ekleyin. Betikler çalışmaz, geri kalanı okuyarak uygulanır.

Betikler yalnız Python 3.9 ya da üstünü ister ve metni değiştirmez. Biri dışında hiçbiri ağa bağlanmaz: `sozluk_sor.py`, verdiğiniz sözcükleri TDK’nin sözlük sitesine sorar. Metin göndermez.

## Temel ilke

İyi çeviri, İngilizce sözcüklerin Türkçe karşılıklarını bulmak değil, kaynak metnin anlamını, tonunu ve işlevini Türkçede doğal biçimde yeniden kurmaktır. Katalogdaki her öneri üç ölçüte göre tartılır:

1. **Anlam sadakati:** Öneri kaynağın anlamını gerçekten koruyor mu?
2. **Doğallık:** Türkçede kendiliğinden kurulmuş gibi okunuyor mu?
3. **Genellenebilirlik:** İlke başka metinlerde de işe yarar mı?

## Katalog nasıl çalışır

Bir sözcük tek başına hata değildir. Bu yüzden katalog sözcük yasaklamaz: kaynaktaki tetikleyici ile çevirideki şüpheli karşılık **birlikte** görülünce bir soru sorar.

| Kaynak | Çeviri | Sonuç |
|---|---|---|
| He **barely** glanced at the contract | sözleşmeye **güçlükle** göz attı | Soru sorulur, düzeltilir |
| She could **barely** lift the trunk | Sandığı **güçlükle** kaldırabiliyordu | Soru sorulur, dokunulmaz |

## Katalogdaki alanlar

| Alan | Anlamı |
|---|---|
| `durum` | `aday`, `onayli` ya da `emekli`. Şu an bütün kalıplar adaydır |
| `grup` | Sorunun türü: anlam ve kapsam, doğal ifade, bağlam ve söylem, deyim ve tarih terimleri |
| `id`, `sinif`, `baslik` | Kimlik ve sınıf (derece, esdizim, anlam, gonderim, bos-fiil, dizim, deyim-ad) |
| `tetik_en`, `supheli_tr`, `haric_tr` | Düzenli ifadeler. `null` ise kalıp yalnız okuyarak bulunur |
| `soru` | Modele ya da editöre sorulacak soru |
| `kusur` | `yanlis`: anlam bozuluyor ya da Türkçede kurulmuyor. `mekanik`: mümkün ama ağır, tek geçişi kalabilir |
| `ornek` | `en`, `kotu`, `iyi` |
| `dokunma` | Benzer görünen ama doğru olan çeviri ve `neden` doğru olduğu |
| `gerekce`, `ilke` | Neden sorun olduğu ve başka cümlede de uygulanacak kural |
| `koken` | Kalıbın nerede görüldüğü, aşağıya bakın |

## Set nasıl büyür

1. Önerileri kabul ya da reddedersiniz. Kararlar bilgisayarınızda kalır.
2. [kalip-kaydi](skills/kalip-kaydi/SKILL.md) yinelenen kararlardan aday çıkarır, sık reddettiğiniz kalıbı sizin için kapatmayı önerir.
3. İsterseniz adayı ve sayıları paylaşırsınız. Kendiliğinden hiçbir şey gönderilmez.
4. Sınamayı geçen aday, başka kullanıcılardan da kanıt gelince bir editörün onayıyla kesinleşir. Çok reddedilen kalıp emekli olur.

Üç katman vardır: herkes için ortak katalog, isteğe bağlı [alan paketleri](paketler/README.md) ve sizin kişisel kalıplarınız. Çakışırsa kişisel olan geçerlidir. Kurallar: [CONTRIBUTING.md](CONTRIBUTING.md).

## Sınırlar

- **Yararı kanıtlanmadı.** Tashih dışındaki yedi beceri hiç ölçülmedi, yalnız betikleri sınandı. Tashih için 24 cümlelik bir ön deneme var: güçlü bir model 14 kusurdan becerisiz 12-13, beceriyle 14 yakaladı. Set kolay ve katalogla aynı kalıplardan kurulu olduğu için bu yalnız bir ilk işarettir. Ayrıntı [olcum](olcum/README.md) klasöründe.
- **Her kalıp yapay zekâya özgü değil.** `koken` alanı bunu söyler: `llm` (yapay zekâ çevirisi olduğu kayıtlı metin), `karisik` (yapay zekâ ve insan emeği ayrılamıyor), `insan` (insan çevirisi), `bilinmiyor` (kayıt yok), `derleme` (çalışma kataloğundan, tek bir düzeltmeye bağlanmıyor).
- **Örnekler yapaydır.** Kitap cümlesi kullanılmadı, hepsi bu set için yazıldı.
- **Tek editörün kararlarıdır.** Ağırlık kurgu dışı metindedir: tarih, siyaset, düşünce. Edebî çeviride eşik farklı olabilir.
- **Ad tablosu bir başlangıçtır.** Yazımlar işaretsiz ve yaygın biçimlerdir. Kitabınız başka bir otoriteyi izliyorsa onun yazımını kullanın.
- **Sözlük sorgusu TDK sitesine bağlıdır.** Kullanılan adres belgelenmiş bir hizmet değildir, değişebilir ya da kapanabilir. O zaman beceri sözlüğe tarayıcıdan bakılmasını ister.
- **Betikler kaba süzgeçtir.** Yanlış alarm verir, yapısal kalıpları ve özel adları görmez. Çıktılarını doğrudan bul-değiştire vermeyin.

## Bu setin yapmadıkları

Aşağıdaki işler için başkalarının hazırladığı açık projeler var. Belgelerini okuduk, kendilerini denemedik.

| İhtiyaç | Proje |
|---|---|
| Yapay zekâ üslubunu sıfırdan yazılmış Türkçe metinden temizlemek | [turkish-anti-ai-skill](https://github.com/yucezerey/turkish-anti-ai-skill), [turkish-native](https://github.com/oguzhankayan/turkish-native) |
| TDK yazım kurallarının tam metnini ve dizinini bilgisayara indirip çevrimdışı sorgulamak | [yazim-kilavuzu-skill](https://github.com/hasanimer/yazim-kilavuzu-skill) |
| Kitabı baştan sona çevirmek | [translate-book](https://github.com/deusyu/translate-book) |

Çalışma biçimleri, değişmezlik denetimi ve kör kıyas yöntemi tasarlanırken bu projelerden ve [proofread](https://github.com/kikearciniegas/proofread), [copy-editor](https://github.com/mkolew/copy-editor), [editorial-skills](https://github.com/brycehamrick/editorial-skills) projelerinden fikir alındı. Metin ve kod alınmadı.

## Katkı

Yeni kalıp, yanlış alarm ya da yalnız kabul ve ret sayılarınızı gönderebilirsiniz. Örnekleri siz yazın, yayımlanmış bir çeviriden cümle göndermeyin. Ayrıntı: [CONTRIBUTING.md](CONTRIBUTING.md).

## Lisans

Metinler ve veri [CC BY 4.0](LICENSE), betikler (`*.py`) [MIT](LICENSE-CODE).
