# Thiết kế cơ sở dữ liệu · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

An dùng cùng một mã hồ sơ từ lúc mở thư mời đến khi nhận máy và xin cài phần mềm. Nếu An đổi quản lý hoặc đổi máy, hệ thống cần lưu lịch sử và kiểm tra lại ai được xem hồ sơ.

## 1. Quy ước dữ liệu

PostgreSQL lưu dữ liệu nghiệp vụ và lịch sử thay đổi.

- `tenants` có khóa chính `id`. Mọi bảng khác mặc định có `tenant_id` tham chiếu `tenants.id`, `id` và `created_at`. Khóa chính (PK) là `(tenant_id, id)` trừ khi có ghi khác. Các bảng dưới đây lược các cột chung.
- Mọi khóa ngoại (FK) giữa hai bảng của doanh nghiệp đều ghép `tenant_id` với mã được dẫn chiếu. Ví dụ `tickets(tenant_id, requester_id) → employees(tenant_id, id)`. Mọi ràng buộc duy nhất ký hiệu `U(...)` và chỉ mục đều bắt đầu bằng `tenant_id`, trừ khi nêu rõ ngoại lệ.
- Mã nội bộ và các khóa ngoại dùng `uuid`. Những cột chỉ người thao tác như `created_by`, `confirmed_by` và `verified_by` tham chiếu `employees` trong cùng công ty. Các trường `*_at` dùng `timestamptz`, `*_date` dùng `date`, phiên bản dùng số nguyên dương, mã trạng thái dùng `text` với `CHECK` giới hạn tập giá trị. `?` chỉ cột được phép để trống. Các trường mô tả còn lại dùng `text` nếu không ghi kiểu khác.
- Các đối tượng thay đổi có `version bigint` bắt đầu từ 1. Cập nhật có điều kiện theo phiên bản đã đọc. Lịch sử chỉ thêm dòng. Không xóa dây chuyền hồ sơ, quyết định và lịch sử khi vô hiệu hóa tài khoản.
- Trong sơ đồ, `||` nghĩa là đúng một, `o|` là không hoặc một, `o{` là không hoặc nhiều. Sơ đồ tập trung vào quan hệ chính. Bảng và quy tắc bên dưới mô tả thêm các quan hệ với người thao tác.

**Khóa ghép.** Khi cần kiểm tra cả mã đối tượng và người sở hữu, khai báo thêm khóa duy nhất trên đúng bộ cột tham chiếu. Ví dụ `invitations` có `U(id, employee_id)` để `sessions(tenant_id, invitation_id, employee_id)` luôn trỏ tới lời mời của đúng nhân viên. Áp dụng tương tự cho tài khoản, người giữ thiết bị và phiên bản được duyệt.

**Phân tách công ty.** Máy chủ xác định công ty và người thao tác từ phiên đã xác minh. Đề xuất dùng Row Level Security trên các bảng nghiệp vụ, đặt ngữ cảnh công ty trong từng giao dịch và từ chối khi thiếu ngữ cảnh. Tài khoản chạy ứng dụng không sở hữu bảng và không được bỏ qua chính sách. Các dịch vụ vẫn phải kiểm tra quyền với từng hồ sơ, tài liệu, phiếu và thiết bị. Khi trả kết nối về nhóm dùng chung, không giữ ngữ cảnh của phiên trước.

## 2. Một hồ sơ, hai cách đăng nhập

`employees.id` là mã ổn định của người nhận việc từ trước ngày đầu. Thư mời hết hiệu lực không làm mất lịch hay phiếu của An vì chúng đều gắn với hồ sơ này.

```mermaid
erDiagram
    tenants ||--o{ offices : "có"
    offices ||--o{ employees : "văn phòng hiện tại"
    employees ||--o{ invitations : "nhận"
    invitations ||--o{ otp_challenges : "xác minh"
    employees ||--o| accounts : "kích hoạt"
    employees ||--o{ sessions : "đăng nhập"
    employees ||--o{ role_grants : "được giao"
    employees ||--o{ assignments : "lịch sử công tác"
    departments ||--o{ assignments : "thuộc phòng"
```

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `tenants` | `code, name` | `code` duy nhất toàn hệ thống. |
| `offices` | `code, name, timezone` | `U(code)`. Ví dụ HN dùng `Asia/Ho_Chi_Minh`. |
| `departments` | `code, name` | `U(code)`. Phòng ban của nhân viên có thể khác nhóm nhận phiếu. |
| `employees` | `employee_no, display_name, office_id, lifecycle, start_date, version` | `U(employee_no)`. Đề xuất các giai đoạn `PRE_HIRE`, `ONBOARDING`, `ACTIVE`, `OFFBOARDING`, `INACTIVE`. Quyền đăng nhập còn phụ thuộc tình trạng phiên và tài khoản. |
| `assignments` | `employee_id, department_id, manager_id?, valid_from_at, valid_to_at?, recorded_at` | Cả nhân viên và quản lý đều tham chiếu `employees`. Người quản lý khác người được quản lý. Các khoảng công tác của một nhân viên không chồng lấn. |
| `invitations` | `employee_id, code, recipient, token_digest, expires_at, revoked_at?` | `U(code)`. Chỉ một lời mời chưa bị thu hồi cho mỗi hồ sơ. Khi cấp lại, đóng lời mời trước. |
| `otp_challenges` | `invitation_id, verifier, expires_at, consumed_at?, failed_count int` | Kiểm tra hạn và đánh dấu đã dùng trong cùng giao dịch. Không lưu mã dùng một lần dạng rõ. |
| `accounts` | `employee_id, issuer, subject, activated_at, disabled_at?` | `U(employee_id)`, `U(issuer, subject)`. Ghép hồ sơ bằng liên kết đã xác minh, không tự ghép theo tên. |
| `sessions` | `employee_id, invitation_id?, account_id?, expires_at, revoked_at?` | Đúng một trong hai nguồn đăng nhập. FK ghép thêm `employee_id` để nguồn phiên luôn thuộc đúng hồ sơ. |
| `role_grants` | `employee_id, role_code, office_id?, granted_at, revoked_at?` | Phạm vi theo công ty hoặc văn phòng. Mã vai trò trong MVP gồm `EMPLOYEE`, `HR_OPERATIONS`, `LINE_MANAGER`, `IT_HELPDESK` và `SECURITY`. |
| `onboarding_tasks` | `employee_id, task_code, label, responsible_role, due_at?, completed_at?, completed_by?` | `U(employee_id, task_code)`. Chỉ người có quyền mới đánh dấu hoàn thành. Việc nhận máy hoàn tất khi IT ghi bàn giao. |
| `leave_balances` | `employee_id, period_start_date, remaining_days numeric(7,2), as_of_at` | `U(employee_id, period_start_date)`. Dữ liệu mô phỏng từ HR, chỉ đọc cho chính người có tài khoản đã kích hoạt. |

