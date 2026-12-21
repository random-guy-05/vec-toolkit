# Số láng giềng cố định không cố định thang vật lý

**Tiếng Việt · Reliability Lab 08 · Bài thực hành độ tin cậy có lời giải**

k láng giềng gần nhất xác định số tế bào, không phải bán kính. Trên cùng miền, mật độ cao hơn làm láng giềng gần hơn.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 08 --seed 7
```

## Câu hỏi

Phạm vi 15 láng giềng thay đổi thế nào?

## Kết quả tham chiếu: seed 7

```json
{
  "domain_length": 1,
  "fixed_neighbor_count": 15,
  "physical_span": {
    "100": 0.15151515151515152,
    "1000": 0.015015015015015015,
    "10000": 0.0015001500150015
  }
}
```

## Diễn giải

Trên đoạn đơn vị, khoảng cách từ đầu đoạn đến vị trí thứ mười lăm giảm khi số điểm tăng.

## Thử trường hợp khác

Cố định bán kính vật lý và đếm điểm nằm trong ở mỗi mật độ.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/08-fixed-knn-scale.md) · [Sources and scope](../../SOURCES.md)
