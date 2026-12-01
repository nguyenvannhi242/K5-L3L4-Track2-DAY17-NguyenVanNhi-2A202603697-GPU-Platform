# Báo cáo cá nhân · Lab 17

> Các mục **TỰ VIẾT** là chỗ dành cho phần trình bày cá nhân. Thay các dòng hướng dẫn bằng thông tin và nhận xét của bạn trước khi nộp.

## 1. Thông tin học viên

- **Họ và tên** · Nguyen Van Nhi. **TỰ ĐIỀN** họ tên có dấu theo hồ sơ lớp.
- **MSSV** · `2A202603697`. [MSSV dùng khi đo](../../submission/student.txt)
- **Lớp và email** · **TỰ ĐIỀN** theo hồ sơ lớp.
- **Repo bài nộp** · [Repo GitHub cá nhân](https://github.com/nguyenvannhi242/K5-L3L4-Track2-DAY17-NguyenVanNhi-2A202603697-GPU-Platform)
- **Ngày học Day17** · **TỰ ĐIỀN** theo lịch lớp hoặc LMS.
- **Môi trường** · S1 đo trên RTX 3050 Laptop GPU, Windows 11, Python 3.12.11, PyTorch `2.11.0+cu128`. S2 chạy trên laptop Windows, Python 3.12.11. [GPU và phần mềm](../../results/env.json) · [Kiểm tra laptop](../../results/local.json)
- **Nguồn S1** · Số đo GPU local, `valid: true`. [S1 export](../../results/s1.json)

## 2. Tóm tắt cách làm

**TỰ VIẾT** · Tóm tắt đường đi từ profile GPU đến chạy song song, policy scale và thiết kế LogiX-VN. Nêu checkpoint đã làm, việc còn mở và giới hạn bằng chứng.

## 3. Kết quả và bằng chứng

### S1 — GPU

- **Baseline và profile** · [Benchmark baseline](../../results/s1/bench_baseline.json) · [Profile summary baseline](../../results/s1/profile_baseline_summary.json)
- **Các lượt thử** · [AMP](../../results/s1/bench_amp.json) · [Hai worker](../../results/s1/bench_workers2.json) · [Inference batch 64](../../results/s1/bench_infer64.json)
- **Tag đã export** · `infer64`. [Kết quả S1](../../results/s1.json)
- **TỰ VIẾT** `submission/s1/STACK.md` và `submission/s1/OPTIMISE.md`, rồi chuyển hai đường dẫn này thành link. Mô tả stack GPU, giải thích nút thắt quan sát được trước khi sửa, đối chiếu từng lượt thử và giải thích vì sao một lượt không cải thiện hiệu năng.

### S2 — Cụm worker

- **Dự đoán trước matrix** · Commit `2c0f25f`. [Dự đoán đã lưu](../../submission/s2/predictions.yaml)
- **Spawn và executor** · [Mã demo spawn](../../lab/s2/demo_spawn.py) · [Mã executor](../../lab/s2/executors.py)
- **Matrix, scaling và shard** · [Matrix 8 worker](../../results/s2/matrix.json) · [Scaling W1](../../results/s2/scale_w1_processes.json) · [Shard 4 process](../../results/s2/shard.json)
- **Autoscale** · [Mô phỏng CPU](../../results/s2/autoscale_cpu_sim.json) · [Mô phỏng Queue](../../results/s2/autoscale_queue_sim.json) · [Kết quả S2 đã export](../../results/s2.json)
- **TỰ VIẾT** `submission/s2/FINDINGS.md`, rồi chuyển đường dẫn này thành link. So dự đoán với phép đo, giải thích các ô lệch, diễn giải hệ số `s` của Amdahl và so hai policy theo p95 wait, worker-seconds và chi phí.

### S3 — Thiết kế scale

- **Ứng dụng** · LogiX-VN, phân loại ảnh kiện hàng. [Thông số sizing](../../submission/s3/design.yaml) · [Thuyết minh tám câu hỏi](../../submission/s3/DESIGN.md)
- **Manifest GPU** · [InferenceService](../../submission/s3/manifests/gpu-inference.yaml) · [PVC chứa model](../../submission/s3/manifests/model-repository-pvc.yaml)
- **TỰ VIẾT** · Giải thích lựa chọn về tải 100×, SLO, scaling hoặc chi phí bằng lời của bạn. Nêu các giả định cần kiểm chứng trên cụm. Nếu có bonus, bổ sung lệnh, số đo và cách kiểm chứng.

## 4. Quyết định kỹ thuật

**TỰ VIẾT** · Chọn các quyết định có tác động đến kết quả, dẫn số liệu và commit để giải thích. Chuẩn bị một con số để vấn đáp, ghi nguồn, đơn vị và điều bạn kỳ vọng sẽ đổi khi thay đầu vào.

## 5. Khó khăn và cách xử lý

**TỰ VIẾT** · Mô tả lỗi bạn gặp, dấu hiệu, cách xử lý và kết quả kiểm tra lại. Chọn tình huống bạn có thể giải thích từ log hoặc code của mình.

## 6. Tự đánh giá

- **Kết quả tự kiểm** · [Điểm script công khai](../../results/score_public.json) · [Checkpoints](../../CHECKPOINTS.md) · [Rubric](../../RUBRIC.md)
- **TỰ VIẾT** · Đối chiếu CP1–CP5, ghi mục còn thiếu và phân biệt điểm script ước tính với phần TA chấm. Ghi công cụ AI đã dùng, các việc có AI hỗ trợ và phần bạn tự kiểm chứng.

## 7. Tài liệu tham khảo

**TỰ VIẾT** · Liệt kê tài liệu, code và dữ liệu tham khảo. Với từng nguồn, ghi bạn dùng cho phần nào của bài.
