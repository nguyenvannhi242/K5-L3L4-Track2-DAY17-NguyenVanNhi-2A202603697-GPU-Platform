# Báo cáo cá nhân · Lab 17

> Bản nháp để học viên kiểm chứng và diễn đạt lại trước khi nộp.

## 1. Thông tin học viên

- **Họ và tên** · Nguyễn Văn Nhi
- **MSSV** · `2A202603697`. [MSSV dùng khi đo](../../submission/student.txt)
- **Lớp** ·L3 - Track 2
- **Email** ·nguyenvannhi224@gmail.com
- **Repo bài nộp** · [Repo GitHub cá nhân](https://github.com/nguyenvannhi242/K5-L3L4-Track2-DAY17-NguyenVanNhi-2A202603697-GPU-Platform)
- **Ngày học Day17** ·01/12/2026
- **Môi trường** · S1 đo trên RTX 3050 Laptop GPU, Windows 11, Python 3.12.11, PyTorch `2.11.0+cu128`. S2 chạy trên laptop Windows, Python 3.12.11. [GPU và phần mềm](../../results/env.json) · [Kiểm tra laptop](../../results/local.json)
- **Nguồn S1** · Số đo GPU local, `valid: true`. [S1 export](../../results/s1.json)

## 2. Tóm tắt cách làm

Sau khi kiểm tra GPU, `spawn` và IO cục bộ (CP1), bài lab đo baseline rồi profile một bước train trước khi thử AMP, đổi số worker và tăng batch inference (CP2). Qua S2, dự đoán được commit trước khi chạy matrix. Sau khi sửa executor, matrix và phép đo W1 cho thấy các workload hưởng lợi từ những cách chạy song song khác nhau (CP3). Sharding kiểm tra mỗi kiện có đúng một worker phụ trách. Mô phỏng autoscale dùng cold start từ S1 để tính độ trễ khi thêm worker (CP4). Cuối cùng, số liệu hai phần được dùng làm mốc để sizing LogiX-VN và viết hai manifest cho tầng GPU (CP5). Các kết quả triển khai, chất lượng phân loại kiện thật và SLO đầu cuối vẫn cần đo trên hệ thống thực tế. [Các checkpoint](../../CHECKPOINTS.md)

## 3. Kết quả và bằng chứng

### S1 — GPU

- **Baseline và profile** · [Benchmark baseline](../../results/s1/bench_baseline.json) · [Profile summary baseline](../../results/s1/profile_baseline_summary.json)
- **Các lượt thử** · [AMP](../../results/s1/bench_amp.json) · [Hai worker](../../results/s1/bench_workers2.json) · [Inference batch 64](../../results/s1/bench_infer64.json)
- **Tag đã export** · `infer64`. [Kết quả S1](../../results/s1.json)
- **Kết quả chính** · Profile ghi **7,76 ms/bước** chờ batch và **31,31 ms/bước** cho phần truyền dữ liệu, train và đồng bộ. AMP chậm hơn baseline **5,31%** về throughput train ở batch 16. Cấu hình `infer64` nâng throughput inference từ **1.744,07 lên 2.771,12 ảnh/s**, trong khi p95 tăng từ **6,80 lên 7,75 ms mỗi batch**. [STACK.md](../../submission/s1/STACK.md) · [OPTIMISE.md](../../submission/s1/OPTIMISE.md)

### S2 — Cụm worker

- **Dự đoán trước matrix** · Commit `2c0f25f`. [Dự đoán đã lưu](../../submission/s2/predictions.yaml)
- **Spawn và executor** · [Mã demo spawn](../../lab/s2/demo_spawn.py) · [Mã executor](../../lab/s2/executors.py)
- **Matrix, scaling và shard** · [Matrix 8 worker](../../results/s2/matrix.json) · [Scaling W1](../../results/s2/scale_w1_processes.json) · [Shard 4 process](../../results/s2/shard.json)
- **Autoscale** · [Mô phỏng CPU](../../results/s2/autoscale_cpu_sim.json) · [Mô phỏng Queue](../../results/s2/autoscale_queue_sim.json) · [Kết quả S2 đã export](../../results/s2.json)
- **Kết quả chính** · Matrix đủ **12/12 ô**. Với 8 worker, W2 dùng threads đạt **7,81×**, cao hơn dự đoán **1,50×**. Hệ số tuần tự hiệu dụng của W1 là **`s ≈ 0,2394`**, tính từ thời gian chạy có cả khởi động và điều phối process. Shard xử lý đúng một lần **6.000 kiện**, imbalance **1,0313×**. Queue policy dùng thêm **84 worker-giây** so với CPU policy và giảm p95 wait từ **114 s xuống 1 s** trên cùng trace. [FINDINGS.md](../../submission/s2/FINDINGS.md)

### S3 — Thiết kế scale

- **Ứng dụng** · LogiX-VN, phân loại ảnh kiện hàng. [Thông số sizing](../../submission/s3/design.yaml) · [Thuyết minh tám câu hỏi](../../submission/s3/DESIGN.md)
- **Manifest GPU** · [InferenceService](../../submission/s3/manifests/gpu-inference.yaml) · [PVC chứa model](../../submission/s3/manifests/model-repository-pvc.yaml)
- **Kết quả thiết kế** · Giả định **100 trạm × 5 ảnh/s** đưa tải đỉnh lên **500 ảnh/s**, với SLO đầu cuối **p95 100 ms**. Ở mức sử dụng mục tiêu 70%, sizing cho **15 replica gateway và 1 replica GPU**. Độ sâu hàng đợi là tín hiệu scale dự kiến dựa trên S2. Manifest hiện khai báo một replica GPU cố định với readiness theo trạng thái model. Cần đo batch thực tế, cold start và p95 đầu cuối trên cụm trước khi xác nhận sizing. [Giả định và công thức](../../submission/s3/design.yaml)

## 4. Quyết định kỹ thuật

- **Chọn `infer64` làm mốc cho S2/S3.** Tăng batch inference từ 16 lên 64 cải thiện throughput **58,89%** và giữ agreement **100%**. Độ trễ p95 của benchmark tính theo batch. Khi tải thưa hoặc giới hạn thời gian gom batch, batch phục vụ có thể nhỏ hơn, nên throughput thực tế cần được đo lại. [S1 export](../../results/s1.json) · [Benchmark `infer64`](../../results/s1/bench_infer64.json)
- **Dùng độ sâu hàng đợi để scale.** Trong S2, CPU chỉ lên **15%** khi hàng đợi của policy CPU có lúc đạt **946 tác vụ**. Policy Queue giảm chi phí mô phỏng từ **17.292,4 xuống 280,0**. Nếu cold start tăng, worker mới sẽ góp công suất muộn hơn, nên cần xem lại thời gian chờ và lượng worker sẵn sàng. [So sánh hai policy](../../submission/s2/FINDINGS.md) · [Mã policy](../../lab/s2/policy.py)
- **Số chuẩn bị vấn đáp** · Cold start `T_cold_s` của S1 là **0,2191 s**, đo trong lượt inference đầu, gồm chuẩn bị model và chạy batch đầu tiên. S3 giả định cold start triển khai **2 s**. Ở 500 ảnh/s, `500 × 2` cho khoảng **1.000 ảnh đến trong thời gian đó**. Phần việc thực sự dồn lại còn phụ thuộc năng lực của các replica đã Ready. [Định nghĩa phép đo](../../lab/s1/bench.py) · [Sizing S3](../../submission/s3/DESIGN.md)

Commit `6e1f4a2` ghi lại code, số đo và sizing. Commit `a314559` thêm manifest GPU.

## 5. Khó khăn và cách xử lý

- **Terminal Windows báo `UnicodeEncodeError` khi CLI in dấu `✓`.** Chạy Python với `-X utf8` để các lệnh kiểm tra in được kết quả. `check local` sau đó xác nhận cả spawn pool và IO server đều đạt. [Kết quả kiểm tra laptop](../../results/local.json)
- **Matrix ban đầu lỗi pickle với `run_processes.<locals>.<lambda>`.** Chuyển hàm gọi tác vụ lên cấp module để process con có thể import và giữ `spawn`. Bổ sung giới hạn concurrency cho async IO và đưa đoạn tạo pool của demo vào khối `__main__`. Sau khi sửa, `s2 spawn` chạy thành công và matrix có đủ **12/12 ô**. [Executor](../../lab/s2/executors.py) · [Demo spawn](../../lab/s2/demo_spawn.py) · [Matrix sau khi sửa](../../results/s2/matrix.json)

## 6. Tự đánh giá

- **Kết quả tự kiểm** · [Điểm script công khai](../../results/score_public.json) · [Checkpoints](../../CHECKPOINTS.md) · [Rubric](../../RUBRIC.md)
- **Tiến độ** · `status` ghi **14/14 mục hiện diện**. `grade` báo **63/67 điểm script ước tính**. S3 đạt **19/19** kiểm tra nhất quán. Bốn điểm script còn thiếu thuộc hai tiêu chí tăng tốc S1 với ngưỡng GPU tạm thời. Phần chấm của TA và vấn đáp nằm ngoài kết quả này.
- **Giới hạn bằng chứng** · S1 đo trên một GPU local với CIFAR-10. S2 autoscale là mô phỏng. S3 đã kiểm tra phép tính và YAML, còn cần nạp model, nối autoscaler và đo p95 đầu cuối trên cụm để xác nhận các giả định triển khai.
- **AI và phần tự kiểm chứng** · Codex hỗ trợ đọc đề, thao tác môi trường và chạy lệnh đo, sửa code, soạn manifest và chuẩn bị bản nháp tài liệu. Dự đoán S2 và các giả định sizing chính do người học cung cấp. Trước khi nộp, đối chiếu bảng với JSON do lệnh sinh ra, tính lại một ví dụ về Amdahl hoặc chi phí, rồi diễn đạt kết luận bằng lời của mình. [Quy định dùng AI](../../RULES.md)

## 7. Tài liệu tham khảo

- Repo đề bài cung cấp workload, cách đo, hợp đồng file và rubric. [Hướng dẫn S1](../../docs/s1-gpu.md) · [Hướng dẫn S2](../../docs/s2-cluster.md) · [Hướng dẫn S3](../../docs/s3-design.md)
- Dữ liệu benchmark S1 lấy từ CIFAR-10. Bản archive được tải qua nguồn Keras và đối chiếu SHA-256 trước khi tạo tập con của lab. [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html) · [Nguồn và SHA-256 của Keras](https://raw.githubusercontent.com/keras-team/keras/master/keras/src/datasets/cifar10.py)
- Tài liệu NVIDIA dùng để tra tương thích driver, CUDA runtime và kiến trúc GPU trong `STACK.md`. [Tương thích CUDA](https://docs.nvidia.com/deploy/cuda-compatibility/latest/minor-version-compatibility.html) · [Tương thích kiến trúc GPU](https://docs.nvidia.com/cuda/hopper-compatibility-guide/)
- Tài liệu KServe và Triton dùng để chọn cấu trúc predictor, cấu hình batch và cách tải model trong thiết kế S3. [Custom predictor](https://kserve.github.io/website/docs/model-serving/predictive-inference/frameworks/custom-predictor) · [Cấu hình model Triton](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html) · [Quản lý model Triton](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_management.html)
