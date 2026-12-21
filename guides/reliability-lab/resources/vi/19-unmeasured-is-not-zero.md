# Gen chưa đo không phải số không đã đo

**Tiếng Việt · Reliability Lab 19 · Bài thực hành độ tin cậy có lời giải**

Điền gen vắng bằng không che mất việc có thực hiện đo hay không. Mặt nạ đo giữ khác biệt trước khi nội suy giá trị thiếu.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## Câu hỏi

Điền không âm thầm làm mất thông tin nào?

## Kết quả tham chiếu: seed 7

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

## Diễn giải

Trạng thái đo. Ví dụ giữ measured và dùng null cho giá trị chưa đo.

## Thử trường hợp khác

Thêm giá trị thiếu do lỗi xử lý rồi phân biệt ba trường hợp.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
