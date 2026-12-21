# Jumlah tetangga tetap tidak berarti skala fisik tetap

**Bahasa Indonesia · Reliability Lab 08 · Latihan keandalan dengan pembahasan**

k tetangga terdekat menetapkan jumlah sel, bukan radius. Kerapatan lebih tinggi mendekatkan tetangga pada wilayah yang sama.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 08 --seed 7
```

## Pertanyaan

Apa yang terjadi pada jangkauan 15 tetangga?

## Keluaran acuan: seed 7

```json
{
  "domain_length": 1,
  "fixed_neighbor_count": 15,
  "physical_span": {
    "100": 0.15151515151515152,
    "1000": 0.015015015015015015,
    "10000": 0.0015001500150015
  }
}
```

## Penafsiran

Pada ruas satuan, jarak dari ujung ke posisi kelima belas mengecil saat jumlah titik bertambah.

## Coba kasus lain

Tetapkan radius fisik dan hitung titik di dalamnya pada tiap kerapatan.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/08-fixed-knn-scale.md) · [Sources and scope](../../SOURCES.md)
