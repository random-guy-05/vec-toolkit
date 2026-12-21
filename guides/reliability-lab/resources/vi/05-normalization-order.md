# Chuẩn hóa và trộn không đổi chỗ cho nhau

**Tiếng Việt · Reliability Lab 05 · Bài thực hành độ tin cậy có lời giải**

Trộn số đếm rồi chuẩn hóa khác với lấy trung bình biểu hiện log đã chuẩn hóa. Tổng hàng và log1p tạo tính phi tuyến.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 05 --seed 7
```

## Câu hỏi

Vì sao hai trung điểm trọng số 0.5 khác nhau?

## Kết quả tham chiếu: seed 7

```json
{
  "normalize_after_mix": [
    9.115140186122302,
    6.813544494621113
  ],
  "mix_after_normalize": [
    4.6052201834882585,
    4.6052201834882585
  ],
  "difference": 5.0215609817365605
}
```

## Diễn giải

[10,0] và [0,1] có tổng khác nhau. Chuẩn hóa trước xóa khác biệt độ sâu; trung bình log thêm một phi tuyến khác.

## Thử trường hợp khác

Cho hai hàng cùng tổng rồi so sánh lại.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/05-normalization-order.md) · [Sources and scope](../../SOURCES.md)
