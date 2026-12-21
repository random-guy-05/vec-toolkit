# Chia tế bào có thể dùng chung mọi mẫu sinh học

**Tiếng Việt · Reliability Lab 15 · Bài thực hành độ tin cậy có lời giải**

Chia ngẫu nhiên tế bào có thể đưa tế bào cùng phôi vào cả tập học và kiểm tra. Hàng khác nhau nhưng hiệu ứng mẫu vẫn chung.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## Câu hỏi

Bao nhiêu mã mẫu có ở cả hai phía?

## Kết quả tham chiếu: seed 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## Diễn giải

Chia theo tế bào có mẫu chung. Chia nhóm rõ ràng không có mẫu chung. Nhiều tế bào không tương đương nhiều phôi độc lập.

## Thử trường hợp khác

Đặt hai bí danh cho cùng phôi và giải thích sự phụ thuộc bị bỏ sót.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
