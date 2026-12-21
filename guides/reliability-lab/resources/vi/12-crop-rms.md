# Cắt vùng làm đổi bán kính RMS mà không có tăng trưởng

**Tiếng Việt · Reliability Lab 12 · Bài thực hành độ tin cậy có lời giải**

Bán kính RMS mô tả đám điểm quanh tâm của chính nó. Cắt vùng giữa bỏ điểm xa nhưng không di chuyển tế bào còn lại.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## Câu hỏi

Vì sao bán kính đám điểm sau cắt nhỏ hơn?

## Kết quả tham chiếu: seed 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## Diễn giải

Các điểm cách tâm hơn 1.5 bị loại. Không mô phỏng phát triển; khác biệt hoàn toàn do quan sát.

## Thử trường hợp khác

Chỉ cắt một phía rồi tính lại tâm và bán kính.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
