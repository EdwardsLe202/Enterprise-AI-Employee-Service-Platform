# Cấu trúc dự án · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

Mã nguồn và tài liệu nằm trong cùng một kho Git. Ban đầu chỉ cần chạy cổng web, một ứng dụng FastAPI, PostgreSQL và hộp thư thử. Khi làm tìm kiếm tài liệu mới thêm tiến trình nền và thư viện AI. Tạo thư mục khi có công việc đầu tiên cần đến nó.

## Cây thư mục đích

```text
.
├── .github/workflows/       # Kiểm thử tự động, sau đó phát hành
├── apps/portal/             # Giao diện Next.js
├── services/
│   ├── api/                 # API và quy tắc nghiệp vụ
│   └── worker/              # Chạy việc nền, ví dụ lập chỉ mục
├── packages/
│   ├── ai/                  # Tìm nguồn, tạo câu trả lời và điều phối công cụ
│   └── contracts/           # Cấu trúc trao đổi dùng chung giữa các tiến trình
├── data-platform/
│   ├── ingestion/           # Nhận sự kiện
│   ├── streaming/           # Xử lý khi sự kiện đến
│   ├── batch/               # Xử lý theo lô
│   ├── orchestration/       # Lập lịch và chạy bù
│   ├── lakehouse/           # Định nghĩa bảng và phân vùng
│   ├── quality/             # Kiểm tra chất lượng đầu vào
│   └── reconciliation/      # Đối chiếu với nguồn nghiệp vụ
├── ml/
│   ├── datasets/            # Mã tạo, chia và mô tả tập dữ liệu
│   ├── features/            # Tạo đầu vào huấn luyện và dự báo
│   ├── training/            # Huấn luyện, đối chứng và đăng ký phiên bản
│   ├── evaluation/          # Đánh giá mô hình dự báo, phân loại
│   ├── serving/             # Mã chạy dự báo
│   ├── monitoring/          # Theo dõi chất lượng mô hình
│   └── notebooks/           # Phân tích thử có thể tái hiện
├── evaluations/             # Đánh giá câu trả lời và hành động của trợ lý
│   ├── datasets/
│   ├── rag/
│   └── agents/
├── infra/                   # Tạo tài nguyên và cấu hình dịch vụ nền
├── deploy/                  # Đưa ứng dụng, mô hình và chính sách lên môi trường
├── tests/                   # Kiểm thử phối hợp nhiều thành phần
├── fixtures/                # Dữ liệu giả nhỏ và quy tắc tạo mẫu
├── scripts/                 # Lệnh hỗ trợ phát triển có thể chạy lại
├── docs/                    # specs, plans, adr, runbooks, reports
├── .dockerignore
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── compose.yaml
├── Makefile
├── pyproject.toml
├── uv.lock
└── README.md
```

## Thêm từng phần vào lúc nào?