**Khi An được kích hoạt.** Khóa hồ sơ của An, tạo liên kết tài khoản, cấp quyền nhân viên, thu hồi các lời mời và phiên mời rồi lưu cùng lúc. An đăng nhập lại bằng tài khoản công ty. Trước kích hoạt, An dùng thư mời để xem lịch, đọc hướng dẫn được phép, đặt máy và gửi phiếu thông thường. Không suy quyền nhân viên từ việc đã có dòng trong `employees`.

**Khi đổi quản lý.** Đóng khoảng cũ tại thời điểm hiệu lực và mở khoảng mới. Quyền xem lịch đón và danh sách việc cần làm đòi hỏi cả vai trò `LINE_MANAGER` lẫn quan hệ trực tiếp còn hiệu lực. Với báo cáo lịch sử, tra quan hệ tại thời điểm sự kiện. Nếu An chuyển nhóm ngày 15, sự kiện của ngày 14 đến muộn vẫn thuộc nhóm cũ.

## 3. Tài liệu và trích dẫn

```mermaid
erDiagram
    documents ||--|{ document_versions : "có phiên bản"
    document_versions ||--o{ document_audiences : "cho phép đọc"
    document_versions ||--o{ document_sections : "chia theo mục"
    document_sections ||--o{ turn_citations : "được trích dẫn"
    chat_turns ||--o{ turn_citations : "dẫn nguồn"
    chat_turns ||--o{ turn_intents : "nhận diện ý"
    chat_turns ||--o{ tool_calls : "gọi công cụ"
```

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `documents` | `code, title, version` | `U(code)`. Mã tài liệu chỉ cần duy nhất trong từng công ty. |
| `document_versions` | `document_id, revision int, file_key, content_digest, status, valid_from_date, valid_to_date?, approved_by?, approved_at?, revoked_at?` | `U(document_id, revision)`. Trạng thái `DRAFT`, `APPROVED`, `REVOKED`. Nhập lại cùng phiên bản và nội dung không tạo bản mới. Khác nội dung phải tăng số bản. |
| `document_audiences` | `document_version_id, office_id, audience_code` | `U(document_version_id, office_id, audience_code)`. Mỗi dòng cho phép một nhóm người đọc tại một văn phòng, gồm cả nhóm người có thư mời. |
| `document_sections` | `document_version_id, section_code, heading, source_locator, index_status` | `U(document_version_id, section_code)`. `source_locator` trỏ tới đúng mục trong tệp. Dùng mã mục nội bộ và công ty để lập chỉ mục. |

**Ví dụ hướng dẫn nhận máy, bản 2, mục 1.** File gốc nằm trong kho tệp. Qdrant và chỉ mục từ khóa lưu đoạn tìm kiếm có mã mục, công ty, phạm vi và phiên bản. Trước khi tìm, API giới hạn vào tập phiên bản đã duyệt, đúng văn phòng, nhóm người đọc và ngày áp dụng. Kiểm tra lại bằng PostgreSQL trước khi đưa đoạn cho mô hình, khi trả câu trả lời và khi mở liên kết.

Nếu HR thu hồi bản 2, đánh dấu thu hồi trước khi yêu cầu xóa chỉ mục. Lượt hỏi sau và liên kết cũ đều bị chặn ngay. Khi có hai phiên bản mâu thuẫn hoặc chỉ mục mới chưa sẵn sàng, trả phần đã xác minh và báo thiếu căn cứ. Trợ lý lấy giờ hẹn và số ngày phép trực tiếp từ dữ liệu nghiệp vụ.

## 4. Lịch hẹn, suất nhận máy và bàn giao

```mermaid
erDiagram
    employees ||--o{ appointments : "có lịch đón"
    employees ||--o{ batch_members : "tham gia"
    onboarding_batches ||--o{ batch_members : "gồm"
    batch_members ||--o{ bookings : "đặt lịch"
    handover_slots ||--o{ bookings : "có suất"
    devices ||--o{ bookings : "được giữ"
    bookings o|--o{ booking_attempts : "liên quan"
    devices ||--o{ device_assignments : "lịch sử giao"
    employees ||--o{ device_assignments : "nhận máy"
```

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `appointments` | `employee_id, office_id, kind, starts_at, ends_at, location, cancelled_at?, version` | `kind` là `WELCOME` hoặc `ORIENTATION`. Thư mời dẫn tới hồ sơ của An. Giờ đón lấy từ bảng này. |
| `onboarding_batches` | `code, office_id, start_date, end_date` | `U(code)`. Một đợt tiếp nhận tại một văn phòng. |
| `batch_members` | `batch_id, employee_id, device_type` | `U(batch_id, employee_id)`. Xác định người cần máy và loại máy. |
| `availability_windows` | `batch_member_id, starts_at, ends_at` | Mỗi người có thể khai nhiều khoảng rảnh. |
| `handover_slots` | `office_id, starts_at, ends_at, capacity int, version` | Sức chứa dương. MVP dùng các khung không chồng nhau trong cùng văn phòng, dùng chung cho các loại máy. |
| `devices` | `asset_tag, office_id, device_type, service_status, version` | `U(asset_tag)`. Chỉ xét máy sẵn sàng sử dụng, không bảo trì hoặc đã loại bỏ. |
| `bookings` | `code, batch_id, employee_id, slot_id, device_id, status, confirmed_at, cancelled_at?, handed_over_at?, version` | `U(code)`. FK tới `batch_members` qua đợt và nhân viên. `CONFIRMED` giữ máy, `HANDED_OVER` đã giao, `CANCELLED` đã hủy. Đổi lịch giữ mã hẹn. |
| `booking_attempts` | `operation_id, employee_id, batch_id, requested_slot_id, booking_id?, outcome, occurred_at` | `U(operation_id)`. Một lần xác nhận đặt hoặc đổi. Hết chỗ lần đầu có thể chưa có `booking_id`. |
| `device_assignments` | `device_id, employee_id, booking_id?, assigned_at, returned_at?` | Một máy chỉ có một người giữ tại một thời điểm. Nếu giao qua lịch, máy và người phải khớp lịch. Giữ dòng cũ khi thu hồi. |
| `allocation_runs` | `batch_id, method, input_ref, solver_status, elapsed_ms int, created_by` | Lưu phương pháp, dữ liệu đầu vào, kết quả và thời gian tính mỗi lần so sánh ở mốc 3. |
| `allocation_results` | `run_id, batch_member_id, slot_id?, reason?, wait_minutes int?` | `U(run_id, batch_member_id)`. Thành viên phải thuộc đúng đợt. Có suất thì lưu giờ và phút chờ, không có suất thì ghi lý do. |

