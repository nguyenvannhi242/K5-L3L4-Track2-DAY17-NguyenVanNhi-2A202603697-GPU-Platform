# S1 · Stack GPU

## Môi trường đã kiểm tra

| Tầng | Giá trị quan sát |
|---|---|
| Phần cứng | NVIDIA GeForce RTX 3050 Laptop GPU, 4.096 MiB VRAM, compute capability 8.6 |
| Driver | NVIDIA 581.57 |
| CUDA runtime của PyTorch | 12.8 |
| cuDNN | `91900` theo `torch.backends.cudnn.version()` |
| Framework | PyTorch `2.11.0+cu128`, `cuda_available: true` |
| Hệ điều hành và Python | Windows 11, Python 3.12.11 |

[Kết quả `check env`](../../results/env.json) · [Benchmark xác nhận chạy CUDA](../../results/s1/bench_baseline.json)

### Từ phần cứng đến framework

**RTX 3050 Laptop GPU (4.096 MiB, compute capability 8.6) → driver NVIDIA 581.57 → CUDA runtime 12.8 → cuDNN → PyTorch `2.11.0+cu128`**

Khi ResNet-18 chạy một lớp tích chập trên GPU, PyTorch điều phối các tensor và có thể gọi cuDNN để chọn phép tích chập phù hợp. CUDA runtime cung cấp các thao tác như cấp phát bộ nhớ, chuyển tensor và khởi chạy kernel. Driver kết nối phần mềm chạy trên máy với GPU. `cuda_available: true` xác nhận PyTorch nhận được thiết bị, còn `device: cuda` trong benchmark xác nhận phép đo đã chạy trên CUDA. [Kết quả môi trường](../../results/env.json) · [Benchmark baseline](../../results/s1/bench_baseline.json)

## Hai câu hỏi của đề

1. **Nếu wheel dùng CUDA mới hơn mức driver hỗ trợ.** Lỗi nằm ở tương thích driver–runtime. Nếu driver không đáp ứng mức tối thiểu, quá trình khởi tạo CUDA có thể báo `cudaErrorInsufficientDriver`. Một tính năng riêng của runtime mới có thể báo `cudaErrorCallRequiresNewerDriver` khi được gọi. Kiểm tra phiên bản driver bằng `nvidia-smi`, phiên bản CUDA của wheel bằng `torch.version.cuda`, rồi chạy một phép toán tensor nhỏ trên GPU. Khi đối chiếu, kiểm tra bảng tương thích vì CUDA có hỗ trợ tương thích giữa một số phiên bản phụ. [Tài liệu NVIDIA về tương thích CUDA](https://docs.nvidia.com/deploy/cuda-compatibility/latest/minor-version-compatibility.html) · [Mã lỗi CUDA](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html)
2. **Nếu image chỉ có mã kernel cho `sm_90`.** `sm_90` là compute capability 9.0, trong khi RTX 3050 của máy đo có compute capability 8.6. PyTorch vẫn có thể phát hiện GPU, nhưng kernel sẽ thất bại khi được khởi chạy nếu image thiếu cubin hoặc PTX phù hợp với GPU đích. Dùng bản build có kernel cho `sm_86` hoặc PTX tương thích. [Hướng dẫn NVIDIA về tương thích kiến trúc GPU](https://docs.nvidia.com/cuda/hopper-compatibility-guide/)

[Yêu cầu S1](../../docs/s1-gpu.md)
