# Genler arası yapı ve uzamsal yapı farklı sorulardır

**Türkçe · Reliability Lab 20 · Çözümlü güvenilirlik deneyi**

Bütün hücre satırlarını karıştırmak bazı genler arası özetleri korur. Konumlar sabitse komşu ifade durumları değişir; bir yapının korunması diğerini kanıtlamaz.

## Örneği çalıştırın

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

## Soru

Hangi özet satır permütasyonunda aynı kalır?

## Başvuru çıktısı: tohum 7

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

## Yorum

Gen çifti farklarının ortalaması yalnızca yeniden sıralanır. Ardışık satır uzaklıkları genellikle değişir; burada sabit doğru komşuluğunu temsil eder.

## Başka bir durum deneyin

Konumları ve ifadeleri birlikte karıştırıp korunan ilişkiyi açıklayın.

## Sınırlar

Örnek tek bir sayısal mekanizmayı yalıtır. Gerçek verilerdeki önemini veya nedensel açıklamasını kanıtlamaz; resmî değerlendiricinin yerini almaz. Varsayımları, veri kaynağını ve özgün verileri koruyun.

Makine yardımıyla uyarlanmıştır; anadili Türkçe olan bir kişinin onaylanmış incelemesi yoktur. Düzeltmeler memnuniyetle karşılanır. Olgusal kaynak İngilizcedir; kod ve matematiksel değerler değiştirilmez.

[Source code](../../tools/experiments.py) · [Canonical English](../en/20-gene-versus-spatial-structure.md) · [Sources and scope](../../SOURCES.md)
