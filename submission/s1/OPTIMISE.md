# S1 · Các lượt tối ưu pipeline

## Profile trước khi sửa

| Phần của bước train | Trung vị |
|---|---:|
| Chờ batch | 7,757 ms |
| Truyền và xử lý batch, gồm đồng bộ | 31,309 ms |

[Profile summary baseline](../../results/s1/profile_baseline_summary.json)

Thời gian sau khi lấy được batch chiếm khoảng **80% tổng hai trung vị**. Khoảng 31,309 ms gồm truyền dữ liệu, forward, backward, cập nhật optimizer và đồng bộ. Trong trace 35 bước, bản sao CPU → GPU được ghi nhận trung bình khoảng **0,12 ms/bước**, còn convolution backward chiếm **37,7% thời gian CUDA tự thân**. Vì vậy, thử nghiệm đầu tiên nhắm vào phần tính toán train FP32 bằng AMP. Thời gian chờ batch **7,757 ms** cũng đáng kể và là cơ sở để thử thay số worker riêng sau đó. [Vòng đo của profiler](../../lab/s1/bench.py)

## Kết quả từng lượt

Tất cả lượt đo trên RTX 3050 Laptop GPU với batch train 16. Cột loss là trung bình 20% số bước train cuối. p95 tính theo batch inference.

| Tag và benchmark gốc | Khác biệt so với baseline | Train (ảnh/s) | Loss | Inference (ảnh/s) | p95 (ms) | Cold start (ms) | Agreement |
|---|---|---:|---:|---:|---:|---:|---:|
| [`baseline`](../../results/s1/bench_baseline.json) | FP32, 0 worker, batch inference 16 | 667,08 | 1,8753 | 1.744,07 | 6,80 | 199,70 | 100% |
| [`amp`](../../results/s1/bench_amp.json) | Bật AMP FP16 cho train | 631,68 | 1,8477 | 1.868,59 | 5,91 | 194,49 | 100% |
| [`workers2`](../../results/s1/bench_workers2.json) | `NUM_WORKERS=2` cho cả train và inference | 454,31 | 1,8242 | 181,03 | 24,39 | 9.882,68 | 100% |
| [`infer64`](../../results/s1/bench_infer64.json) | Batch inference tăng từ 16 lên 64 | 723,35 | 1,8656 | 2.771,12 | 7,75 | 219,12 | 100% |

## Diễn giải từng thử nghiệm

- **`amp`** · Bật autocast FP16 và `GradScaler` trong vòng train, giữ batch 16 và 0 worker. Throughput train giảm từ **667,08 xuống 631,68 ảnh/s (−5,31%)**. Loss 20% bước cuối giảm từ **1,8753 xuống 1,8477**. Đây là lượt thử không giúp throughput train. Một giả thuyết là công tính toán tiết kiệm được ở batch 16 chưa bù chi phí chuyển kiểu và cập nhật `GradScaler`. Cần đo lặp và profile chính vòng train AMP để kiểm chứng. Lượt này chỉ bật AMP trong train, nên chênh lệch throughput inference chưa chứng minh lợi ích của AMP cho inference.
- **`workers2`** · Đưa train về FP32, rồi dùng 2 worker để thử giảm thời gian chờ nạp batch. Throughput train giảm từ **667,08 xuống 454,31 ảnh/s (−31,90%)** và inference từ **1.744,07 xuống 181,03 ảnh/s (−89,62%)**. Cold start tăng từ **0,20 lên 9,88 s**. Chi phí tạo process theo `spawn` và chuẩn bị dữ liệu trên Windows là giả thuyết phù hợp với mức tăng cold start. Có thể kiểm tra bằng phép đo riêng thời gian tạo iterator và thời gian lấy batch đầu tiên.
- **`infer64`** · Đặt lại 0 worker, giữ train FP32 với batch 16, rồi tăng batch inference từ 16 lên 64. Throughput inference tăng từ **1.744,07 lên 2.771,12 ảnh/s (+58,89%)**. p95 theo batch tăng từ **6,80 lên 7,75 ms**, cold start từ **199,70 lên 219,12 ms** và agreement vẫn **100%**. Chọn `infer64` để xuất vì đây là lượt có throughput inference cao nhất và đạt kiểm tra agreement. S2 dùng cold start của lượt này. S3 dùng throughput và cold start làm mốc, rồi tính riêng thời gian đợi gom batch và hàng đợi của dịch vụ.

[Pipeline hiện tại](../../lab/s1/pipeline.py) · [Kết quả S1 xuất từ `infer64`](../../results/s1.json)

Các snapshot dưới đây được tái dựng sau khi đo từ pipeline baseline và thay đổi của từng lượt. 16 ký tự đầu của SHA-256 khớp trường `config.pipeline_sha` trong JSON tương ứng.

| Tag | `config.pipeline_sha` | Snapshot |
|---|---|---|
| `amp` | `a0972510abae5e44` | [pipeline.py](snapshots/amp/pipeline.py) |
| `workers2` | `65dcbf5c316b1cb3` | [pipeline.py](snapshots/workers2/pipeline.py) |
