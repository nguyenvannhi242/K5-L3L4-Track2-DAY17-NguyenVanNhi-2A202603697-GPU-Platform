# LogiX-VN · Phân loại ảnh kiện hàng ở tải 100×

Thiết kế dùng hai tầng để phục vụ **500 ảnh/s** với mục tiêu **p95 đầu cuối 100 ms**. Kịch bản cơ sở cần **15 replica gateway và 1 replica GPU**. Đây là sizing từ các giả định và số đo trong lab. Năng lực phục vụ và p95 đầu cuối cần được xác nhận bằng tải mô phỏng của 100 trạm. [Thông số thiết kế](design.yaml)

## 1. Ứng dụng và tải

Camera ở trạm gửi một ảnh cho mỗi request. Gateway kiểm tra ảnh, giải mã, đổi kích thước và chuẩn hóa theo đầu vào của ResNet-18. Model trả nhãn cho trạm để chọn làn phân loại. SLO **p95 ≤ 100 ms** tính từ lúc trạm gửi request đến lúc nhận nhãn, bao gồm mạng, hàng đợi và gom batch. Mục tiêu này giả định trạm cần quyết định trong cùng chu kỳ xử lý kiện. Cần đối chiếu với thời gian thực tế từ lúc chụp đến điểm rẽ của băng chuyền.

Một trạm gửi **5 ảnh/s** ở giờ cao điểm. Nếu **100 trạm** cùng đạt tốc độ đó, tải đỉnh là `100 × 5 = 500 request/s`. Với tỷ lệ đỉnh/trung bình giả định là **3**, tải trung bình là khoảng **166,7 request/s**. Dùng log theo trạm để kiểm tra tần suất gửi ảnh, tỷ lệ đỉnh/trung bình và mức độ trùng nhau của các đợt tải cao. Kịch bản nhạy cảm dùng **1.000 ảnh/s**, tương đương 10 ảnh/s mỗi trạm.

## 2. Nút thắt và bằng chứng

| Bước | Giới hạn dự kiến | Số liệu và cách áp dụng |
|---|---|---|
| Nhận ảnh và chờ phản hồi nội bộ | IO | W3 đo 96 lượt gọi tuần tự trong **6,057 s**, tương đương **15,85 lượt/s** hay **63 ms/lượt**. Bốn lượt IO đồng thời cho khoảng 63 lượt/s trong điều kiện lý tưởng. Sizing dùng **50 request/s/replica** để chừa chỗ cho giải mã và điều phối. |
| Giải mã, resize và chuẩn hóa ảnh | CPU | Các bước này tiêu tốn CPU của gateway. W3 chỉ mô phỏng lượt gọi IO. Cần đo tải CPU và thời gian decode theo kích thước ảnh thật để kiểm tra giả định 50 request/s/replica. |
| Gom batch và chạy ResNet-18 | Hàng đợi và GPU | S1 `infer64` đạt **2.771,12 ảnh/s**, **p95 7,749 ms mỗi batch** và cold start **0,2191 s** trên RTX 3050. Ở 500 ảnh/s, 20 ms chỉ gom được khoảng 10 ảnh nếu tải đến đều. Thiết kế lấy **1.385,5 ảnh/s/replica** từ 50% throughput S1 đã làm tròn. Đây là giả định cho batch nhỏ hơn và cần đo lại trên Triton. |

Số replica cho thấy gateway cần được mở rộng sớm nếu giữ các giả định trên. Khi kiểm thử, theo dõi riêng thời gian xử lý gateway, tuổi ảnh trong hàng đợi, kích thước batch và thời gian chạy model để xác định bước nào làm vượt SLO. Benchmark dùng CIFAR-10, nên cần đánh giá riêng chất lượng nhãn trên ảnh kiện hàng của trạm. [Số đo S1](../../results/s1.json) · [Số đo S2](../../results/s2.json)

## 3. Sizing, định luật Little và cold start

Mỗi ảnh đi qua cả hai tầng nên `load_share = 1,0` cho từng tầng. Với tải đến tầng `λ_tầng = peak_rps × load_share`, năng lực một replica `X` và mục tiêu sử dụng `ρ = 0,7`, số replica giờ cao điểm là `ceil(λ_tầng / (X × ρ))`. Lượng request đang ở mỗi tầng theo Little là `L = λ_tầng × W`, với `W` tính bằng giây.

| Tầng | `X` (request/s/replica) | Replica min | Replica ở 500 ảnh/s | `W` dùng để sizing | `L` | Ảnh đến trong cold start `λ_tầng × T_cold` |
|---|---:|---:|---:|---:|---:|---:|
| `gateway-preprocess` | 50 | 2 | `ceil(500 / 35) = 15` | 0,063 s từ mốc W3 | 31,5 | `500 × 5 = 2.500` |
| `gpu-inference` | 1.385,5 | 1 | `ceil(500 / 969,85) = 1` | 0,030 s giả định bảo thủ, gồm tối đa 20 ms gom batch và 10 ms suy luận | 15 | `500 × 2 = 1.000` |

