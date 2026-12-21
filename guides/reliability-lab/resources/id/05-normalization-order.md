# Normalisasi dan pencampuran tidak dapat ditukar urutannya

**Bahasa Indonesia · Reliability Lab 05 · Latihan keandalan dengan pembahasan**

Mencampur hitungan lalu menormalisasi berbeda dari merata-ratakan ekspresi log yang sudah dinormalisasi. Total baris dan log1p menimbulkan ketaklinearan.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 05 --seed 7
```

## Pertanyaan

Mengapa dua titik tengah berbobot 0.5 berbeda?

## Keluaran acuan: seed 7

```json
{
  "normalize_after_mix": [
    9.115140186122302,
    6.813544494621113
  ],
  "mix_after_normalize": [
    4.6052201834882585,
    4.6052201834882585
  ],
  "difference": 5.0215609817365605
}
```

## Penafsiran

[10,0] dan [0,1] memiliki total berbeda. Normalisasi awal menghapus perbedaan itu; perataan log menambahkan ketaklinearan lain.

## Coba kasus lain

Samakan total kedua baris lalu ulangi perbandingan.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/05-normalization-order.md) · [Sources and scope](../../SOURCES.md)
