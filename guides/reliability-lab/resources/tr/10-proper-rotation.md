# Dönüşle hizalama determinant koşulu gerektirir

**Türkçe · Reliability Lab 10 · Çözümlü güvenilirlik deneyi**

Kısıtsız ortogonal uyum yansıma kullanabilir. Gerçek dönmeler determinant +1 taşır ve yönelimi korur; koşul çözüm uzayını değiştirir.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

## Soru

Kusursuz uyumun determinantı neden -1?

## Başvuru çıktısı: tohum 7

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

## Yorum

Hedef bir eksende yansıtılmıştır. Yansıma tam uyum sağlar; determinantı +1 olan dönme artık hata bırakır.

## Başka bir durum deneyin

Hedefi bilinen bir gerçek dönmeyle üretip hataları karşılaştırın.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/10-proper-rotation.md) · [Sources and scope](../../SOURCES.md)
