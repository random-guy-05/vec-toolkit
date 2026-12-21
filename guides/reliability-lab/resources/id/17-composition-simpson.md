# Setiap tipe dapat naik sementara rerata gabungan turun

**Bahasa Indonesia · Reliability Lab 17 · Latihan keandalan dengan pembahasan**

Rerata gabungan bergantung pada ekspresi per tipe dan komposisi. Pergeseran ke tipe berekspresi rendah dapat membalik arah keseluruhan.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

## Pertanyaan

Mengapa rerata turun saat kedua tipe naik?

## Keluaran acuan: seed 7

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

## Penafsiran

Campuran bergeser ke sel berekspresi rendah. Efek komposisi melampaui kenaikan di dalam tipe.

## Coba kasus lain

Jaga proporsi tetap lalu ulangi perhitungan.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/17-composition-simpson.md) · [Sources and scope](../../SOURCES.md)
