# Làm tròn ngẫu nhiên số đếm phân số

**Tiếng Việt · Reliability Lab 02 · Bài thực hành độ tin cậy có lời giải**

Làm tròn xuống làm giảm trung bình có hệ thống. Thêm một phép rút Bernoulli theo phần lẻ bảo toàn kỳ vọng nhưng tạo dao động ở từng lần.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

## Câu hỏi

Phép nào giữ giá trị theo trung bình?

## Kết quả tham chiếu: seed 7

```json
{
  "target": [
    0.2,
    0.7,
    1.4,
    3.8
  ],
  "floor": [
    0.0,
    0.0,
    1.0,
    3.0
  ],
  "randomized_mean": [
    0.202,
    0.70021,
    1.39812,
    3.79941
  ],
  "max_error": 0.0020000000000000018
}
```

## Diễn giải

Làm tròn xuống cho 0,0,1,3. Trung bình nhiều lần làm tròn ngẫu nhiên tiến gần 0.2,0.7,1.4,3.8.

## Thử trường hợp khác

Giảm số lần từ 100000 xuống 100 và đổi seed.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/02-fractional-rounding.md) · [Sources and scope](../../SOURCES.md)
