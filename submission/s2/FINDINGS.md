# S2 · Kết quả cụm worker

> Bản nháp phân tích để học viên tự kiểm chứng và diễn đạt lại trước khi nộp.

## 1. Dự đoán và matrix

Tệp dự đoán được commit ở `2c0f25f` trước khi đo. Matrix sau khi sửa executor chạy đủ **12/12 ô**, với 8 worker. Giá trị dưới đây là hệ số tăng tốc so với chạy tuần tự của cùng workload.

| Workload | Threads · dự đoán → đo | Processes · dự đoán → đo | Async · dự đoán → đo |
|---|---:|---:|---:|
| W1 · Tính tuyến đường bằng Python thuần | 1,00× → 1,16× | 2,00× → 2,85× | 1,00× → 1,13× |
| W2 · SHA-256 | 1,50× → 7,81× | 1,00× → 1,91× | 1,00× → 1,01× |
| W3 · Gọi IO cục bộ | 2,00× → 8,09× | 1,00× → 4,97× | 2,00× → 7,92× |

- **W1 · Python thuần.** `processes` đạt **2,85×** so với dự đoán **2,00×**. Mỗi process có interpreter riêng, nên các tác vụ tính toán có thể chạy trên nhiều lõi dù phải trả chi phí `spawn`. Threads **1,16×** và async **1,13×** vẫn gần mốc tuần tự trong kết quả này. GIL giới hạn việc nhiều thread cùng thực thi Python, còn nhánh async của harness chạy hàm tính đồng bộ trong coroutine.
- **W2 · SHA-256.** `threads` đạt **7,81×** so với dự đoán **1,50×**. `hashlib` nhả GIL khi xử lý khối dữ liệu lớn, nên nhiều thread có thể băm đồng thời. Processes đạt **1,91×**. Chi phí tạo process và chuyển tác vụ có thể giải thích một phần khoảng cách so với threads. Async **1,01×** vì hàm hash đồng bộ chiếm vòng lặp đến khi xong.
- **W3 · IO cục bộ.** Threads đạt **8,09×** và async đạt **7,92×**, đều cao hơn dự đoán **2,00×**. Trong lúc một yêu cầu chờ server, yêu cầu khác có thể tiến hành. Processes cũng đạt **4,97×** so với dự đoán **1,00×**, cho thấy phần chờ IO chồng lấp vẫn đem lại lợi ích sau khi tính chi phí khởi động. Các lỗi pickle và `NotImplementedError` ở lượt đầu là lỗi thực thi. Phép đối chiếu trên dùng lượt chạy thành công sau khi sửa.

[Dự đoán ban đầu](predictions.yaml) · [Matrix](../../results/s2/matrix.json) · [Executor](../../lab/s2/executors.py) · [Demo spawn](../../lab/s2/demo_spawn.py)

## 2. Scaling W1 và hệ số Amdahl

| Process | Thời gian (s) | Tăng tốc so với 1 process | Hiệu suất |
|---:|---:|---:|---:|
| 1 | 2,535 | 1,00× | 100% |
| 2 | 1,488 | 1,70× | 85,2% |
| 4 | 1,065 | 2,38× | 59,5% |
| 8 | 0,916 | 2,77× | 34,6% |

Hệ số tuần tự hiệu dụng ước lượng bằng bình phương tối thiểu từ các điểm 2, 4 và 8 process là **`s ≈ 0,2394`**, theo `T(n)/T(1) = s + (1 − s)/n`.

Theo mô hình khớp, khoảng **23,9%** thời gian chuẩn hóa biểu hiện như phần tuần tự hiệu dụng. Phép đo W1 gộp cả tính toán, tạo pool `spawn` và điều phối tác vụ, nên không tách riêng được các chi phí đó từ `s`. Khi tăng từ 4 lên 8 process, thời gian chỉ giảm từ **1,065 xuống 0,916 s** trong khi hiệu suất giảm từ **59,5% xuống 34,6%**. Nếu suy `s` riêng từ từng điểm, kết quả tăng từ **17,4% ở 2 process** lên **27,0% ở 8 process**. Sự chênh lệch cho thấy mô hình một hệ số chỉ xấp xỉ đường đo.

[Số đo scaling W1](../../results/s2/scale_w1_processes.json)

## 3. Shard và so sánh hai policy

Sharding với 4 process xử lý đúng một lần **6.000/6.000 kiện**, **0 mất**, **0 trùng**. Các rank 0–3 nhận lần lượt **1.525, 1.447, 1.481 và 1.547 kiện**. Imbalance `1547 / 1500 ≈ 1,0313×`. [Kết quả shard](../../results/s2/shard.json) · [Mã phân tải](../../lab/s2/shard.py)

Dùng toàn bộ ID kiện làm khóa để các kiện chung kho có thể đến các worker khác nhau. Mỗi process tính cùng giá trị BLAKE2b cho cùng ID rồi lấy phần dư theo số worker, nên cùng một kiện có đúng một rank phụ trách. Rank 3 nhận **1.547 kiện**, nhiều nhất trong bốn rank. Tải trung bình là **6.000/4 = 1.500**, nên tỷ lệ **1,0313×** đạt ngưỡng **1,25×**.

Hai policy mô phỏng trên cùng seed `1815`, cùng cold start **0,2191 s** từ S1, cùng **1.546 tác vụ** và SLO chờ **2 s**.

| Chỉ số | CPU | Queue |
|---|---:|---:|
| p95 wait (s) | 114 | 1 |
| Worker-seconds | 196 | 280 |
| Tổng giây chờ vượt SLO của các tác vụ | 85.482 | 0 |
| Chi phí mô phỏng | 17.292,4 | 280,0 |

Policy CPU chỉ thấy mức sử dụng tối đa **15%**, thấp hơn mục tiêu **60%**, dù hàng đợi có lúc tới **946 tác vụ**. Vì vậy policy giữ một worker. Policy Queue dùng số việc đã xử lý và biến động hàng đợi để ước lượng tải, tính cả worker đang khởi động khi dự phóng công suất rồi giữ worker một thời gian trước khi giảm tải. Ở cùng trace, Queue tăng thêm **84 worker-giây** và giảm p95 wait từ **114 s xuống 1 s**.

Chi phí mô phỏng bằng `worker-seconds + 0,2 × tổng giây chờ vượt SLO`. Policy CPU có chi phí **`196 + 0,2 × 85.482 = 17.292,4`**. Policy Queue có chi phí **`280 + 0,2 × 0 = 280`**, giảm **98,38%**. Chi phí worker cao hơn được bù bởi khoản phạt chờ giảm xuống 0 trên trace này. Với cold start dài hơn, worker mới mất thêm thời gian để góp công suất, nên cần đo lại p95 wait và chi phí trên cùng workload.

[Mô phỏng CPU](../../results/s2/autoscale_cpu_sim.json) · [Mô phỏng Queue](../../results/s2/autoscale_queue_sim.json) · [Cold start S1](../../results/s1.json) · [Kết quả S2 đã export](../../results/s2.json)
