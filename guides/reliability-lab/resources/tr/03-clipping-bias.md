# Toplamsal kaydırmayı sıfırda kesmenin yanlılığı

**Türkçe · Reliability Lab 03 · Çözümlü güvenilirlik deneyi**

Sabit kaydırmadan sonra negatifleri sıfırlamak doğrusal değildir. Sıfırlar daha fazla azalmaz; bu nedenle ortalama hedeflenen sabit kadar değişmez.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Soru

Ortalama tam 0.5 azalır mı?

## Başvuru çıktısı: tohum 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Yorum

Hayır. Kesme, hedeflenen azalmanın bir kısmını kaldırır ve gerçek ortalama hedef ortalamadan yüksek kalır.

## Başka bir durum deneyin

Sıfır oranını değiştirip hedef ile gerçek ortalamayı karşılaştırın.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
