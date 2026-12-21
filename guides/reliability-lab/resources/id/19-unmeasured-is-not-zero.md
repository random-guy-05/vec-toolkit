# Gen tidak diukur bukan nol terukur

**Bahasa Indonesia · Reliability Lab 19 · Latihan keandalan dengan pembahasan**

Mengisi gen absen dengan nol menyembunyikan apakah pengukuran dilakukan. Masker pengukuran menjaga perbedaan tersebut sebelum imputasi.

## Jalankan contoh

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## Pertanyaan

Informasi apa yang hilang karena pengisian diam-diam?

## Keluaran acuan: seed 7

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

## Penafsiran

Status pengukuran hilang. Contoh menyimpan measured dan memakai null untuk nilai yang tidak diukur.

## Coba kasus lain

Tambahkan nilai hilang akibat kegagalan pemrosesan dan bedakan tiga kasus.

## Batasan

Contoh ini mengisolasi mekanisme numerik. Tidak membuktikan pentingnya mekanisme pada data nyata, tidak menetapkan sebab, dan tidak menggantikan evaluator resmi. Simpan asumsi, asal data, dan data asli.

Edisi adaptasi berbantuan mesin, tanpa peninjauan penutur asli yang tersertifikasi. Koreksi dipersilakan. Bahasa Inggris menjadi acuan fakta; kode dan nilai matematis tidak diubah.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
