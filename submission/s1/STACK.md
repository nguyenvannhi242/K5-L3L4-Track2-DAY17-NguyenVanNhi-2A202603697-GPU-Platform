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

**TỰ VIẾT** · Từ bảng trên, vẽ chuỗi từ phần cứng đến PyTorch. Giải thích driver, CUDA runtime và cuDNN tham gia ở bước nào khi PyTorch chạy một phép tích chập trên GPU.

## Hai câu hỏi của đề

1. **TỰ VIẾT** · Nếu wheel PyTorch được build cho phiên bản CUDA mới hơn mức driver hỗ trợ, lỗi có thể xuất hiện lúc nào và ở tầng nào? Nêu dấu hiệu bạn sẽ dùng để chẩn đoán.
2. **TỰ VIẾT** · Nếu image chỉ build kernel cho `sm_90`, điều gì xảy ra trên máy đo có compute capability 8.6? Giải thích dựa trên thông tin GPU ở trên.

[Yêu cầu S1](../../docs/s1-gpu.md)
