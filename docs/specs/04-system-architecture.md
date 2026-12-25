# Kiến trúc hệ thống · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

An cần xem được giờ hẹn ngay khi HR thay đổi lịch, kể cả khi báo cáo cuối ngày chưa chạy. Vì vậy, dịch vụ nghiệp vụ đọc lịch trực tiếp từ PostgreSQL. Tìm kiếm tài liệu, dự báo và báo cáo có thể cập nhật theo nhịp riêng.

API và worker dùng chung [thư viện AI và hợp đồng dữ liệu](08-project-structure.md). Thêm worker ở bước lập chỉ mục đầu tiên để xử lý tài liệu nền. Khi chat, API kiểm tra quyền và gọi thư viện AI trực tiếp. Xem [luồng giao diện](09-frontend-architecture.md) và [ranh giới module backend](10-backend-architecture.md).

## 1. Kiến trúc đích

Mỗi khối biểu diễn một trách nhiệm. Ở hai mốc đầu, các chức năng nghiệp vụ cùng nằm trong một ứng dụng FastAPI, chia theo mô-đun. Các nhánh nét đứt nối tới phần thí nghiệm ở mốc 3. Sơ đồ chi tiết bên dưới trình bày cách dữ liệu đến mô hình.

```mermaid
flowchart TD
    U["Nhân viên, quản lý, HR, IT và Security"] --> W["Cổng web Next.js"]
    W --> A["FastAPI kiểm tra phiên và quyền"]
    A --> B["Lịch, thiết bị, phiếu và phê duyệt"]
    A --> R["Tách ý và chọn nguồn"]
    R --> P["Tìm quy định theo quyền"]
    R -->|Đọc hồ sơ| B
    P --> Q[("Qdrant")]
    P --> L["LLM diễn giải đoạn đã kiểm tra"]
    B --> D[("PostgreSQL và sự kiện nghiệp vụ")]
    I["Worker lập chỉ mục tài liệu"] -->|Nhận việc và đối chiếu phiên bản| D
    I -->|Ghi chỉ mục đã kiểm tra| Q
    B -.-> O["OR-Tools đề xuất lịch"]
    R -.-> G["LangGraph và cổng MCP"]
    G -.->|Chỉ đọc hoặc soạn nháp| B
    G -.->|Tìm và mở nguồn| P
    D -.-> E["Luồng sự kiện và kho dữ liệu"]
    E -.-> M["Huấn luyện và phục vụ dự báo"]
    B -.->|Lấy ước lượng nếu có| M
```

**Cách đọc sơ đồ.** Các mũi tên chỉ đường gọi dịch vụ hoặc chuyển dữ liệu. Câu trả lời quay về qua FastAPI. Trước khi trả, API rà lại quyền, kiểm tra nguồn và ghép số liệu gốc vào từng ý. Điều phối bằng quy tắc và điều phối qua LangGraph là hai phương án để so sánh trên cùng bộ câu hỏi. Mỗi lượt chỉ dùng một phương án.

## 2. Dựng gì ở từng mốc?

