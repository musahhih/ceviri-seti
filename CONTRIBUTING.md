# Katkı

Bu set kural toplayarak değil, kabul ve ret kararlarıyla büyür. En değerli katkı, bir kalıbın sizin metninizde kaç kez işe yaradığını ve kaç kez gereksiz çıktığını bildirmektir.

## Nasıl katkı verilir

| Elinizde ne var | Ne yapın |
|---|---|
| Kabul ve ret sayıları | “Kalıp öner” formuna [kalip-kaydi](skills/kalip-kaydi/SKILL.md) becerisinin `paylas` çıktısını yapıştırın |
| Yeni bir kalıp | Aynı formu doldurun |
| Yanlış alarm veren bir kalıp | “Yanlış alarm” formunu doldurun |
| Düzeltme ya da betik | Çekme isteği açın, önce aşağıdaki iki komutu çalıştırın |

```bash
python3 araclar/denetle.py
python3 araclar/sinama.py
```

## Örnek cümle kuralı

Örneği siz yazın. Yayımlanmış ya da yayımlanacak bir çeviriden, onun kaynağından ya da sözlükten cümle göndermeyin, sözcüklerini değiştirerek de göndermeyin. Kitap, yayınevi ve kişi adı yazmayın. Bu kurala uymayan öneri işlenmeden kapatılır.

## İyi bir kalıp

Öneri, kötü çevirinin karşıtı olmakla yetinmemelidir. Üç soruya da “evet” denmelidir:

1. Kaynağın anlamını koruyor mu? Akıcı ama eksik karşılık yetmez.
2. Türkçede doğal mı? Sözlüğe uygun ama mekanik cümle yetmez.
3. İlkesi başka metinlerde de işe yarar mı? Yalnız örneğe özgüyse kalıp değildir.

Örnek cümle, önerilen çeviriyi tek başına desteklemelidir. Çözüm bağlama bağlıysa o bağlamı örneğe koyun.

## Bir kalıbın yolu

| Durum | Koşul |
|---|---|
| **aday** | Biçim sınamasını geçer, özgün örneği ve gerekçesi vardır |
| **onaylı** | En az iki ayrı kişiden kanıt gelir, en az 5 kabul vardır, ret oranı %30'u aşmaz ve bir editör onaylar |
| **emekli** | En az 10 kararın yarısı ya da daha çoğu rettir ve bir editör onaylar. Satır silinmez, taramadan çıkar |

`denetle.py` koşulu sağlayan kalıpları bildirir ama durumu değiştirmez. Son karar editöründür. Şimdilik tek editör vardır, setin sahibi. Kanıtlar [olcum/kanit.jsonl](olcum/kanit.jsonl) dosyasında, gönderen başına takma bir kodla ve yalnız sayı olarak tutulur.

Bu eşikler başlangıç değeridir, henüz veriyle sınanmadı.

## Büyümenin sınırı

Ortak katalogda ve her alan paketinde en çok 60 etkin kalıp bulunur. Doluysa yeni kalıp, kanıtı en zayıf olanın yerine geçer. Uzun liste daha çok hata bulmaz, daha çok yanlış alarm verir. Alana özgü kalıplar [paketler](paketler/README.md) klasörüne gider.

## Lisans

Gönderdiğiniz metin ve veri CC BY 4.0, kod MIT ile yayımlanır. Göndererek buna hakkınız olduğunu ve kabul ettiğinizi bildirirsiniz.
