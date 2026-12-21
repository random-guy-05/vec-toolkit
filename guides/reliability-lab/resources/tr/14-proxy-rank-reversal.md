# Yerel doğrulama resmî sıralamayı tersine çevirebilir

**Türkçe · Reliability Lab 14 · Çözümlü güvenilirlik deneyi**

Yerel vekil ancak sıralaması ilgili değerlendirmeye taşınıyorsa model seçimine yardım eder. Yüksek yerel puan bunu göstermez; eşit değerlere eşit sıra gerekir.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 14 --seed 7
```

## Soru

Spearman -1 ne anlama gelir?

## Başvuru çıktısı: tohum 7

```json
{
  "local_scores": [
    1.0,
    2.0,
    2.0,
    4.0
  ],
  "official_scores": [
    4.0,
    2.0,
    2.0,
    1.0
  ],
  "tie_aware_spearman": -1.0,
  "constant_series_correlation": null
}
```

## Yorum

Ortadaki eşitlik dahil sıralamalar tam tersidir. Sabit serinin korelasyonu tanımsızdır; çıktı null olur.

## Başka bir durum deneyin

Bir eşitliği puan değiştirerek bozup sıraları yeniden hesaplayın.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/14-proxy-rank-reversal.md) · [Sources and scope](../../SOURCES.md)
