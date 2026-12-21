# Kapan ekspresi ternormalisasi tidak memulihkan jumlah molekul

**Bahasa Indonesia · Reliability Lab 01 · Latihan keandalan dengan pembahasan**

CP10K menghilangkan total baris. Jika hitungan positif memiliki faktor bilangan bulat bersama, nilai positif terkecil belum tentu mewakili satu molekul.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 01 --seed 7
```

## Pertanyaan

Mengapa baris pertama tidak pulih?

## Keluaran acuan: seed 7

```json
{
  "input_counts": [
    [
      2.0,
      4.0,
      8.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "recovered_counts": [
    [
      1.0,
      2.0,
      4.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "exact_rows": 1,
  "lesson": "Normalization loses a common integer factor."
}
```

## Penafsiran

[2,4,8] dan [1,2,4] memiliki proporsi sama. Faktor bersama hilang; [1,3,5] memuat pengamatan satu molekul.

## Coba kasus lain

Bandingkan [3,6,12] dengan [1,6,12].

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/01-count-recovery.md) · [Sources and scope](../../SOURCES.md)
