# Penyelarasan rotasi perlu batasan determinan

**Bahasa Indonesia · Reliability Lab 10 · Latihan keandalan dengan pembahasan**

Pencocokan ortogonal bebas dapat memakai pencerminan. Rotasi murni berdeterminan +1 dan menjaga orientasi; batasan itu mengubah himpunan solusi.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

## Pertanyaan

Mengapa kecocokan sempurna berdeterminan -1?

## Keluaran acuan: seed 7

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

## Penafsiran

Target mencerminkan satu sumbu. Pencerminan cocok tepat; rotasi murni menyisakan galat.

## Coba kasus lain

Buat target dengan rotasi murni yang diketahui.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/10-proper-rotation.md) · [Sources and scope](../../SOURCES.md)