Các giá trị `W` là đầu vào ước lượng cho sizing. Khi có log, tính lại Little bằng thời gian trung bình quan sát được tại từng tầng. Các mốc cold start **5 s cho gateway** và **2 s cho GPU** là giả định triển khai. Cold start S1 **0,2191 s** chỉ đo lượt suy luận trong lab, trong khi thời gian Ready của pod còn phụ thuộc vào môi trường chạy và chu kỳ probe.

`λ_tầng × T_cold` cho biết số ảnh đến khi replica mới đang khởi động. Lượng hàng đợi thực tế tăng theo phần tải vượt năng lực của các replica đã Ready. Hai gateway là mức sàn lúc ít tải. Ở mức trung bình 166,7 ảnh/s, công thức cho **5 gateway**. Giữ một GPU Ready để tránh phải chờ khởi động ngay khi có ảnh. Ở **1.000 ảnh/s**, cấu hình 50% throughput S1 cần **29 gateway và 2 GPU**. Nếu thực đo đạt 75% throughput S1 thì kịch bản 1.000 ảnh/s cần **1 GPU** theo công thức, với điều kiện vẫn đạt p95 đầu cuối. [Thông số thiết kế](design.yaml)

## 4. Kiến trúc và tín hiệu scale

```mermaid
flowchart LR
    station["Camera tại trạm"] ==> gateway["Deployment gateway-preprocess"]
    gateway ==> batch_queue["Hàng đợi có giới hạn và gom batch"]
    batch_queue ==> inference["KServe gpu-inference trên Triton"]
    inference ==> result["Nhãn trả về trạm"]
    repository[("Kho model ONNX")] --> inference
    gateway -.-> metrics["Độ sâu hàng đợi và tuổi ảnh cũ nhất"]
    batch_queue -.-> metrics
    metrics -.->|"Tín hiệu scale dự kiến"| gateway
    metrics -.->|"Tín hiệu scale dự kiến"| inference
    classDef pipeline fill:#0f291e,stroke:#22c55e,stroke-width:2px,color:#ffffff
    classDef dataStore fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#ffffff
    classDef checkStep fill:#2e2204,stroke:#f59e0b,stroke-width:2px,color:#ffffff
    class gateway,inference pipeline
    class repository dataStore
    class metrics checkStep
```

> **Ý nghĩa kỹ thuật** Luồng request đi qua gateway và hàng đợi inference. Độ sâu hàng đợi báo nhu cầu thêm replica. Tuổi ảnh cũ nhất báo nguy cơ trễ, để gateway giới hạn tải hoặc chuyển kiện sang kiểm tra tay.

`gateway-preprocess` chạy dưới dạng Deployment. Đo số request chờ được nhận và xử lý ở tầng này. Tầng `gpu-inference` dùng KServe InferenceService, lấy tín hiệu từ số ảnh chờ gom batch và suy luận. Với đợt tăng tải đã biết trước, có thể tăng replica trước giờ cao điểm để bù cold start. Khi scale theo hàng đợi, phân biệt replica đang khởi động với replica Ready và giảm replica sau một khoảng tải thấp ổn định.

Trong mô phỏng S2, worker IO chỉ đạt tối đa **15% CPU** dù hàng đợi của policy CPU lên tới **946 tác vụ**. Với cùng seed `1815` và cold start từ S1, p95 wait giảm từ **114 s** xuống **1 s** khi dùng policy hàng đợi. Kết quả này hỗ trợ chọn tín hiệu scale. Mô phỏng S2 dùng một workload và SLO riêng, nên cần chỉnh ngưỡng bằng tải LogiX-VN để đánh giá mục tiêu 100 ms. Manifest hiện khai báo một replica GPU cố định cho sizing cơ sở. Cần nối metric hàng đợi với autoscaler để thực hiện thiết kế scale. [Mô phỏng CPU](../../results/s2/autoscale_cpu_sim.json) · [Mô phỏng Queue](../../results/s2/autoscale_queue_sim.json)

## 5. GPU và chia sẻ tài nguyên

Sizing lấy **RTX 3050 Laptop GPU 4 GiB** làm mốc vì S1 đo trên thiết bị đó. Ở tải đỉnh cơ sở cần **1 GPU riêng cho mỗi replica × 1 replica = 1 GPU**. Kịch bản 1.000 ảnh/s cần **2 GPU** theo giả định năng lực 50%. Khi chọn GPU triển khai, chạy lại benchmark với batch và runtime thực tế trước khi dùng cùng sizing.

