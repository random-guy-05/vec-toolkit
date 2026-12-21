# Sai lệch khi chặn phép dịch cộng tại số không

**Tiếng Việt · Reliability Lab 03 · Bài thực hành độ tin cậy có lời giải**

Dịch mọi giá trị rồi đưa số âm về không là phép phi tuyến. Các số không không thể giảm thêm, nên trung bình không đổi đúng bằng hằng số dự kiến.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Câu hỏi

Trung bình có giảm đúng 0.5 không?

## Kết quả tham chiếu: seed 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Diễn giải

Không. Việc chặn loại bỏ một phần mức giảm dự kiến, khiến trung bình thực cao hơn mục tiêu.

## Thử trường hợp khác

Thay tỷ lệ số không và đo chênh lệch trung bình.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
