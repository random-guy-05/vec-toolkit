# Kích hoạt các số không đồng hạng bằng hỗ trợ không gian

**Tiếng Việt · Reliability Lab 04 · Bài thực hành độ tin cậy có lời giải**

Biến đổi phân vị phải chọn số không nào được kích hoạt. Chọn ngẫu nhiên và dựa vào lân cận tạo các mẫu không gian khác nhau với cùng số lần kích hoạt.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 04 --seed 7
```

## Câu hỏi

Hỗ trợ cục bộ chọn tế bào nào?

## Kết quả tham chiếu: seed 7

```json
{
  "zero_cells": [
    0,
    1,
    2,
    3
  ],
  "random_activation": [
    2,
    3
  ],
  "supported_activation": [
    1,
    0
  ],
  "support": [
    0.9,
    0.8,
    0.2,
    0.1,
    2.0
  ]
}
```

## Diễn giải

Các số không có hỗ trợ 0.9 và 0.8. Một lần chọn ngẫu nhiên có thể trùng, nên không chứng minh ưu thế tổng quát.

## Thử trường hợp khác

Đảo hỗ trợ nhưng giữ nguyên số tế bào kích hoạt.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/04-zero-tie-activation.md) · [Sources and scope](../../SOURCES.md)
