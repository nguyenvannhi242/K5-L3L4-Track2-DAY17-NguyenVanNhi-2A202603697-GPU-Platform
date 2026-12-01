# S2 · Kết quả cụm worker

## 1. Dự đoán và matrix

Tệp dự đoán được commit ở `2c0f25f` trước khi đo. Matrix sau khi sửa executor chạy đủ **12/12 ô**, với 8 worker. Giá trị dưới đây là hệ số tăng tốc so với chạy tuần tự của cùng workload.

| Workload | Threads · dự đoán → đo | Processes · dự đoán → đo | Async · dự đoán → đo |
|---|---:|---:|---:|
| W1 · Tính tuyến đường bằng Python thuần | 1,00× → 1,16× | 2,00× → 2,85× | 1,00× → 1,13× |
| W2 · SHA-256 | 1,50× → 7,81× | 1,00× → 1,91× | 1,00× → 1,01× |
| W3 · Gọi IO cục bộ | 2,00× → 8,09× | 1,00× → 4,97× | 2,00× → 7,92× |

**TỰ VIẾT** · Giải thích các ô lệch dự đoán theo từng workload. Đối chiếu đặc tính của tác vụ với GIL, thời gian chờ IO và chi phí khởi động process. Nếu dùng lỗi lần chạy đầu để giải thích, ghi rõ sự khác biệt giữa lỗi thực thi và số đo sau khi sửa.

[Dự đoán ban đầu](predictions.yaml) · [Matrix](../../results/s2/matrix.json) · [Executor](../../lab/s2/executors.py) · [Demo spawn](../../lab/s2/demo_spawn.py)

## 2. Scaling W1 và hệ số Amdahl

| Process | Thời gian (s) | Tăng tốc so với 1 process | Hiệu suất |
|---:|---:|---:|---:|
| 1 | 2,535 | 1,00× | 100% |
| 2 | 1,488 | 1,70× | 85,2% |
| 4 | 1,065 | 2,38× | 59,5% |
| 8 | 0,916 | 2,77× | 34,6% |

Hệ số tuần tự hiệu dụng ước lượng bằng bình phương tối thiểu từ các điểm 2, 4 và 8 process là **`s ≈ 0,2394`**, theo `T(n)/T(1) = s + (1 − s)/n`.

**TỰ VIẾT** · Diễn giải `s` trong phép đo này, phần nào thuộc workload và phần nào có thể đến từ khởi động hoặc điều phối. Giải thích vì sao hiệu suất giảm khi số process tăng.

[Số đo scaling W1](../../results/s2/scale_w1_processes.json)

## 3. Shard và so sánh hai policy

Sharding với 4 process xử lý đúng một lần **6.000/6.000 kiện**, **0 mất**, **0 trùng**. Các rank 0–3 nhận lần lượt **1.525, 1.447, 1.481 và 1.547 kiện**. Imbalance `1547 / 1500 ≈ 1,0313×`. [Kết quả shard](../../results/s2/shard.json) · [Mã phân tải](../../lab/s2/shard.py)

**TỰ VIẾT** · Giải thích cách chọn khóa shard và hàm băm giữa các process. Dùng số kiện theo rank để giải thích cách tính imbalance.

Hai policy mô phỏng trên cùng seed `1815`, cùng cold start **0,2191 s** từ S1, cùng **1.546 tác vụ** và SLO chờ **2 s**.

| Chỉ số | CPU | Queue |
|---|---:|---:|
| p95 wait (s) | 114 | 1 |
| Worker-seconds | 196 | 280 |
| Tổng giây chờ vượt SLO của các tác vụ | 85.482 | 0 |
| Chi phí mô phỏng | 17.292,4 | 280,0 |

**TỰ VIẾT** · Giải thích vì sao hai policy phản ứng khác nhau với hàng đợi. Tính lại chi phí bằng `worker-seconds + 0,2 × tổng giây chờ vượt SLO`. Dùng số liệu của bạn để giải thích đánh đổi giữa thêm worker và giảm thời gian chờ.

[Mô phỏng CPU](../../results/s2/autoscale_cpu_sim.json) · [Mô phỏng Queue](../../results/s2/autoscale_queue_sim.json) · [Cold start S1](../../results/s1.json) · [Kết quả S2 đã export](../../results/s2.json)