GPU dành riêng giúp giới hạn tranh chấp VRAM và giữ độ trễ dễ dự đoán trong giờ phân loại. Thiết kế cơ sở giả định một team vận hành và pool GPU cấp riêng, nên chưa dùng time-slicing, MPS hay MIG. Nếu thêm team, cấp ngân sách GPU theo namespace để workload của team khác không chiếm công suất phục vụ ảnh. Chưa cần Kueue cho đường suy luận trực tuyến của Lab. Có thể xem xét Kueue nếu bổ sung các job huấn luyện hoặc batch dùng chung cụm. [Cấu hình GPU](design.yaml)

## 6. Manifest tầng `gpu-inference`

| Manifest | Nội dung |
|---|---|
| [gpu-inference.yaml](manifests/gpu-inference.yaml) | KServe `InferenceService` ở chế độ Standard, chạy Triton trên cổng 8080. Cả request và limit của `nvidia.com/gpu` đều là số nguyên **1**. `startupProbe` và `readinessProbe` gọi `/v2/models/parcel_classifier/ready`. Replica chỉ nhận traffic khi Triton báo model cụ thể đã sẵn sàng. |
| [model-repository-pvc.yaml](manifests/model-repository-pvc.yaml) | PVC **1 GiB**, `ReadWriteMany`, để các replica trên nhiều node có thể đọc cùng kho model. Container mount kho này chỉ đọc tại `/models`. |

Để chạy trên cụm cần có KServe, node có tài nguyên `nvidia.com/gpu`, storage class hỗ trợ `ReadWriteMany`, và hai tệp `parcel_classifier/1/model.onnx` và `parcel_classifier/config.pbtxt` trên PVC. Trong cấu hình Triton, chọn `KIND_GPU` và giới hạn thời gian gom batch bằng `max_queue_delay_microseconds: 20000`. Khi thử readiness trên cụm thử nghiệm, quan sát replica với kho thiếu model, sau đó chép model hợp lệ vào kho, khởi động lại predictor và kiểm tra trạng thái Ready. Triton mặc định tải model khi khởi động. Lab chưa có kết quả chạy thử trên cụm. [Cấu hình model Triton](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html) · [Cách Triton tải model](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_management.html)

## 7. Tình huống hỏng, phát hiện và phản ứng

| Tình huống | Metric phát hiện | Phản ứng |
|---|---|---|
| Camera gửi JPEG lỗi hoặc ảnh sai kích thước | Tỷ lệ từ chối ảnh và lỗi decode theo mã trạm | Từ chối tại gateway, yêu cầu chụp lại và báo trạm nếu lỗi kéo dài. |
| Nhiều trạm đồng loạt gửi ảnh, làm hàng đợi dồn | Tuổi ảnh cũ nhất, độ sâu hàng đợi và p95 đầu cuối | Scale theo hàng đợi khi đã nối autoscaler, giới hạn tốc độ gửi theo trạm và chuyển kiện quá hạn sang làn kiểm tra tay. |
| Mẫu batch làm GPU hết VRAM hoặc phiên bản model mới tải lỗi | Số lần CUDA OOM, lỗi tải model và số replica Ready | Chỉ đưa replica Ready vào phục vụ. Giảm batch tối đa nếu thiếu VRAM. Hoàn tác về bản model ổn định nếu bản mới tải lỗi. |

## 8. Chi phí và phương án rẻ hơn

Với giá **giả định 0,50 USD/GPU-giờ**, mức tối thiểu chạy một GPU cả ngày là `1 × 24 = 24 GPU-giờ/ngày`. Sizing ở tải đỉnh cơ sở vẫn là một GPU, nên nếu giữ mức đó suốt ngày thì cũng dùng **24 GPU-giờ/ngày**, tương đương **12 USD/ngày**. Ở trung bình `500 / 3` request/s, một ngày có **14,4 triệu request**. Chi phí GPU quy đổi bằng `12 × 1.000 / 14.400.000 ≈ 0,00083 USD/1.000 request`. Phép tính chỉ bao gồm GPU. [Giả định chi phí](design.yaml)

Phương án rẻ hơn là tắt GPU theo lịch ngoài ca, nếu log xác nhận các trạm chỉ cần phục vụ **16 giờ/ngày**. Khi đó chi phí giả định là **8 USD/ngày**, giảm **4 USD/ngày**. Cần khởi động trước giờ vào ca và chỉ mở luồng nhận ảnh sau khi model Ready. Request ngoài lịch phải chờ hoặc chuyển sang phân loại thủ công, vì vậy phương án này chỉ phù hợp nếu quy trình vận hành chấp nhận khoảng thời gian không phục vụ tự động.
