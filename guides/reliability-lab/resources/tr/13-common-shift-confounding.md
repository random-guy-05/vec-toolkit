# Ortak bir değişim mutlaka teknik değildir

**Türkçe · Reliability Lab 13 · Çözümlü güvenilirlik deneyi**

Türler arası medyan ortak bileşeni ayırır. Bu bileşene teknik etki demek ek varsayım ister: ortak biyolojik yanıt aynı desenle görünebilir.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## Soru

Hesap değişimin nedenini belirler mi?

## Başvuru çıktısı: tohum 7

```json
{
  "observed_type_deltas": [
    [
      -1.0,
      1.5
    ],
    [
      -1.0,
      -0.5
    ],
    [
      -1.0,
      0.5
    ]
  ],
  "common_component": [
    -1.0,
    0.5
  ],
  "residual": [
    [
      0.0,
      1.0
    ],
    [
      0.0,
      -1.0
    ],
    [
      0.0,
      0.0
    ]
  ],
  "caveat": "Common biology and batch remain confounded without additional assumptions."
}
```

## Yorum

Hayır. Kurulan ortak bileşeni bulur; aynı sayılar ortak bir biyolojik yanıtı da temsil edebilir.

## Başka bir durum deneyin

Tüm türlere aynı biyolojik etkiyi ekleyin.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