### 4.1. Tính chỗ trống

Khung giờ dùng khoảng `[bắt đầu, kết thúc)` với giờ kết thúc lớn hơn giờ bắt đầu. Hiển thị theo múi giờ văn phòng. Hai khoảng trùng khi `start_a < end_b` và `start_b < end_a`. An gặp quản lý 09:00–09:30 có thể nhận máy từ 09:30. Dữ liệu [xếp lịch cho ba người](02-prd.md#xep-lich-ca-dot) là bộ thử riêng.

- **Suất còn lại** bằng sức chứa trừ số lịch `CONFIRMED` hoặc `HANDED_OVER` của khung. Đếm cả người đã được giao để tránh cấp lại một suất trong cùng khung.
- **Máy còn lại** là máy đúng loại, đúng văn phòng, dùng được, chưa có lịch giữ và chưa giao cho ai. Một laptop đã giữ cho khung 09:30 không thể tiếp tục được giữ cho người khác lúc 10:00.
- **Xếp lịch cho cả đợt.** Chạy cách chọn giờ sớm nhất và OR-Tools trên cùng dữ liệu đầu vào. Lưu từng phương án để so sánh. Đề xuất chưa chiếm máy hoặc suất.

### 4.2. Hai người tranh suất cuối

1. Kiểm tra phiên và mã thao tác theo mục 7. Khóa hồ sơ nhân viên, lịch hiện có, các khung liên quan theo thứ tự mã cố định rồi khóa máy cần giữ. Các đường sửa lịch đón, sức chứa hoặc bàn giao cũng phải tuân thủ thứ tự khóa chung.
2. Đọc lại lịch bắt buộc, khoảng rảnh, tình trạng máy và sức chứa dưới khóa. Khi đổi, loại chính lịch đang đổi khỏi phép tính. Không giải phóng máy cũ trước khi có phương án thay thế hợp lệ.
3. Nếu thành công, lưu lịch, kết quả lần thử và sự kiện `BOOKING_CONFIRMED` hoặc `BOOKING_RESCHEDULED`. Nếu hết suất, vẫn hoàn tất giao dịch lưu `booking_attempts` và `BOOKING_REJECTED_NO_CAPACITY` trên đối tượng `BOOKING_ATTEMPT`. Giữ nguyên các lịch. Sai quyền hoặc xung đột giờ không tính là hết suất.
4. Khi hủy trước giờ bắt đầu và chưa giao máy, đổi trạng thái đúng một lần và ghi `BOOKING_CANCELLED`. Các phép đếm tự giải phóng chỗ và máy. Khi IT bàn giao, chuyển lịch thành `HANDED_OVER` và tạo `device_assignments` cùng giao dịch.

Ba chỉ mục sau minh họa những giới hạn PostgreSQL có thể kiểm tra trực tiếp. Sức chứa của cả khung và quyền sở hữu giữa nhiều bảng vẫn cần giao dịch ở trên.

```sql
CREATE UNIQUE INDEX uq_booking_person_batch
    ON bookings (tenant_id, batch_id, employee_id)
    WHERE status IN ('CONFIRMED', 'HANDED_OVER');

CREATE UNIQUE INDEX uq_device_reservation
    ON bookings (tenant_id, device_id)
    WHERE status = 'CONFIRMED';

CREATE UNIQUE INDEX uq_device_holder
    ON device_assignments (tenant_id, device_id)
    WHERE returned_at IS NULL;
```

## 5. Phiếu hỗ trợ và phản hồi đầu tiên

```mermaid
erDiagram
    employees ||--o{ tickets : "gửi"
    service_groups ||--o{ tickets : "phụ trách"
    tickets ||--o{ ticket_messages : "trao đổi"
    tickets ||--|{ ticket_history : "đổi trạng thái hoặc nhóm"
    tickets ||--o| ticket_features : "đầu vào khi mở"
    ticket_features ||--o{ ticket_predictions : "ước lượng"
```

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `service_groups` | `code, office_id, team_type` | `U(code)`. Nhóm xử lý HR hoặc IT theo văn phòng. |
| `group_memberships` | `group_id, employee_id, valid_from_at, valid_to_at?` | Phải có vai trò phù hợp và còn thuộc nhóm mới được xử lý phiếu. |
| `tickets` | `code, requester_id, office_id, category, subject, initial_group_id, current_group_id, assignee_id?, parent_ticket_id?, ticket_status, opened_at, first_response_at?, cancelled_at?, closed_at?, final_message_id?, version` | `U(code)`. Người gửi và người được giao tham chiếu `employees`. Giữ nhóm ban đầu cho dự báo. `parent_ticket_id` tham chiếu phiếu cũ khi cần hỗ trợ tiếp. |
| `ticket_messages` | `ticket_id, author_id?, message_type, body, sent_at, operation_id` | `U(operation_id)`. Tách câu hỏi, phản hồi công khai của người phụ trách, ghi chú nội bộ và thông báo tự động. Chỉ tiến trình hệ thống mới được để trống tác giả. |
| `ticket_history` | `ticket_id, ticket_version, group_id, ticket_status, first_response_at?, occurred_at, recorded_at, operation_id` | `U(ticket_id, ticket_version)`. Lưu ảnh chụp sau mỗi thay đổi, kể cả lúc mở phiếu. Thứ tự xử lý theo phiên bản. |

**Cách ghi.** Bản nháp chưa tạo dòng `tickets`. Khi người gửi xác nhận, lưu phiếu `WAITING`, nội dung ban đầu, lịch sử phiên bản 1 và sự kiện trong một giao dịch. Người dùng đọc phiếu của chính mình. Nhóm cũ mất quyền khi chuyển phiếu, người xử lý cũ được bỏ khỏi phân công. Mã phiếu cha không cấp quyền mở phiếu đó.

| Thay đổi | Điều kiện và kết quả | Ảnh hưởng số chờ |
|---|---|---|
| Phản hồi đầu tiên | Khóa phiếu `WAITING`, ghi tin công khai của người phụ trách và đặt `first_response_at = sent_at`, chuyển `RESPONDED`. | Nhóm hiện tại giảm 1. |
| Ghi chú, thư tự động hoặc phản hồi tiếp | Không đặt hoặc ghi đè mốc phản hồi đầu tiên. | Không đổi. |
| Chuyển nhóm | Giữ nguyên `opened_at` và `initial_group_id`. Đổi `current_group_id` và tăng phiên bản. | Khi còn chờ, nhóm cũ giảm 1, nhóm mới tăng 1. Sau phản hồi thì cả hai không đổi. |
| Hủy | Chỉ chủ phiếu đang chờ, chưa từng chuyển xét duyệt và chưa bắt đầu cài mới được hủy. Chuyển `CANCELLED`, ghi `cancelled_at`. | Giảm 1 đúng một lần. |
| Đóng | Từ `RESPONDED`, kiểm tra kết quả cuối theo mục 6 nếu có yêu cầu phần mềm. Chuyển `CLOSED` và ghi `closed_at`. | Không đổi. |

Khi An hủy đúng lúc IT trả lời, cả hai cùng khóa dòng phiếu và kiểm tra phiên bản. Chỉ thao tác hợp lệ đầu tiên được ghi. Phiếu `WAITING` và `CANCELLED` bắt buộc có `first_response_at IS NULL`. Phiếu `RESPONDED` và `CLOSED` phải có thời điểm này từ lúc mở trở đi. Phiếu đã hủy hoặc đóng không mở lại.

**Truy vấn đối soát tại thời điểm hiện tại.** Dùng nhóm làm bảng gốc để nhóm hết phiếu vẫn hiện số 0. `$1` là công ty lấy từ phiên. Chỉ cấp kết quả trong phạm vi nhóm được phép xem.

```sql
SELECT g.id AS group_id, count(t.id) AS waiting_count
FROM service_groups AS g
LEFT JOIN tickets AS t
  ON t.tenant_id = g.tenant_id
 AND t.current_group_id = g.id
 AND t.ticket_status = 'WAITING'
 AND t.first_response_at IS NULL
WHERE g.tenant_id = $1
GROUP BY g.id;
```

Khi cần đối soát quá khứ, chọn phiên bản mới nhất của **từng phiếu** đã biết tại mốc chốt từ `ticket_history` rồi mới lọc trạng thái chờ. Nếu lọc `WAITING` trước, phiên bản cũ của một phiếu đã hủy có thể bị đếm lại.

## 6. Cài phần mềm và xử lý ngoại lệ

Một phiếu có thể bắt đầu bằng câu hỏi IT thông thường. Khi An xác nhận yêu cầu cài đặt, tạo yêu cầu phần mềm dưới mã phiếu hiện có. Đề xuất MVP cho phép một yêu cầu phần mềm trên mỗi phiếu, có nhiều phiên bản và nhiều lần thử.

```mermaid
erDiagram
    tickets ||--o| software_requests : "phát sinh"
    software_requests ||--|{ software_revisions : "nội dung xác nhận"
    device_assignments ||--o{ software_revisions : "giao cho đúng người"
    software_revisions ||--o{ approval_decisions : "lịch sử quyết định"
    software_revisions ||--o{ installation_attempts : "lần cài"
    approval_decisions ||--o{ installation_attempts : "cho phép bắt đầu"
    installation_attempts ||--o| remediations : "khắc phục"
```

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `software_requests` | `ticket_id, current_revision int, approval_status, installation_status, reviewer_id?, version` | `U(ticket_id)`. `reviewer_id` là người được giao xét duyệt. Chỉ đổi phiên bản hiện tại khi đã lưu nội dung tương ứng. |
| `software_revisions` | `request_id, revision int, device_assignment_id, software_name, software_version, purpose, confirmed_by, confirmed_at` | `U(request_id, revision)`. Dòng đã xác nhận không sửa. Người xác nhận là chủ phiếu đã kích hoạt và đang giữ đúng thiết bị. |
| `approval_decisions` | `revision_id, actor_id, decision, reason, decided_at, expires_at?, prior_decision_id?, operation_id` | `U(operation_id)`. Ghi từng quyết định yêu cầu bổ sung, duyệt, từ chối, thu hồi. Thu hồi dẫn tới quyết định cũ của cùng phiên bản. |
| `installation_attempts` | `revision_id, start_approval_id, completion_approval_id?, installer_id, operation_id, attempt_no int, retry_reason?, started_at, finished_at?, result, observed_state?` | `U(operation_id)`, `U(revision_id, attempt_no)`. Gắn cả quyết định lúc bắt đầu và quyết định khi xác nhận hoàn tất để xử lý trường hợp phải duyệt lại. |
| `remediations` | `attempt_id, rejection_id, instructed_by, action_required, performed_by?, performed_at?, actual_result?, verified_by?, verified_at?` | `U(attempt_id)`. Security chỉ định và xác nhận. IT ghi hành động và kết quả thực tế. |

### 6.1. Bốn giá trị không thay thế nhau

| Nơi lưu | Giá trị hợp lệ |
|---|---|
| `tickets.ticket_status` | `WAITING`, `RESPONDED`, `CANCELLED`, `CLOSED` |
| `tickets.first_response_at` | Trống cho đến khi có phản hồi hợp lệ đầu tiên. Không thay đổi theo quyết định Security. |
| `software_requests.approval_status` | `HELPDESK_REVIEW`, `SECURITY_REVIEW`, `NEED_MORE_INFO`, `APPROVED`, `REJECTED`, `INVALIDATED`, `CANCELLED` |
| `software_requests.installation_status` | `NOT_STARTED`, `INSTALLING`, `FAILED`, `ON_HOLD`, `INSTALLED`, `REQUIRES_REMEDIATION`, `RESOLVED` |

Các cặp trạng thái phải đi theo [sơ đồ 4a](03-diagram-flow.md). Ví dụ `APPROVED` đi với `NOT_STARTED` là hợp lệ. Dịch vụ khóa phiếu và yêu cầu, kiểm tra lại dòng giao máy cùng quyết định rồi mới chuyển trạng thái. Lưu phiên bản hiện tại, lịch sử thao tác và sự kiện cùng giao dịch. Mỗi yêu cầu chỉ có một lần cài đang tiến hành hoặc tạm dừng.

- **Kiểm tra điều kiện.** Người duyệt phải thuộc Security, khác người yêu cầu và người cài. Kiểm tra lại cả ở bước phân công người cài sau khi duyệt. Đối chiếu quyết định với đúng phiên bản và lần giao máy hiện tại. Việc trả máy rồi giao lại cùng mã thiết bị tạo một dòng giao mới.
- **Hiệu lực.** Trước khi bắt đầu, thử lại hoặc báo thành công, kiểm tra `decided_at ≤ now < expires_at`, thời hạn 168 giờ, chưa thu hồi và nội dung khớp. Không phụ thuộc tác vụ nền đánh dấu hết hạn. Thay đổi máy, phiên bản phần mềm hoặc mục đích thì tạo phiên bản yêu cầu mới, vô hiệu hóa quyết định cũ và trình lại.
- **Thử lại.** Một lần cài `FAILED` có thể dùng lại quyết định còn hợp lệ. Lưu lần thử mới với lý do và mã thao tác mới. Phát lại cùng mã chỉ đọc kết quả cũ. Không thay thế lịch sử lần lỗi.
- **Thu hồi giữa chừng.** Chuyển sang `ON_HOLD` và giữ kết quả quan sát trên máy. Chưa cài xong thì ghi `FAILED`. Nếu đã cài xong và được duyệt lại, lưu quyết định mới ở `completion_approval_id` trước khi chuyển `INSTALLED`. Chặn đổi phiên bản để bỏ qua một ngoại lệ chưa xử lý.

### 6.2. Cài DBeaver trên laptop của An

| Thời điểm | Sự việc | Phê duyệt | Cài đặt | Phiếu |
|---|---|---|---|---|
| 09:10 | An gửi yêu cầu | `HELPDESK_REVIEW` | `NOT_STARTED` | `WAITING` |
| 09:12 | IT trả lời An và chuyển Security | `SECURITY_REVIEW` | `NOT_STARTED` | `RESPONDED` |
| 09:20 | Security duyệt | `APPROVED` | `NOT_STARTED` | `RESPONDED` |
| 09:25 | IT bắt đầu cài | `APPROVED` | `INSTALLING` | `RESPONDED` |
| 09:27 | Security thu hồi trước khi IT báo xong | `INVALIDATED` | `ON_HOLD` | `RESPONDED` |
| 09:28 | IT thấy máy đã cài xong và mở lại bước kiểm tra | `HELPDESK_REVIEW` | `ON_HOLD` | `RESPONDED` |
| 09:30 | IT đã kiểm tra lại và chuyển Security xét duyệt | `SECURITY_REVIEW` | `ON_HOLD` | `RESPONDED` |
| 09:35 | Security từ chối duyệt lại | `REJECTED` | `REQUIRES_REMEDIATION` | `RESPONDED` |
| 09:50 | IT đã xử lý và Security xác nhận | `REJECTED` | `RESOLVED` | `RESPONDED` |
| 09:52 | IT báo An lý do, kết quả rồi đóng phiếu | `REJECTED` | `RESOLVED` | `CLOSED` |

Thời gian đến phản hồi đầu tiên là **2 phút**, dù mất 42 phút để đóng phiếu. Khi mở lại hồ sơ, Security vẫn thấy đầy đủ quyết định từ chối và kết quả khắc phục.

**Điều kiện đóng.** Lưu tham chiếu đến thông báo kết quả cuối trong `tickets.final_message_id` (có thể trống trước khi đóng). Tin phải thuộc đúng phiếu và người gửi đọc được. Chấp nhận khi đã cài hợp lệ, khi bị từ chối và xác minh chưa cài, hoặc khi ngoại lệ đã có xác nhận khắc phục. Nếu máy đã cài xong và Security từ chối duyệt lại, phiếu phải giữ mở đến khi xử lý xong ngoại lệ.

## 7. Gửi lại an toàn, truy vết và sự kiện

Ba mã có ba mục đích. `operation_id` trả lời “người dùng đã thực hiện thao tác này chưa?”. `event_id` giúp bên nhận biết đã xử lý sự kiện chưa. `correlation_id` nối các bước của cùng yêu cầu để tra lỗi.

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `operations` | `actor_id, action, client_key, request_digest, result_code, result_ref?, completed_at?` | `U(actor_id, action, client_key)`. `actor_id` là mã hồ sơ ổn định. Dấu nhận diện nội dung bao gồm tài nguyên, phiên bản và dữ liệu đã xác nhận. |
| `audit_log` | `actor_id?, actor_kind, operation_id?, action, object_type, object_id, object_version?, decision, reason_code?, correlation_id, occurred_at` | Lịch sử chỉ thêm, phân biệt người và tiến trình. Ghi cả lần từ chối quyền bằng mã lý do, không sao chép nội dung nhạy cảm. |
| `outbox_events` | `event_id, event_type, aggregate_type, aggregate_id, aggregate_version, schema_version, occurred_at, correlation_id, payload jsonb` | Dùng `event_id` duy nhất toàn hệ thống làm PK thay `id`. Đề xuất một sự kiện cho mỗi phiên bản của một đối tượng, `U(aggregate_type, aggregate_id, aggregate_version)`. |
| `processed_events` | `consumer, event_id, received_at, processed_at` | `U(consumer, event_id)` cho bên nhận ghi PostgreSQL. Flink giữ trạng thái loại trùng và phiên bản theo khóa của luồng. |

### 7.1. Trình tự xử lý một thao tác ghi

1. Xác minh phiên, công ty, quyền với đối tượng và nội dung đã xác nhận. Tạo hoặc tìm dòng `operations` trong giao dịch. Ràng buộc duy nhất xử lý cả hai yêu cầu đến đồng thời.
2. Nếu đã có kết quả, kiểm tra lại quyền trước khi trả thông tin. Cùng khóa nhưng khác nội dung thì từ chối. Nếu khóa mới, khóa đối tượng, kiểm tra quy tắc nghiệp vụ và phiên bản.
3. Lưu kết quả, các thay đổi, lịch sử và dòng outbox cần thiết rồi hoàn tất giao dịch. Một thao tác có thể thay đổi nhiều đối tượng. Mỗi đối tượng có chuỗi phiên bản riêng. Với lần thử hết chỗ, phiên bản của lần thử là 1. Với thay đổi chỉ để ghi nhận tin nhắn, giữ nguyên phiên bản phiếu nếu trạng thái và nhóm không đổi. Lỗi kỹ thuật khiến giao dịch bị hủy thì không có sự kiện nghiệp vụ. Một lần hết suất được lưu thành công theo mục 4.2.
4. Debezium chuyển bản ghi đã lưu sang Kafka. Khi xử lý lại cùng sự kiện, bên nhận chỉ ghi kết quả một lần. Với bên nhận dùng PostgreSQL, ghi dấu đã xử lý trong cùng giao dịch với kết quả. Nếu công bố thất bại, lịch hoặc phiếu đã lưu vẫn là nguồn để trả lời người dùng.

`aggregate_id` và `result_ref` có thể trỏ tới nhiều loại đối tượng nên không dùng FK tới một bảng duy nhất. Dịch vụ kiểm tra loại, mã, công ty và phiên bản khi ghi. Các bảng nghiệp vụ vẫn dùng FK cụ thể. Không yêu cầu mã phiếu cho mọi sự kiện.

### 7.2. Đối tượng nào phát sự kiện?

| Loại đối tượng | Sự kiện | Dữ liệu tối thiểu để xử lý |
|---|---|---|
| `BOOKING_ATTEMPT` | `BOOKING_REJECTED_NO_CAPACITY` | Mã nhân viên, văn phòng, đợt, khung đã thử. Mã lần thử nằm ở `aggregate_id`. |
| `BOOKING` | `BOOKING_CONFIRMED`, `BOOKING_RESCHEDULED`, `BOOKING_CANCELLED` | Mã nhân viên, văn phòng, đợt, khung cũ hoặc mới, trạng thái. |
| `TICKET` | Mở, chuyển nhóm, phản hồi đầu tiên, hủy, đóng | Nhóm cũ và mới, trạng thái, mốc phản hồi đầu tiên. Dùng mã phiếu làm `aggregate_id`. |
| `APPROVAL` | Gửi xét duyệt, duyệt, thu hồi, từ chối | Dùng `software_requests.id` và `version` làm khóa và phiên bản đối tượng. Kèm phiên bản nội dung, quyết định và thời hạn. |
| `EMPLOYEE`, `DOCUMENT` | Thay đổi quản lý, cập nhật hoặc thu hồi nguồn | Mã đối tượng, phiên bản và thời điểm hiệu lực. Kiểm tra quyền từ PostgreSQL kể cả khi có sự kiện chưa đến. |

Dùng đúng [cấu trúc sự kiện ở mục 4.1 của kiến trúc](04-system-architecture.md). Phân biệt `aggregate_version` của đối tượng, `schema_version` của cấu trúc truyền đi và `revision` của nội dung. `occurred_at` là lúc phát sinh, `received_at` do bên nhận ghi. Không cho phép phát lại sự kiện cũ làm lùi phiên bản hoặc tăng số chờ.

- **Flink CEP.** Sau khi loại trùng, nhóm theo công ty, nhân viên và văn phòng. Hai lần thử khác nhau hết suất cách nhau tối đa 10 phút theo giờ phát sinh thì gợi ý IT. Đặt hoặc đổi lịch thành công xen giữa làm bắt đầu lại chuỗi. Bản ghi đến quá muộn phải được giữ để đối soát.
- **Phiếu chuyển nhóm.** IT và HR đang có lần lượt 3 và 2 phiếu chờ. Mở phiếu IT → (4, 2). Chuyển sang HR → (3, 3). Phát lại lần chuyển → (3, 3). Hủy → (3, 2). Tin mở cũ đến sau → (3, 2). Nếu thiếu phiên bản thì tạm đánh dấu dữ liệu chưa đầy đủ và đối soát `ticket_history` trước khi công bố số mới.

## 8. Dự báo, trợ lý và dữ liệu phân tích

### 8.1. Chụp dữ liệu trước khi mở phiếu

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `queue_snapshots` | `group_id, waiting_count int, complete_through_at, available_at, is_complete boolean` | Lưu lịch sử đã biết theo nhóm. Số chờ không âm. Mốc xử lý đầy đủ có thể tiến lên dù số chờ không thay đổi. |
| `ticket_features` | `ticket_id, initial_group_id, category, shift_code, snapshot_id?, waiting_before int?, read_at, complete_through_at?, quality` | `U(ticket_id)`. Cố định dữ liệu đã dùng khi tạo phiếu. Khi mất nguồn, lưu lý do và để trống giá trị thiếu. |
| `ticket_predictions` | `feature_id, model_version, p50_minutes numeric, p90_minutes numeric, latency_ms int, predicted_at, simulated boolean` | `U(feature_id, model_version)`. Chỉ lưu dự báo hợp lệ với `0 ≤ P50 ≤ P90`. Ghi lỗi gọi mô hình bằng mã lỗi riêng. |

1. Trước lúc mở phiếu, đọc số chờ của đúng công ty và nhóm qua Feast. Nếu hàng có 3 phiếu, An dùng **3**. Lưu ảnh chụp cùng phiếu trước khi phát sự kiện làm số chờ tăng lên 4. Không chờ KServe để xác nhận đã nhận phiếu.
2. Khi dựng lại đầu vào, chỉ dùng ảnh chụp đã sẵn sàng tại `read_at`, với `complete_through_at ≤ available_at ≤ read_at ≤ opened_at`. Không dùng dữ liệu đến sau để sửa giá trị đã dùng. Độ trễ bằng `read_at − complete_through_at`. Đúng 60 giây còn hợp lệ. Quá 60 giây, thiếu phiên bản, không biết độ mới hoặc dịch vụ lỗi thì ẩn dự báo.
3. Nhãn huấn luyện là số phút từ `opened_at` tới `first_response_at`. Chỉ dùng phản hồi đã biết ở mốc chốt. Tách phiếu hủy và phiếu chưa phản hồi khỏi mẫu tính sai số, báo số lượng riêng. Không dùng người xử lý cuối, trạng thái đóng hay kết quả cài làm đầu vào.
4. Chỉ hiển thị P50 và P90 khi phiếu còn chờ. Gắn nhãn “Mô phỏng” cho dữ liệu giả. Đối chiếu tối thiểu 100 tình huống với lịch sử PostgreSQL, gồm cả chuyển nhóm và tin trễ.

### 8.2. Một lượt hỏi có thể có nhiều ý

| Bảng | Cột nghiệp vụ chính | Quy tắc |
|---|---|---|
| `chat_turns` | `session_id, correlation_id, router_version, prompt_version, started_at, first_tool_at?, calls_used int, finished_at?` | Lượt hỏi thuộc một phiên duy nhất. Dùng chung bộ đếm giữa hai tác nhân. |
| `turn_intents` | `turn_id, label, confidence numeric?, route` | `U(turn_id, label)`. Nếu An hỏi cả số dư phép và cách xin nghỉ, lưu hai dòng cho cùng một lượt. |
| `turn_citations` | `turn_id, section_id, answer_part, rank int` | Trỏ về đúng mục của đúng phiên bản tài liệu. Khi xem lại phải kiểm tra quyền hiện tại. |
| `tool_calls` | `turn_id, sequence_no int, agent, agent_version, tool_name, decision, started_at, finished_at?, reason_code?` | `U(turn_id, sequence_no)`. Lưu cả lần bị chặn, không lưu đối số thô, nội dung riêng hoặc kết quả chứa dữ liệu cá nhân. |

Cổng MCP dùng [bảng phân quyền công cụ](02-prd.md#quyen-tro-ly) theo phiên bản và quyền hiện tại của người hỏi. Kiểm tra và tăng `calls_used` nguyên tử trước khi thực hiện, tối đa 6 lần kể cả thử lại. Ghi `first_tool_at` một lần. Chặn lần thứ 7 hoặc khi chạm 15 giây, bỏ kết quả về trễ. Có thể có hơn 6 dòng nhật ký vì lượt bị chặn không được thực thi.

Câu “Em còn bao nhiêu ngày phép và xin nghỉ thế nào?” dùng `get_my_leave_balance` với Support Agent và `search_policy`, `open_document` với Policy Agent. Phiên mời bị chặn ở bước đọc số dư. Trợ lý chỉ được soạn nháp. Không cấp cho hai tác nhân quyền ghi trực tiếp vào bảng đặt lịch, phiếu hoặc phê duyệt.

### 8.3. Ranh giới lưu trữ

| Kho | Dữ liệu giữ ở đây | Khi kho chưa cập nhật |
|---|---|---|
| PostgreSQL | Hồ sơ, quyền, giao dịch, lịch sử, dấu vết và dữ liệu dự báo đã dùng. | Không suy ra quyền hoặc xác nhận giao dịch từ bản sao khác. |
| Kho tệp và Qdrant | Bản gốc và chỉ mục tìm kiếm theo mục. | Kiểm tra lại quyền và phiên bản trong PostgreSQL. |
| Feast và Redis | Số chờ trực tuyến cùng mốc đầy đủ. | Ẩn dự báo khi không đủ căn cứ. |
| Iceberg | Lớp gốc giữ sự kiện, lớp sạch loại trùng và nối lịch sử, lớp báo cáo tổng hợp theo ngày, công ty, văn phòng, đợt. | Cách ly lô lỗi, giữ bản tốt và hiển thị mốc dữ liệu gần nhất. |
| MLflow và Langfuse | Phiên bản mô hình, kết quả đánh giá và chuỗi gọi đã lọc. | Không dùng log để tái cấp quyền hoặc xác nhận công việc. |

Cuối ngày, Trino đối chiếu tập nhân viên từng hết chỗ trong đợt với lịch còn hiệu lực hoặc đã bàn giao tại **cùng mốc chốt**. Dựng trạng thái lịch từ các sự kiện đặt, đổi, hủy đã lưu, tránh dùng lịch hiện tại để tính lại ngày cũ. Năm người gặp hết chỗ, hai người đã nhận lịch thì còn ba người cần hỗ trợ.

## 9. Triển khai và kiểm tra

### Chỉ mục theo đường đọc

Ngoài PK, FK và các khóa duy nhất, ưu tiên các chỉ mục sau. Bảng ghi các cột sau `tenant_id`. Đo bằng kế hoạch truy vấn trước khi thêm chỉ mục khác.

| Bảng | Cột và điều kiện | Mục đích |
|---|---|---|
| `assignments` | `manager_id, valid_from_at, valid_to_at` | Danh sách người mới thuộc quản lý tại một thời điểm. |
| `document_audiences` | `office_id, audience_code, document_version_id` | Lọc nhóm được đọc trước khi tìm. |
| `appointments` | `employee_id, starts_at` với `cancelled_at IS NULL` | Kiểm tra trùng lịch đón và giới thiệu. |
| `bookings` | `slot_id, status` | Đếm suất đã dùng dưới khóa khung. |
| `tickets` | `requester_id, opened_at DESC` và chỉ mục riêng `current_group_id, opened_at` cho `WAITING` | Phiếu của tôi và hàng chờ của nhóm. |
| `ticket_history` | `ticket_id, recorded_at DESC, ticket_version DESC` | Đối soát tại mốc chốt. |
| `queue_snapshots` | `group_id, available_at DESC` | Tìm số chờ đã biết tại thời điểm mở phiếu. |
| `audit_log` | `correlation_id, occurred_at` | Theo một yêu cầu qua nhiều bước. |

### Dữ liệu nhạy cảm và vòng đời lưu trữ

Địa chỉ nhận thư, nội dung phiếu, mục đích cài phần mềm và số dư phép chỉ được đọc trong nghiệp vụ tương ứng. Dùng mã đối tượng để liên kết sự kiện, không đưa mã xác minh, liên kết mời, nội dung phiếu hoặc đoạn hội thoại thô vào outbox, audit hay dữ liệu huấn luyện. Bộ câu hỏi [phân loại ý định](02-prd.md#phan-loai-cau-hoi) có nguồn và nhãn riêng. Tách dữ liệu định danh khỏi bản xuất phân tích.

Tác vụ dọn dữ liệu chỉ xóa thông tin xác minh đã hết hạn hoặc dữ liệu tạm theo chính sách từng công ty. Trước khi áp dụng cho dữ liệu thật, cần chốt thời hạn lưu, quy trình ẩn danh và thời gian cho phép gửi lại một thao tác. Không xóa khóa chống trùng khi yêu cầu cũ vẫn có thể được phát lại.

### Thứ tự tạo bảng đề xuất

1. **Mốc 1.** Tạo công ty, văn phòng, phòng ban và hồ sơ. Tiếp theo là quyền, phiên, thư mời, lịch đón, danh sách việc, tài liệu và trích dẫn. Tạo sớm `operations`, `audit_log` và outbox để ghi lại thay đổi từ HR.
2. **Mốc 2.** Bổ sung lịch và thiết bị, nhóm xử lý, phiếu và phần mềm. Tạo FK từ phiếu tới tin kết quả sau khi có cả hai bảng. Với liên kết hai chiều giữa yêu cầu phần mềm và phiên bản hiện tại, tạo FK ghép sau khi có hai bảng và hoãn kiểm tra tới cuối giao dịch (`DEFERRABLE INITIALLY DEFERRED`). Thử dữ liệu của hai công ty trước khi nối với giao diện.
3. **Mốc 3.** Thêm dữ liệu so sánh lịch, ảnh chụp số chờ, dự báo và nhật ký tác nhân. Đối soát việc phát lại trên dữ liệu mẫu trước khi tăng tải. Giữ nhật ký nghiệp vụ và khả năng chạy cục bộ khi tắt các dịch vụ thử nghiệm.

<a name="kiem-thu"></a>

### 10 tình huống kiểm thử cơ sở dữ liệu

| Chức năng | Thao tác | Kết quả bắt buộc |
|---|---|---|
| [Thư mời](02-prd.md#thu-moi), [Kích hoạt](02-prd.md#kich-hoat-tai-khoan) | Công ty A và B dùng trùng mã nhân viên. Thử liên kết bản ghi khác công ty và mở lại phiên mời cũ sau kích hoạt. | FK chặn liên kết chéo. Phiên cũ bị từ chối. Tài khoản mới thấy đúng lịch và phiếu cũ. |
| [Tài liệu](02-prd.md#quan-ly-tai-lieu), [Hỏi đáp](02-prd.md#hoi-nhieu-y) | Thu hồi hướng dẫn nhận máy khi chỉ mục còn bản cũ. Đổi quản lý của An. | Liên kết cũ và quản lý cũ bị chặn. Giờ từ API vẫn hiển thị cho An. |
| [Đặt máy](02-prd.md#dat-lich-nhan-may), [Xếp lịch](02-prd.md#xep-lich-ca-dot) | Hai người tranh suất cuối, sau đó người thắng gửi lặp lệnh hủy. | Một lịch thành công, một lần hết suất, trả đúng một suất. Đổi thất bại giữ lịch cũ. |
| [Phiếu hỗ trợ](02-prd.md#phieu-ho-tro) | Gửi cùng mã hai lần rồi cho IT trả lời đồng thời với thao tác hủy. | Một phiếu, một kết quả hợp lệ, số chờ giảm một lần. |
| [Cài phần mềm](02-prd.md#cai-phan-mem) | Đổi thiết bị, thử đúng hạn 168 giờ, thử tự duyệt và phát lại cùng lần cài. | Chặn sai chủ máy, hết hạn, tự duyệt và ghi trùng. Lần thử hợp lệ mới có mã riêng. |
| [Cài phần mềm](02-prd.md#cai-phan-mem) | Duyệt, cài, thu hồi, phát hiện đã cài, từ chối duyệt lại. | Không đóng khi thiếu xác nhận khắc phục. Sau `RESOLVED`, lưu thông báo cuối và giữ quyết định từ chối. |
| [Dự báo](02-prd.md#du-bao-thoi-gian-cho) | Số chờ trước mở là 3. Thử độ trễ 59, 60, 61 giây và tắt mô hình. | Đầu vào hợp lệ vẫn là 3. Hai ca đầu đủ mới. Ca 61 giây và lỗi mô hình vẫn lập phiếu, ẩn dự báo. |
| [Báo cáo](02-prd.md#bao-cao) | Chuyển nhóm, phát lại, hủy, nhận tin cũ và thử thiếu phiên bản. | Tổng khớp ví dụ mục 7.2. Ngừng công bố số chưa đối soát. |
| [Báo cáo](02-prd.md#bao-cao) | Xác nhận hết chỗ lúc 09:30 và 09:40, phát lại lần đầu. Thử thêm lần đặt thành công xen giữa. | Hai lần riêng biệt mới gợi ý IT. Thành công xen giữa xóa chuỗi. Không sinh phiếu tự động. |
| [Quyền trợ lý](02-prd.md#quyen-tro-ly), [Phân loại](02-prd.md#phan-loai-cau-hoi) | Hai tác nhân gọi đồng thời, hỏi số dư bằng phiên mời và thử gọi công cụ ghi. | Tối đa 6 lần thực thi trong hạn mức chung, chặn đọc ngoài quyền và không có thay đổi nghiệp vụ. |

Bản thiết kế này xác định dữ liệu và điều kiện cần kiểm tra. Các ví dụ SQL chỉ minh họa từng ràng buộc hoặc truy vấn. Việc tạo bảng, kiểm thử đồng thời và đo hiệu năng trên PostgreSQL thuộc bước triển khai.
