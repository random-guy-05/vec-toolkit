# Eşit sıfırları uzamsal destekle etkinleştirme

**Türkçe · Reliability Lab 04 · Çözümlü güvenilirlik deneyi**

Kantil taşıması hangi sıfırların açılacağını seçmelidir. Rastgele seçim ve komşu desteği, aynı sayıda etkinleştirmeyle farklı uzamsal desenler üretir.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 04 --seed 7
```

## Soru

Yerel destek hangi hücreleri seçer?

## Başvuru çıktısı: tohum 7

```json
{
  "zero_cells": [
    0,
    1,
    2,
    3
  ],
  "random_activation": [
    2,
    3
  ],
  "supported_activation": [
    1,
    0
  ],
  "support": [
    0.9,
    0.8,
    0.2,
    0.1,
    2.0
  ]
}
```

## Yorum

Desteği 0.9 ve 0.8 olan sıfırlar seçilir. Tek bir rastgele çekiliş aynı sonucu verebilir; genel üstünlük kanıtlamaz.

## Başka bir durum deneyin

Etkin hücre sayısını sabit tutarak destek sırasını ters çevirin.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/04-zero-tie-activation.md) · [Sources and scope](../../SOURCES.md)
