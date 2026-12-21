# Pemotongan mengubah radius RMS tanpa pertumbuhan biologis

**Bahasa Indonesia · Reliability Lab 12 · Latihan keandalan dengan pembahasan**

Radius RMS merangkum awan teramati terhadap pusatnya. Pemotongan pusat membuang titik jauh tanpa memindahkan sel yang tersisa.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## Pertanyaan

Mengapa radius awan terpotong lebih kecil?

## Keluaran acuan: seed 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## Penafsiran

Titik berjarak lebih dari 1.5 dihapus. Tidak ada perkembangan disimulasikan; selisih murni akibat pengamatan.

## Coba kasus lain

Potong satu sisi saja dan hitung ulang pusat serta radius.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
