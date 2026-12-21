# Ước lượng MMD không chệch có thể âm

**Tiếng Việt · Reliability Lab 07 · Bài thực hành độ tin cậy có lời giải**

Khoảng cách bình phương của tổng thể không âm. Ước lượng không chệch bỏ các phần tử đường chéo nên có thể âm với mẫu nhỏ; ước lượng có chệch giữ chúng.

## Chạy ví dụ

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## Câu hỏi

Vì sao dấu hai ước lượng khác nhau?

## Kết quả tham chiếu: seed 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## Diễn giải

Hiệu chỉnh đường chéo đổi kết quả mẫu hữu hạn. Ước lượng âm không có nghĩa khoảng cách tổng thể âm.

## Thử trường hợp khác

Đưa mẫu thứ hai ra xa, giữ nguyên kernel.

## Giới hạn

Ví dụ chỉ tách riêng một cơ chế số học. Nó không chứng minh mức quan trọng trong dữ liệu thật, không xác định quan hệ nhân quả và không thay bộ đánh giá chính thức. Hãy lưu giả định, nguồn gốc và dữ liệu ban đầu.

Bản chuyển thể có hỗ trợ máy, chưa được người bản ngữ thẩm định có xác nhận. Hoan nghênh góp ý. Tiếng Anh là bản tham chiếu về nội dung; mã và giá trị toán học được giữ nguyên.

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
