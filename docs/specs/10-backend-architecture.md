# Kiến trúc backend · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

Bắt đầu với **một ứng dụng FastAPI chia theo nghiệp vụ**. Tách việc có thể chạy sau như lập chỉ mục tài liệu sang worker khi cần. PostgreSQL giữ dữ liệu gốc để kiểm tra quyền, giao dịch và trạng thái mới nhất.

## Cấu trúc API

```text
services/api/
├── app/
│   ├── main.py
│   ├── health.py
│   ├── core/                 # Cấu hình, xác thực, lỗi và nhật ký
│   ├── db/                   # Kết nối, phiên làm việc, giao dịch
│   ├── middleware/           # Theo dõi yêu cầu HTTP
│   ├── events/               # Ghi sự kiện cùng giao dịch
│   ├── modules/
│   │   ├── auth/
│   │   ├── employees/
│   │   ├── onboarding/
│   │   ├── documents/
│   │   ├── chat/
│   │   ├── bookings/
│   │   ├── inventory/
│   │   ├── tickets/
│   │   ├── software_requests/
│   │   ├── approvals/
│   │   ├── leave/
│   │   ├── reports/
│   │   └── predictions/
│   └── shared/               # Thành phần nhỏ dùng chung, như chống ghi trùng
├── migrations/
├── tests/
├── alembic.ini
├── pyproject.toml
└── Dockerfile
```

`main.py` gắn các router nghiệp vụ dưới `/api/v1`. Hai đường kiểm tra `/health/live` và `/health/ready` giữ ở ngoài. Các đường dẫn nghiệp vụ vẫn theo [đặc tả API](06-api-specification.md), kể cả khi tên thư mục bên trong khác tên công khai.

### Một module cần những file nào?

Ví dụ với `modules/tickets/`, bắt đầu bằng ba file đầu, thêm phần còn lại khi phát sinh quy tắc hoặc truy vấn cần tách.

| Tệp | Trách nhiệm | Ví dụ |
|---|---|---|
| `router.py` | Nhận HTTP, lấy phiên, gọi nghiệp vụ và trả phản hồi. | Tiếp nhận `POST /tickets`. |
| `schemas.py` | Kiểm tra hình dạng dữ liệu vào và giới hạn dữ liệu trả về. | Không nhận người gửi do trình duyệt tự khai. |
| `service.py` | Điều phối thao tác và quyết định khi nào hoàn tất giao dịch. | Chỉ cho hủy phiếu còn đủ điều kiện. |
| `permissions.py` | Kiểm tra người gọi và phạm vi hiện hành. | Nhóm cũ mất quyền khi chuyển phiếu. |
| `repository.py` | Đọc, khóa và ghi theo công ty trong giao dịch của dịch vụ. | Khóa phiếu khi IT trả lời cùng lúc An hủy. |
| `models.py` | Ánh xạ bảng và quan hệ. | Phiếu, tin nhắn và lịch sử phiên bản. |
| `exceptions.py` | Mô tả lỗi nghiệp vụ để bộ xử lý chung đổi thành HTTP. | Phiên bản cũ trả 409. |
| `events.py` | Tạo nội dung sự kiện tối thiểu. | Chuyển nhóm chỉ cần trạng thái và nhóm liên quan. |

## Phối hợp giữa các module

| Công việc | Nơi chịu trách nhiệm | Cần phối hợp |
|---|---|---|
| Mời và kích hoạt | `auth` quản lý phiên và tài khoản. `employees` quản lý hồ sơ và quan hệ. | Kích hoạt phải đóng phiên mời và giữ nguyên hồ sơ. |
| Đặt máy | `bookings` giữ lịch và đề xuất cho cả đợt. `inventory` giữ tình trạng và lần giao máy. | Đọc lịch đón từ `onboarding` trước khi giữ chỗ. |
| Cài phần mềm | `software_requests` quản lý từng bản và lần cài. `approvals` quản lý quyết định của Security. | `tickets` giữ hội thoại và điều kiện đóng. Tách phản hồi đầu tiên khỏi duyệt và cài. |
| Hỏi đáp | `chat` điều phối yêu cầu. `documents` kiểm tra nguồn hiện hành. | Các module cá nhân tự cấp dữ liệu được phép đọc. |
| Báo cáo và dự báo | `reports` giới hạn phạm vi xem. `predictions` đọc đầu vào và nhận kết quả dự báo. | Khi mô hình lỗi vẫn cho gửi phiếu. |