| Mốc | Thành phần cần chạy | Cách kiểm tra trước khi đi tiếp |
|---|---|---|
| 1 · Tra cứu | Docker Compose chạy Next.js, FastAPI, PostgreSQL, hộp thư thử, kho tệp cục bộ, worker lập chỉ mục, Qdrant, bộ mã hóa BGE-M3 và llama.cpp. Dùng quy tắc tách ý. | Đổi giờ của An rồi hỏi lại. Thử mở lịch người khác và mở lại nguồn đã thu hồi. Bản nháp chưa tạo phiếu. |
| 2 · MVP | Mở thêm mô-đun lịch, thiết bị, phiếu và phê duyệt trong FastAPI. Lưu thay đổi và sự kiện trong cùng giao dịch. Chạy pytest và ghi vết hội thoại đã lọc trong Langfuse. | Chạy từ dữ liệu mẫu, thử tranh suất cuối, hủy lặp và thu hồi phê duyệt khi đang cài. Tắt toàn bộ phần phân tích vẫn gửi được phiếu. |
| 3 · Thí nghiệm | Bật riêng từng nhóm xử lý sự kiện, chạy lô, huấn luyện, tác nhân, tối ưu và triển khai thử. Đánh giá riêng [phân loại câu hỏi](02-prd.md#phan-loai-cau-hoi) nếu đủ dữ liệu. | So kết quả với cách cũ. Ghi cấu hình, chi phí, lỗi và quyết định giữ hoặc thay từng thành phần theo [khung chấm điểm](02-prd.md#cham-diem). |

## 3. Nguồn dữ liệu và quyền quyết định

| Câu hỏi | Nơi lấy câu trả lời | Khi thiếu dữ liệu hoặc mất quyền |
|---|---|---|
| “Mai em gặp ai, lúc nào?” | Dịch vụ hồ sơ đọc lịch hiện hành và quan hệ quản lý từ PostgreSQL. | Báo chưa xác minh được. Không lấy lại giờ trong cuộc trò chuyện cũ. |
| “Em nhận máy thế nào?” | Kho tệp lưu tài liệu gốc. PostgreSQL lưu phạm vi, phiên bản và hiệu lực. Qdrant tìm đoạn liên quan. | Loại nguồn không còn hiệu lực. Nếu còn mâu thuẫn, gợi ý hỏi HR. |
| “Em có lịch nhận máy chưa?” | Dịch vụ lịch kiểm tra mã hẹn đã lưu. OR-Tools chỉ [gợi ý giờ nhận máy](02-prd.md#xep-lich-ca-dot). | Chưa có mã hẹn thì hiển thị đề xuất. Không báo đã đặt. |
| “DBeaver đã cài chưa?” | Dịch vụ phiếu đọc kết quả do Helpdesk ghi trên đúng thiết bị, tách khỏi quyết định Security. | Nếu mới duyệt, hiển thị “Đã duyệt, chờ cài”. Nếu phần mềm đã cài nhưng Security từ chối duyệt lại, hiển thị “Cần khắc phục” cho đến khi xử lý xong. |
| “Bao lâu IT trả lời?” | Dịch vụ dự báo dùng dữ liệu ngay trước khi mở phiếu. | Chỉ hiện trạng thái nếu số chờ thiếu, trễ quá 60 giây hoặc dự báo không hợp lệ. |

**Đọc và ghi.** Máy chủ lấy danh tính từ phiên và kiểm tra lại quan hệ với từng đối tượng. Khi HR đổi quản lý, phiên của quản lý cũ mất quyền với hồ sơ ngay ở lần đọc tiếp theo. Khi mở tài liệu phải kiểm tra lại trên bản hiện hành, kể cả khi người dùng còn đường dẫn cũ.

### 3.1. Lưu kết quả đặt máy và sự kiện cùng lúc

Khi người dùng xác nhận, dịch vụ kiểm tra quyền và mã thao tác cho đặt lịch, gửi phiếu hoặc duyệt cài đặt. Trong một giao dịch PostgreSQL, dịch vụ kiểm tra phiên bản và chỗ trống, lưu kết quả, cập nhật lịch sử và ghi một sự kiện vào bảng chờ phát (outbox). Debezium chỉ chuyển sự kiện sau khi giao dịch đã hoàn tất.

| Kết quả | Đối tượng phát sự kiện | Thay đổi được lưu |
|---|---|---|
| `BOOKING_CONFIRMED` | `BOOKING` | Tạo lịch, giữ máy và trừ một suất. |
| `BOOKING_REJECTED_NO_CAPACITY` | `BOOKING_ATTEMPT` | Lưu lần xác nhận bị từ chối vì hết suất và lý do. Giữ nguyên lịch cũ, số máy và sức chứa. |
| `BOOKING_CANCELLED` | `BOOKING` | Hủy lịch, trả máy và suất đã giữ đúng một lần. |
| `BOOKING_RESCHEDULED` | `BOOKING` | Giữ suất mới và nhả suất cũ trong cùng giao dịch. Lưu một sự kiện đổi lịch. |

**Hết suất vẫn là một kết quả được lưu.** Ví dụ hai người cùng xác nhận suất cuối. Một người nhận mã hẹn. Giao dịch của người còn lại vẫn hoàn tất, ghi một lần bị từ chối cùng sự kiện để Flink nhận được. Quy tắc này áp dụng cả khi đổi lịch. Chỉ xem danh sách giờ trống, sai quyền hay trùng lịch đón đều không được tính là lần xác nhận hết suất.

**Lỗi kỹ thuật.** Nếu lỗi ghi khiến giao dịch bị hủy (rollback), cả thay đổi nghiệp vụ lẫn bản ghi outbox đều bị hủy. Khi mất kết nối chưa rõ kết quả, tra lại bằng mã thao tác cũ. Gửi lặp cùng thao tác đã lưu chỉ trả kết quả sau khi kiểm tra quyền, không sinh lần thử hay sự kiện mới. Muốn thử đặt lần nữa, người dùng xác nhận một thao tác mới.

## 4. Dữ liệu, dự báo và báo cáo ở mốc 3

```mermaid
flowchart TD
    DB[("PostgreSQL và outbox")] --> CDC["Debezium đọc thay đổi"]
    CDC --> K["Kafka chuyển sự kiện"]
    K --> F["Flink kiểm tra phiên bản và loại trùng"]
    F --> FE["Feast Push và Redis"]
    F --> CEP["Flink CEP phát hiện hai lần hết chỗ"]
    K --> RAW["Kho sự kiện gốc"]
    RAW --> SP["Airflow điều phối Spark"]
    SP --> ICE[("Iceberg lưu ba lớp")]
    ICE --> TR["Trino đối chiếu hai kho"]
    DB --> TR
    TR --> RP["Báo cáo tại mốc chốt"]
    ICE --> T["Kubeflow Pipelines và MLflow"]
    DB -->|Lịch sử đã biết lúc dự báo| T
    T -->|Mô hình được duyệt| KS["KServe"]
    API["FastAPI tạo phiếu"] --> P["Dự báo P50 và P90"]
    P --> FE
    P --> KS
```

### 4.1. Cấu trúc sự kiện dùng chung

Mỗi sự kiện định danh đối tượng vừa thay đổi. Có thể dùng cùng cấu trúc cho `TICKET`, `BOOKING`, `BOOKING_ATTEMPT`, `APPROVAL`, `EMPLOYEE` và `DOCUMENT`. Chỉ sự kiện liên quan đến phiếu mới cần mã phiếu. Ví dụ An xác nhận một suất vừa hết chỗ trước khi gửi yêu cầu cho IT. Trong ví dụ, phần trong dấu `< >` mô tả giá trị cần điền.

```json
{
  "event_id": "<sự kiện hết suất>",
  "event_type": "BOOKING_REJECTED_NO_CAPACITY",
  "tenant_id": "<công ty của An>",
  "aggregate_type": "BOOKING_ATTEMPT",
  "aggregate_id": "<lần đặt lịch của An>",
  "aggregate_version": 1,
  "schema_version": 1,
  "occurred_at": "2027-01-04T09:30:00+07:00",
  "correlation_id": "<chuỗi thao tác đặt lịch>",
  "payload": {
    "employee_id": "<hồ sơ của An>",
    "office_id": "<văn phòng Hà Nội>"
  }
}
```

| Trường | Quy ước |
|---|---|
| `event_id`, `event_type` | Mã duy nhất của sự kiện và tên kết quả. Khi phát lại, giữ nguyên mã để bên nhận loại trùng. |
| `tenant_id`, `aggregate_type`, `aggregate_id` | Cùng xác định một đối tượng trong công ty. Với `TICKET`, mã đối tượng là mã phiếu. Khi hết suất, mã đối tượng là mã lần thử, kể cả khi chưa có lịch. |
| `aggregate_version`, `schema_version` | Trường đầu tăng theo từng thay đổi của cùng đối tượng. Trường sau xác định phiên bản cấu trúc dùng để đọc sự kiện. |
| `occurred_at`, `correlation_id` | Giờ phát sinh có múi giờ và mã liên kết các bước của yêu cầu. Bên nhận ghi thêm `received_at` để đo độ trễ. Mã liên kết chỉ dùng để truy vết. |
| `payload` | Dữ liệu tối thiểu theo loại sự kiện. Các sự kiện đặt máy mang mã người và văn phòng. Với đổi lịch, dùng văn phòng nhận máy mới để xét lần thành công. |

### 4.2. Phát hiện hai lần hết suất

Sau khi loại bản phát lại theo `event_id`, Flink CEP nhóm theo `tenant_id`, `payload.employee_id` và `payload.office_id`. Tính theo `occurred_at`. Hai sự kiện `BOOKING_REJECTED_NO_CAPACITY` có mã lần thử khác nhau cách nhau tối đa 10 phút thì gợi ý nhờ IT. Nếu có `BOOKING_CONFIRMED` hoặc `BOOKING_RESCHEDULED` xen giữa, bắt đầu đếm lại. Hủy lịch không phải một lần hết suất.

**Ca kiểm tra.** Lần thử A lúc 09:30 bị từ chối. Bản phát lại A lúc 09:31 vẫn chỉ tính một lần. Lần thử B lúc 09:40 cũng hết suất thì đủ điều kiện gợi ý. Nếu An đã đặt hoặc đổi lịch thành công lúc 09:35, B là lần đầu của chuỗi mới. Không tự tạo phiếu trong cả hai trường hợp.

### 4.3. Xử lý phiếu và dự báo

1. **Đếm trực tuyến.** Với `TICKET`, Flink so trạng thái trước và sau của từng phiếu. Chuyển trước phản hồi làm giảm nhóm cũ và tăng nhóm mới. Nếu thiếu phiên bản, đánh dấu số liệu liên quan chưa dùng được và đối soát nguồn. Sự kiện đặt máy không làm thay đổi số phiếu chờ.
2. **Chụp dữ liệu cho từng phiếu.** Trước khi lưu phiếu, API lấy số chờ qua Feast nếu sẵn có. Lưu giá trị, nhóm ban đầu và mốc đã xử lý đầy đủ cùng phiếu. Sau khi lưu mới yêu cầu KServe dự báo trên bộ giá trị đã chụp. Khi phiếu mới làm số chờ tăng từ 3 lên 4, mô hình của chính phiếu đó vẫn nhận 3. Nếu đọc thất bại, bỏ qua dự báo.
3. **Dựng báo cáo.** Iceberg lưu dữ liệu gốc, dữ liệu sạch có lịch sử và bảng báo cáo. Lô thiếu khóa bị cách ly trước khi công bố. Trino đối chiếu với PostgreSQL cùng mốc. DataHub cho phép lần từ chỉ số trên báo cáo về lô và nguồn ban đầu.
4. **Học và chọn mô hình.** Ghép lịch sử đã biết khi mở phiếu với phản hồi đầu tiên đã quan sát được tại mốc chốt. So LightGBM với hai phân vị lịch sử theo [cách đánh giá dự báo](02-prd.md#du-bao-thoi-gian-cho). MLflow lưu phiên bản, chỉ số và chi phí. Evidently hỗ trợ phân biệt lô lỗi với thay đổi kéo dài. Chỉ học lại khi có đủ nhãn và thấy chất lượng suy giảm. Giữ bản cũ nếu ứng viên không đạt.

## 5. Trợ lý tiếng Việt

- **Chọn nguồn trả lời.** Câu “Em còn bao nhiêu ngày phép và xin nghỉ thế nào?” cần cả API số dư và tài liệu chính sách. Thử [phân loại nhiều ý](02-prd.md#phan-loai-cau-hoi) và so với quy tắc tách ý ban đầu. Dự đoán nhãn không cấp thêm quyền. Nếu thiếu tự tin, hỏi lại trước khi đề xuất thao tác.
- **Tra cứu tài liệu.** Lọc công ty, văn phòng, nhóm người đọc và ngày áp dụng trước khi tìm. Thử lần lượt tìm theo nghĩa, kết hợp từ khóa BM25 rồi xếp hạng lại. Kiểm tra từng đoạn trước khi đưa vào mô hình ngôn ngữ. Hàng đợi lập chỉ mục có thể chạy lại theo mã tài liệu và phiên bản. HR thu hồi bản cũ có hiệu lực ngay cả khi hàng đợi đang dừng.
- **Quyền của trợ lý.** LangGraph chọn tác nhân chính sách hoặc hỗ trợ. Cổng MCP áp dụng [bảng phân quyền công cụ](02-prd.md#quyen-tro-ly) và kiểm tra quyền hiện tại của người hỏi. Tác nhân hỗ trợ gọi `get_my_leave_balance` cho phần số dư. Tác nhân chính sách dùng `search_policy` và `open_document` cho phần thủ tục. Hai tác nhân dùng chung hạn mức của một lượt. Lệnh chỉ được đọc dữ liệu hợp lệ hoặc soạn nháp. Việc gửi, duyệt và xác nhận kết quả luôn qua dịch vụ nghiệp vụ với đúng người thao tác.

## 6. Phát hành và phục hồi

GitHub Actions kiểm tra API và web ngay từ tuần đầu. Trước phát hành, mở rộng quy trình để thử các giới hạn và ca sai quyền. Ký gói bằng Cosign, kiểm soát gói được triển khai bằng Kyverno. Môi trường thử trên GCP dùng Terraform và Ansible để dựng, Helm triển khai lên Kubernetes, kho bí mật cấp thông tin truy cập và GCS lưu mô hình đã chọn. Thử nạp lại trên máy sạch, ghi chi phí rồi gỡ tài nguyên.

Khi có tải từ Locust, theo dõi số bản sao do KEDA điều chỉnh. Từ cảnh báo Prometheus trên Grafana, lần theo mã truy vết OpenTelemetry trong Jaeger tới nhật ký Loki và chuỗi gọi đã lọc trong Langfuse. Không lưu mã mời, mã xác minh hoặc nội dung phiếu thô.

Nếu bản mới trả 08:30 khi lịch đã đổi thành 09:00, dừng mở rộng và tự quay lui bản ứng dụng cùng cấu hình tương thích. Kiểm tra lại giờ, quyền bị thu hồi và phiếu đã ghi trước khi mở lại lưu lượng. Giữ dữ liệu nghiệp vụ hiện tại. Ghi số lượt bị ảnh hưởng, thời gian phục hồi và kết quả vào [bảng minh chứng](02-prd.md#cham-diem).
