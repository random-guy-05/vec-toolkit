# Cấu trúc giữa gen khác với cấu trúc không gian

**Tiếng Việt · Reliability Lab 20 · Bài thực hành độ tin cậy có lời giải**

Đảo nguyên hàng tế bào giữ một số tóm tắt giữa gen. Nếu tọa độ cố định, trạng thái biểu hiện lân cận thay đổi; giữ một cấu trúc không chứng minh cấu trúc kia.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

## Câu hỏi

Tóm tắt nào bất biến khi đảo hàng?

## Kết quả tham chiếu: seed 7

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

## Diễn giải

Trung bình chênh lệch cặp gen chỉ bị sắp xếp lại. Khoảng cách các hàng liên tiếp thường đổi; ở đây chúng biểu diễn láng giềng trên đường cố định.

## Thử trường hợp khác

Đảo tọa độ và biểu hiện cùng nhau rồi giải thích quan hệ được giữ.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/20-gene-versus-spatial-structure.md) · [Sources and scope](../../SOURCES.md)
