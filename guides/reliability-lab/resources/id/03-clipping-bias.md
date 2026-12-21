# Bias akibat memangkas pergeseran aditif pada nol

**Bahasa Indonesia · Reliability Lab 03 · Latihan keandalan dengan pembahasan**

Menggeser semua nilai lalu memangkas nilai negatif bukan operasi linear. Nol tidak dapat turun lagi, sehingga rerata tidak berubah persis sebesar konstanta.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Pertanyaan

Apakah rerata turun tepat 0.5?

## Keluaran acuan: seed 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Penafsiran

Tidak. Pemangkasan menghilangkan sebagian penurunan yang direncanakan; rerata akhir berada di atas sasaran.

## Coba kasus lain

Ubah proporsi nol dan ukur selisih rerata.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
