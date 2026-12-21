# Nhiều biến thể không bằng nhiều họ phương pháp

**Tiếng Việt · Reliability Lab 16 · Bài thực hành độ tin cậy có lời giải**

Tương quan gộp mạnh có thể chỉ phản ánh khác biệt giữa ít họ mô hình. Nó không bảo đảm xếp đúng các biến thể gần nhau trong một họ.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 16 --seed 7
```

## Câu hỏi

Tương quan gộp và trong họ có giống nhau không?

## Kết quả tham chiếu: seed 7

```json
{
  "pooled_spearman": 0.9352941176470588,
  "within_family_spearman": [
    0.39999999999999997,
    0.39999999999999997,
    -0.7999999999999999,
    -0.39999999999999997
  ],
  "independent_families": 4,
  "variants": 16,
  "lesson": "Many variants do not create many independent method families."
}
```

## Diễn giải

Tín hiệu giữa họ được dựng mạnh, nhiễu nội bộ nhỏ. Tương quan trong họ đổi theo seed; cần thể hiện sự biến thiên này.

## Thử trường hợp khác

Thêm biến thể nhưng không thêm họ mới.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/16-method-family-dependence.md) · [Sources and scope](../../SOURCES.md)
