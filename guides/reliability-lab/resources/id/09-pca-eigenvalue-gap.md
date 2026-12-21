# Nilai eigen dekat membuat arah PCA tidak stabil

**Bahasa Indonesia · Reliability Lab 09 · Latihan keandalan dengan pembahasan**

Nilai eigen berulang tidak menentukan sumbu individual secara unik. Gangguan kovarians sangat kecil dapat memutar sumbu jauh meski matriks hampir tidak berubah.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## Pertanyaan

Bagaimana putaran sekitar 45 derajat muncul?

## Keluaran acuan: seed 7

```json
{
  "covariance_perturbation": 1.4142135623730952e-08,
  "principal_axis_angle_degrees": 45.00000000000001,
  "eigenvalues": [
    0.1,
    1.0,
    1.0
  ]
}
```

## Penafsiran

Dua nilai eigen terbesar sama. Gangguan memilih basis lain yang sah dalam bidang yang sama.

## Coba kasus lain

Ubah satu nilai eigen utama menjadi 1.2 lalu ukur sudut.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
