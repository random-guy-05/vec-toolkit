# Estimasi MMD tak bias boleh negatif

**Bahasa Indonesia · Reliability Lab 07 · Latihan keandalan dengan pembahasan**

Jarak kuadrat populasi tidak negatif. Estimator tak bias membuang suku diagonal dan dapat negatif pada sampel kecil; estimator bias menyertakannya.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## Pertanyaan

Mengapa tanda kedua estimasi berbeda?

## Keluaran acuan: seed 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## Penafsiran

Koreksi diagonal mengubah estimasi sampel terbatas. Estimasi negatif tidak berarti jarak populasi negatif.

## Coba kasus lain

Jauhkan sampel kedua dengan kernel tetap.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
