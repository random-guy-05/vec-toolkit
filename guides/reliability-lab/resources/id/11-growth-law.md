# Dua hukum pertumbuhan memberi dua titik tengah

**Bahasa Indonesia · Reliability Lab 11 · Latihan keandalan dengan pembahasan**

Interpolasi radius dan log radius cocok pada ujung yang sama tetapi memberi ukuran antara berbeda. Dua titik ujung tidak menetapkan hukum pertumbuhan.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

## Pertanyaan

Berapa titik tengah antara 100 dan 400?

## Keluaran acuan: seed 7

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

## Penafsiran

Radius linear memberi 250. Pertumbuhan log konstan memberi rerata geometrik 200. Keduanya bergantung pada asumsi.

## Coba kasus lain

Hitung kedua kurva pada fraksi 0.25 dan 0.75.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/11-growth-law.md) · [Sources and scope](../../SOURCES.md)
