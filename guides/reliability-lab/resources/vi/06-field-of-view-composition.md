# Tỷ lệ tăng không chứng minh quần thể phát triển

**Tiếng Việt · Reliability Lab 06 · Bài thực hành độ tin cậy có lời giải**

Tỷ lệ quan sát phụ thuộc trường nhìn. Bỏ bớt tế bào một loại có thể tăng tỷ lệ loại khác dù số lượng loại đó không đổi.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 06 --seed 7
```

## Câu hỏi

Quần thể thứ hai có tăng không?

## Kết quả tham chiếu: seed 7

```json
{
  "early_counts": [
    900,
    100
  ],
  "late_counts": [
    90,
    100
  ],
  "early_fraction": [
    0.9,
    0.1
  ],
  "late_fraction": [
    0.47368421052631576,
    0.5263157894736842
  ],
  "unchanged_heart_count": true,
  "warning": "A changed observed fraction need not mean more heart cells."
}
```

## Diễn giải

Không, vẫn 100 tế bào. Quần thể đầu giảm từ 900 xuống 90 quan sát, nên tỷ lệ quần thể thứ hai tăng.

## Thử trường hợp khác

Giữ tổng cố định rồi chuyển tế bào giữa hai loại.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/06-field-of-view-composition.md) · [Sources and scope](../../SOURCES.md)