Gọi chức năng công khai của module phụ trách. Không ghi trực tiếp bảng của module khác để bỏ qua quy tắc. Với một thao tác thay đổi nhiều bảng, dịch vụ điều phối dùng chung một giao dịch. Từng repository không tự xác nhận giao dịch riêng.

### Ví dụ hai người cùng đặt suất cuối

1. Router đọc phiên và kiểm tra nội dung. `bookings` kiểm tra quyền hiện tại và tra khóa chống gửi trùng.
2. Khóa hồ sơ, lịch, các khung liên quan và máy theo thứ tự trong [thiết kế dữ liệu](05-database-design.md). Đọc lại phiên bản, lịch đón, sức chứa và chủ máy.
3. Nếu đủ điều kiện, lưu lịch, lần thử và sự kiện. Nếu hết suất, lưu riêng lần thử thất bại và sự kiện tương ứng rồi mới trả 409. Lỗi kỹ thuật giữa chừng phải hủy toàn bộ giao dịch.
4. Chỉ trả mã hẹn sau khi lưu thành công. Gửi lại cùng yêu cầu kiểm tra quyền rồi đọc kết quả, không tạo thêm sự kiện.

## Ranh giới giữa API, worker và AI

- `services/api/app/modules/documents/` quyết định bản nào được duyệt, ngày hiệu lực và ai được đọc. API tạo yêu cầu lập chỉ mục cùng lúc với thay đổi tài liệu.
- `services/worker/` nhận việc từ hàng đợi bền vững. Ở mốc đầu dùng PostgreSQL, không cần Kafka. Theo dõi lần thử, chạy lại an toàn và bỏ qua bản đã bị thu hồi. Worker có thể dùng lại mã truy cập dữ liệu của backend qua phụ thuộc đã khai báo. API không nhập mã khởi động worker.
- `packages/contracts/` mô tả tác vụ và sự kiện trao đổi. Mỗi hợp đồng có phiên bản và mẫu kiểm thử. Không sao chép toàn bộ mô hình bảng vào gói này.
- `packages/ai/src/employee_ai/` chứa `rag/` cho chia đoạn, embedding, tìm kiếm, xếp hạng, tạo câu trả lời và trích nguồn. Dùng `agents/`, `tools/`, `guardrails/`, `providers/`, `prompts/` và `observability/` khi đến chức năng tương ứng.
- API truyền bộ lọc quyền vào truy vấn và kiểm tra lại nguồn trước khi đưa cho mô hình, trả lời và mở trích dẫn. Tác nhân chỉ được gọi công cụ cho phép qua cổng kiểm tra quyền. Chỉ người dùng có thẩm quyền mới xác nhận ghi dữ liệu.

## Tự kiểm tra trước khi ghép giao diện

| Mức kiểm tra | Vị trí | Điều cần chứng minh |
|---|---|---|
| Một module | `services/api/tests/` | Từ chối sai quyền, sai phiên bản, hết hạn và các bước không hợp lệ. |
| Thư viện dùng chung | `packages/ai/tests/`, `tests/contracts/` | Gói độc lập với ứng dụng, bên gửi và nhận hiểu cùng dữ liệu. |
| Nhiều thành phần | `tests/integration/` | Dùng PostgreSQL thử để kiểm tra khóa, ghi trùng và phục hồi worker. |
| Toàn hành trình | `tests/e2e/`, `tests/security/` | Trình duyệt, API và bản ghi cuối cùng cùng phản ánh kết quả được phép. |

Bắt đầu [kiểm tra tự động cơ bản](../plans/00-project-bootstrap.md) từ tuần đầu. Đến [kiểm thử phát hành](../plans/75-release-tests.md), mở rộng sang dữ liệu, phân quyền, nâng cấp và quay lui.
