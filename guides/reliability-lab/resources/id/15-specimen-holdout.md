# Pemisahan sel dapat berbagi semua spesimen

**Bahasa Indonesia · Reliability Lab 15 · Latihan keandalan dengan pembahasan**

Pembagian sel acak dapat menempatkan sel embrio yang sama pada latihan dan uji. Baris berbeda tetap berbagi efek spesimen.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## Pertanyaan

Berapa ID spesimen muncul di kedua sisi?

## Keluaran acuan: seed 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## Penafsiran

Pembagian sel berbagi spesimen; pembagian kelompok eksplisit tidak berbagi satu pun. Banyak sel bukan banyak embrio independen.

## Coba kasus lain

Beri dua alias pada satu embrio dan jelaskan kebocoran yang terlewat.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
