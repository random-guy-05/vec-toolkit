# Kırpma biyolojik büyüme olmadan RMS yarıçapını değiştirir

**Türkçe · Reliability Lab 12 · Çözümlü güvenilirlik deneyi**

RMS yarıçapı gözlenen bulutu kendi merkezine göre özetler. Merkezi kırpma uzak noktaları çıkarır; kalan hücreler hareket etmese de yarıçap azalır.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## Soru

Kırpılmış bulutun yarıçapı neden küçük?

## Başvuru çıktısı: tohum 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## Yorum

1.5 uzaklığını aşan noktalar çıkarılmıştır. Gelişim simüle edilmez; fark yalnızca gözlem sürecindendir.

## Başka bir durum deneyin

Yalnızca bir tarafı kırpıp merkezi ve yarıçapı yeniden hesaplayın.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