| Khi triển khai | Tạo hoặc mở rộng | Phép thử đầu tiên |
|---|---|---|
| [Khởi tạo](../plans/00-project-bootstrap.md) | Web, API, kiểm thử, cấu hình và quy trình kiểm tra trên GitHub | Mở trang trạng thái rồi tắt, bật PostgreSQL. |
| [Giao diện dùng chung](../plans/README.md#giao-dien) | Bố cục, biểu mẫu và quyền hiển thị | Dùng bàn phím để vào cổng và xem lịch trên màn hình nhỏ. |
| [Lập chỉ mục](../plans/06-policy-indexing.md) | `services/worker/`, `packages/ai/` và hợp đồng tác vụ trong `packages/contracts/` | API và worker cùng đọc được một cấu trúc tác vụ. Chạy lại không nhân đôi tài liệu. |
| [Đánh giá câu trả lời](../plans/11-first-demo.md) | `evaluations/datasets/` và `evaluations/rag/` | Câu trả lời dẫn nhầm mục bị phát hiện. |
| [Dữ liệu sự kiện](../plans/31-event-contract.md) | Hợp đồng sự kiện và `data-platform/` | Chạy lại cùng sự kiện không làm tăng hàng chờ. |
| [Dự báo](../plans/42-response-labels.md) | `ml/` | Phiếu mở lúc 09:10 và trả lời lúc 09:12 có thời gian chờ 2 phút. |
| [Phát hành](../plans/66-service-packaging.md) | Mở rộng `infra/`, `deploy/` và quy trình kiểm thử sẵn có | Dựng lại môi trường sạch và thử quay lui. |

## Quy tắc đóng gói và dùng chung mã

- **Web** dùng npm và `apps/portal/package-lock.json`. Đặt thư mục dựng image là `apps/portal/`. Trình duyệt chỉ gọi API theo đường dẫn cùng tên miền.
- **Python** dùng một uv workspace ở gốc. Bắt đầu với thành viên `services/api`. Chỉ thêm `services/worker`, `packages/ai` và `packages/contracts` khi tạo các gói đó. Mỗi thành viên có `pyproject.toml` riêng, dùng chung `uv.lock` ở gốc. Khai báo rõ phụ thuộc nội bộ và cài đúng nhóm cần cho mỗi tiến trình.
- **Docker** dựng API và worker từ gốc repo để đọc được tệp khóa và các gói dùng chung. Mỗi dịch vụ có Dockerfile riêng. Chỉ sao chép cấu hình và mã cần thiết. Loại bí mật, dữ liệu lớn, kết quả chạy và môi trường cục bộ khỏi ngữ cảnh dựng.
- **Tác vụ dữ liệu và học máy** chạy trong môi trường riêng khi thư viện hoặc phiên bản Python xung đột. Các tác vụ trao đổi theo hợp đồng đã định nghĩa. API không cần cài Spark hoặc các thư viện huấn luyện để mở phiếu.
- **Không tạo vòng phụ thuộc.** API và worker có thể dùng các gói chung. Gói AI và hợp đồng không được nhập mã từ ứng dụng. API giữ quyền quyết định cuối cùng đối với thao tác người dùng.

## Nên đặt tệp ở đâu?

| Câu hỏi | Nơi lưu |
|---|---|
| Kiểm tra riêng một hàm, component hoặc router? | Cạnh thành phần tương ứng, ví dụ `services/api/tests/`, `packages/ai/tests/`, `ml/tests/` hoặc `apps/portal/src/features/chat/`. |
| Cần PostgreSQL thật, nhiều tiến trình hoặc trình duyệt? | `tests/integration/`, `tests/contracts/`, `tests/e2e/`, `tests/security/`, `tests/load/` hoặc `tests/smoke/` theo mục tiêu. |
| Đo chất lượng câu trả lời, nhãn phân loại hay dự báo? | Nguồn trích và công cụ ở `evaluations/`. Chỉ số phân loại, dự báo ở `ml/evaluation/`. |
| Cần tạo hạ tầng hay phát hành ứng dụng? | Terraform, Ansible, quan sát hệ thống ở `infra/`. Helm, KServe và chính sách triển khai ở `deploy/`. |
| Lưu báo cáo nào trong Git? | Chỉ lưu nội dung đã lọc và cần cho bàn giao trong `docs/reports/`. Tách tệp sinh tự động vào `artifacts/` cục bộ hoặc kho tệp riêng. Ghi phiên bản và cách tái tạo, không đưa dữ liệu nhân viên thật vào Git. |
| Ghi quyết định hoặc cách xử lý sự cố? | Lý do chọn giải pháp ở `docs/adr/`, các bước vận hành và phục hồi ở `docs/runbooks/`. |

**Ví dụ xuyên suốt.** HR duyệt hướng dẫn trong cổng web. API lưu quyết định và tác vụ chờ. Worker đọc tác vụ, gọi thư viện AI để lập chỉ mục. Khi An hỏi, API kiểm tra quyền, lấy nguồn qua thư viện AI và trả kết quả cho giao diện. Bộ đánh giá độc lập kiểm tra câu trả lời đã dẫn đúng mục hay chưa.
