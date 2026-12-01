# S1 · Các lượt tối ưu pipeline

## Profile trước khi sửa

| Phần của bước train | Trung vị |
|---|---:|
| Chờ batch | 7,757 ms |
| Truyền và xử lý batch, gồm đồng bộ | 31,309 ms |

[Profile summary baseline](../../results/s1/profile_baseline_summary.json)

**TỰ VIẾT** · Ghi nút thắt bạn chẩn đoán từ profile trước khi thay đổi pipeline. Phân biệt thời gian chờ batch với đoạn truyền và xử lý batch. Giải thích số liệu nào khiến bạn chọn thử thay đổi đầu tiên.

## Kết quả từng lượt

Tất cả lượt đo trên RTX 3050 Laptop GPU với batch train 16. Cột loss là trung bình 20% số bước train cuối. p95 tính theo batch inference.

| Tag và benchmark gốc | Khác biệt so với baseline | Train (ảnh/s) | Loss | Inference (ảnh/s) | p95 (ms) | Cold start (ms) | Agreement |
|---|---|---:|---:|---:|---:|---:|---:|
| [`baseline`](../../results/s1/bench_baseline.json) | FP32, 0 worker, batch inference 16 | 667,08 | 1,8753 | 1.744,07 | 6,80 | 199,70 | 100% |
| [`amp`](../../results/s1/bench_amp.json) | Bật AMP FP16 cho train | 631,68 | 1,8477 | 1.868,59 | 5,91 | 194,49 | 100% |
| [`workers2`](../../results/s1/bench_workers2.json) | `NUM_WORKERS=2` cho cả train và inference | 454,31 | 1,8242 | 181,03 | 24,39 | 9.882,68 | 100% |
| [`infer64`](../../results/s1/bench_infer64.json) | Batch inference tăng từ 16 lên 64 | 723,35 | 1,8656 | 2.771,12 | 7,75 | 219,12 | 100% |

## Diễn giải từng thử nghiệm

- **`amp` · TỰ VIẾT** · Nêu nút thắt bạn muốn cải thiện, cách bật AMP, thay đổi throughput train và loss, rồi giải thích lý do khả dĩ và cách kiểm chứng. Dùng lượt này hoặc `workers2` để giải thích một thay đổi không giúp hiệu năng.
- **`workers2` · TỰ VIẾT** · Nêu vì sao bạn thử thêm worker. So throughput train, throughput inference và cold start với baseline. Phân biệt điều benchmark cho thấy với giả thuyết về chi phí khởi tạo worker trên Windows.
- **`infer64` · TỰ VIẾT** · Giải thích đánh đổi giữa throughput và p95 mỗi batch. Nêu lý do chọn tag này cho S2/S3 và giới hạn khi áp dụng số đo batch 64 vào dịch vụ có hàng đợi và thời gian gom batch.

[Pipeline hiện tại](../../lab/s1/pipeline.py) · [Kết quả S1 xuất từ `infer64`](../../results/s1.json)
