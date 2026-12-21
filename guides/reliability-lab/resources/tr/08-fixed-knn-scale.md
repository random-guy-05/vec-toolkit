# Sabit komşu sayısı sabit fiziksel ölçek değildir

**Türkçe · Reliability Lab 08 · Çözümlü güvenilirlik deneyi**

En yakın k komşu bir yarıçap değil hücre sayısı belirler. Aynı bölgede yoğunluk artınca komşuların fiziksel uzaklığı azalır.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 08 --seed 7
```

## Soru

15 komşunun kapsadığı mesafe nasıl değişir?

## Başvuru çıktısı: tohum 7

```json
{
  "domain_length": 1,
  "fixed_neighbor_count": 15,
  "physical_span": {
    "100": 0.15151515151515152,
    "1000": 0.015015015015015015,
    "10000": 0.0015001500150015
  }
}
```

## Yorum

Birim doğru parçasında nokta sayısı arttıkça uçtan on beşinci konuma olan mesafe küçülür.

## Başka bir durum deneyin

Fiziksel yarıçapı sabitleyip her yoğunlukta kapsanan noktaları sayın.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/08-fixed-knn-scale.md) · [Sources and scope](../../SOURCES.md)
