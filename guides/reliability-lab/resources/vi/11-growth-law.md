# Hai luật tăng trưởng cho hai trung điểm

**Tiếng Việt · Reliability Lab 11 · Bài thực hành độ tin cậy có lời giải**

Nội suy tuyến tính bán kính và log bán kính cùng khớp hai đầu nhưng cho kích thước giữa khác nhau. Hai đầu không xác định luật tăng trưởng.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

## Câu hỏi

Trung điểm giữa 100 và 400 là bao nhiêu?

## Kết quả tham chiếu: seed 7

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

## Diễn giải

Bán kính tuyến tính cho 250. Tăng trưởng log không đổi cho trung bình nhân 200. Mỗi kết quả phụ thuộc giả định.

## Thử trường hợp khác

Tính cả hai đường tại tỷ lệ 0.25 và 0.75.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/11-growth-law.md) · [Sources and scope](../../SOURCES.md)
