# Kiểm định cục bộ có thể đảo thứ hạng chính thức

**Tiếng Việt · Reliability Lab 14 · Bài thực hành độ tin cậy có lời giải**

Bộ thay thế cục bộ chỉ giúp chọn mô hình khi thứ tự chuyển được sang đánh giá đích. Điểm cục bộ cao không chứng minh điều đó; điểm bằng nhau cần hạng bằng nhau.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 14 --seed 7
```

## Câu hỏi

Spearman -1 nghĩa là gì?

## Kết quả tham chiếu: seed 7

```json
{
  "local_scores": [
    1.0,
    2.0,
    2.0,
    4.0
  ],
  "official_scores": [
    4.0,
    2.0,
    2.0,
    1.0
  ],
  "tie_aware_spearman": -1.0,
  "constant_series_correlation": null
}
```

## Diễn giải

Hai thứ tự đảo hoàn toàn, gồm cả cặp đồng hạng ở giữa. Tương quan của dãy hằng không xác định: null.

## Thử trường hợp khác

Phá một đồng hạng bằng cách đổi điểm rồi tính lại hạng.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/14-proxy-rank-reversal.md) · [Sources and scope](../../SOURCES.md)
