# Kesirli sayımları yanlılık oluşturmadan yuvarlama

**Türkçe · Reliability Lab 02 · Çözümlü güvenilirlik deneyi**

Aşağı yuvarlama ortalamayı sistematik azaltır. Kesirli kısım için Bernoulli çekilişi eklemek beklenen değeri korur, ancak her gerçekleşmeye rastgelelik ekler.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

## Soru

Hangi işlem ortalamada özgün değerleri korur?

## Başvuru çıktısı: tohum 7

```json
{
  "target": [
    0.2,
    0.7,
    1.4,
    3.8
  ],
  "floor": [
    0.0,
    0.0,
    1.0,
    3.0
  ],
  "randomized_mean": [
    0.202,
    0.70021,
    1.39812,
    3.79941
  ],
  "max_error": 0.0020000000000000018
}
```

## Yorum

Taban işlemi 0,0,1,3 verir. Çok sayıda rastgele yuvarlamanın ortalaması 0.2,0.7,1.4,3.8 değerlerine yaklaşır.

## Başka bir durum deneyin

Tekrar sayısını 100000'den 100'e düşürüp farklı tohumlar deneyin.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/02-fractional-rounding.md) · [Sources and scope](../../SOURCES.md)
