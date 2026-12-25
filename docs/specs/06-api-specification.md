# Đặc tả API · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

Khi An bấm **Xác nhận nhận máy lúc 09:30**, cổng web gửi lựa chọn của An đến máy chủ. Máy chủ kiểm tra lịch đón, số suất và máy còn lại. Chỉ khi lưu thành công, cổng mới hiện lịch hẹn. Nếu người khác vừa lấy suất cuối, An thấy lý do và có thể chọn giờ khác.

API là cách cổng web Next.js trao đổi dữ liệu với máy chủ FastAPI. Tài liệu này mô tả những gì giao diện được gửi, kết quả có thể nhận và cách xử lý khi có sự cố. Các đường dẫn và định dạng bên dưới là đề xuất để triển khai.

| Khi cần | Xem phần |
|---|---|
| Hiểu dữ liệu gửi đi, kết quả trả về hoặc xử lý mất mạng | [Quy ước chung](#quy-uoc) |
| Mở thư mời, xem lịch, cập nhật hồ sơ, kích hoạt tài khoản | [Đăng nhập và ngày đầu đi làm](#dang-nhap) |
| Hỏi trợ lý, mở nguồn hoặc cập nhật hướng dẫn | [Hỏi đáp và tài liệu](#hoi-dap) |
| Chọn giờ, đổi lịch, hủy hoặc bàn giao máy | [Nhận thiết bị](#nhan-may) |
| Gửi phiếu, chuyển nhóm, trả lời hoặc đóng phiếu | [Hỗ trợ HR và IT](#ho-tro) |
| Xin cài phần mềm, xét duyệt, ghi kết quả hoặc xử lý thu hồi | [Cài phần mềm](#phan-mem) |
| Xếp lịch cả đợt, xem dự báo và báo cáo | [Thí nghiệm và báo cáo](#bao-cao) |
| Kiểm tra trước khi tích hợp giao diện | [Tình huống nghiệm thu](#kiem-thu) |

<a name="quy-uoc"></a>

## 1. Quy ước chung

### Đọc một yêu cầu

`GET /me/schedule?date=2027-01-04` có nghĩa là “lấy lịch **của tôi** ngày 04/01/2027”. Trên máy chủ, đường dẫn đầy đủ là `/api/v1/me/schedule?date=2027-01-04`. Các ví dụ sau lược tiền tố `/api/v1`.

- `GET` để xem, `POST` để tạo hoặc thực hiện một hành động, `PATCH` để sửa những trường được gửi lên, `DELETE` để kết thúc phiên. Phần sau `?` dùng để lọc kết quả.
- `{ticket_id}` trong đường dẫn là vị trí thay bằng giá trị thật lấy từ phiếu. Trong ví dụ JSON, chuỗi như `"<suất An chọn>"` cũng cần được thay bằng dữ liệu máy chủ đã trả. Người dùng chỉ chọn tên, giờ hoặc thiết bị trên màn hình.
- Dữ liệu gửi và nhận theo dạng JSON, trừ khi tải tệp hoặc chuyển trang đăng nhập. Trong bảng, các trường đầu vào là bắt buộc trừ khi ghi “tùy chọn”. Các ví dụ có thể lược bớt trường để làm rõ một bước.
- Trường `id` và các trường kết thúc bằng `_id` là chuỗi UUID. Các phiên bản xử lý như `version` và số bản nội dung `revision` là số nguyên dương, bắt đầu từ 1. Tên, lý do và nội dung bắt buộc là chuỗi còn ít nhất một ký tự sau khi bỏ khoảng trắng ở hai đầu. Các trường bắt đầu bằng `is_` nhận `true` hoặc `false`. Ngày có dạng `2027-01-04`. Thời điểm có múi giờ, ví dụ `2027-01-04T09:30:00+07:00`. Máy chủ quyết định giờ ghi nhận, giao diện hiển thị theo văn phòng.
- Danh sách trả `items` và `next_cursor`. Mặc định lấy 20 dòng, tối đa 100. Để lấy trang sau, gán `cursor` bằng `next_cursor` vừa nhận, giữ nguyên bộ lọc và gửi `limit` mong muốn. `next_cursor: null` nghĩa là hết trang. Danh sách rỗng trả `items: []`. Khi trùng thứ tự, dùng `id` làm tiêu chí phụ.
- Khi tạo mới hồ sơ, lịch, phiếu, tin nhắn hoặc bản ghi nghiệp vụ khác, máy chủ trả `201` cùng dữ liệu vừa tạo. Khi đọc hoặc chuyển trạng thái thành công, trả `200` cùng dữ liệu hiện tại. Quyết định duyệt, từ chối và thu hồi được tính là chuyển trạng thái. `204` nghĩa là đã xong và không có nội dung trả về. Các ngoại lệ được ghi tại từng thao tác.

### Một lần gửi yêu cầu trông như thế nào?

Ví dụ An hủy lịch trước giờ nhận máy. Trình duyệt tự gửi cookie. Giao diện lấy phiên bản từ lịch An vừa xem, giữ nguyên khóa nếu phải gửi lại.

```http
POST /api/v1/me/bookings/{booking_id}/cancel HTTP/1.1
Content-Type: application/json
X-CSRF-Token: <giá trị lấy từ phiên hiện tại>
Idempotency-Key: <khóa riêng cho lần xác nhận hủy này>

{"version": 2}
```

Nếu thành công, máy chủ trả `200` kèm lịch có `status` là `CANCELLED` và `version` là 3. Nếu IT đã bàn giao máy, máy chủ trả `409` và giữ nguyên lịch sử bàn giao.

### Ai được phép gọi?

Đề xuất cổng web và API dùng chung tên miền. Sau khi đăng nhập, máy chủ đặt cookie phiên `HttpOnly`, `Secure`, `SameSite=Lax`. Trình duyệt tự gửi cookie. Với thao tác thay đổi dữ liệu từ trình duyệt, máy chủ kiểm tra nguồn gửi và giá trị chống giả mạo `X-CSRF-Token` lấy từ phiên. Bước đăng nhập dùng cơ chế xác minh riêng ở phần 2.

Máy chủ lấy công ty, người thao tác, vai trò và phạm vi từ phiên rồi kiểm tra lại quyền trên từng đối tượng. Các trường như `office_id` trong màn hình quản trị chỉ dùng để chọn trong phạm vi được giao. Từ chối trường ngoài hợp đồng, kể cả yêu cầu tự đặt người gửi, quyền duyệt hay trạng thái cuối.

Phản hồi chứa dữ liệu riêng dùng `Cache-Control: no-store`. Nhật ký chỉ lưu thông tin cần để đối soát như người thao tác, hành động, đối tượng, thời điểm, kết quả và `X-Request-ID` để tìm lần gọi gặp lỗi. Không ghi bí mật đăng nhập, liên kết mời, số dư phép, nội dung chat hoặc phiếu thô vào nhật ký.

### Khi người dùng bấm hai lần hoặc mất mạng

**Ví dụ.** An bấm gửi phiếu rồi mất mạng. Nếu máy chủ đã nhận phiếu, lần thử lại phải tìm được chính phiếu đó. Nếu An sửa nội dung và quyết định gửi yêu cầu khác, đó là một thao tác mới.

1. Giao diện hiển thị nội dung cuối để người có quyền xác nhận. Với mỗi lần xác nhận ghi dữ liệu nghiệp vụ, giao diện sinh một UUID duy nhất và gửi trong tiêu đề HTTP `Idempotency-Key`. Giữ khóa này đến khi biết kết quả. Đọc thông thường, đăng nhập, đăng xuất, hỏi đáp và soạn nháp không cần khóa này.
2. Nếu sửa đối tượng đã có phiên bản, gửi `version` vừa đọc trong JSON. Ví dụ An xem lịch phiên bản 2 thì gửi `"version": 2` khi hủy. Máy chủ tự tăng phiên bản sau khi thay đổi. Nếu có hai đối tượng cần kiểm tra, từng bước sẽ ghi rõ tên trường.
3. Máy chủ kiểm tra quyền trước khi tìm kết quả theo công ty, người thao tác, loại hành động và khóa. Cùng khóa, cùng đích, cùng nội dung và phiên bản thì chỉ thực hiện một lần, kể cả hai lần gửi đồng thời. Kiểm tra yêu cầu lặp **trước** khi so với phiên bản mới nhất. Dùng lại khóa để gửi nội dung khác bị từ chối với `409`.
4. Khi chưa biết kết quả, giao diện gọi `POST /operations/lookup` với khóa cũ trong tiêu đề và thông tin của yêu cầu gốc như bên dưới. Đây là thao tác chỉ đọc. Máy chủ xác định loại hành động từ phương thức và đường dẫn, không gọi lại đường dẫn đó.

```json
{
  "method": "POST",
  "path": "/tickets"
}
```

| Kết quả tra lại | Giao diện làm gì? |
|---|---|
| `200` kèm `original_status` và `resource_path` nếu có đối tượng, hoặc `error` nếu thao tác bị từ chối | Mở đối tượng hiện tại. Nếu trước đó hết suất, hiển thị lỗi đã lưu, không tự thử đặt nữa. |
| `202` khi xác định thao tác đang xử lý | Chờ theo `Retry-After` rồi kiểm tra lại. |
| `404` khi chưa tìm thấy kết quả của chính người gọi | Có thể gửi lại **đúng yêu cầu cũ và khóa cũ**. Một giao dịch khác có thể chưa kịp lưu. |
| `401` hoặc `403` | Đăng nhập lại hoặc dừng thao tác. Không trả bản sao dữ liệu khi người gọi đã mất quyền. |

Khi gửi lại trực tiếp, máy chủ trả kết quả đã lưu trong phạm vi còn được xem. Giao diện đọc lại đối tượng để biết trạng thái mới nhất. Nếu phiên bản đã cũ ở lần ghi đầu tiên, tải lại dữ liệu, cho người dùng xem thay đổi và xác nhận lại bằng khóa mới. Xem [cách lưu thao tác và sự kiện](05-database-design.md) để xử lý đồng thời.

### Khi có lỗi

Ví dụ An đang đổi giờ nhưng suất mới vừa hết. Giao diện đọc `error.type` để chọn cách xử lý và hiển thị `message` cho An.

```json
{
  "error": {
    "type": "no_capacity",
    "message": "Giờ bạn chọn vừa hết suất. Lịch cũ của bạn vẫn được giữ.",
    "field": "slot_id",
    "request_id": "<giá trị X-Request-ID của lần gọi>"
  }
}
```

| Phản hồi | Ý nghĩa và cách xử lý |
|---|---|
| `400` | Không đọc được yêu cầu hoặc thiếu khóa chống gửi trùng. Kiểm tra định dạng và tiêu đề. |
| `401` | Chưa xác minh hoặc phiên hết hiệu lực. Yêu cầu đăng nhập lại. |
| `403` | Đã đăng nhập nhưng thiếu quyền thực hiện hành động. Ẩn nút và dừng gửi. |
| `404` | Đối tượng không tồn tại hoặc nằm ngoài phạm vi được xem. Dùng cùng thông báo để tránh lộ dữ liệu. |
| `409` | Xung đột. `stale_version` yêu cầu đọc lại, `key_reused` yêu cầu kiểm tra thao tác, `invalid_state` báo bước hiện tại không cho phép, `no_capacity` gợi ý giờ khác, `schedule_conflict` báo trùng lịch. |
| `422` | Dữ liệu không hợp lệ, ví dụ giờ kết thúc trước giờ bắt đầu. Đánh dấu ô `field` cần sửa. |
| `429` | Gửi quá nhiều lần. Đợi số giây trong `Retry-After`. |
| `500` hoặc `503` | Máy chủ gặp lỗi hoặc dịch vụ tạm gián đoạn. Không báo đã lưu. Với thao tác ghi, kiểm tra kết quả trước khi thử lại. |

Mọi lỗi có `type`, `message` và `request_id`. Trường `error.request_id` dùng để tra lỗi của lần gọi HTTP. Chỉ thêm `field` khi biết ô cần sửa. Không hiển thị câu lệnh cơ sở dữ liệu, tên tài liệu bị chặn hay thông tin của người khác.

<a name="dang-nhap"></a>

## 2. Đăng nhập và ngày đầu đi làm

### An chưa có email công ty

Ở mốc đầu, HR tạo hồ sơ và [gửi thư mời](02-prd.md#thu-moi). An mở liên kết, chọn **Gửi mã xác minh** rồi nhập mã dùng một lần gửi đến địa chỉ đã đăng ký.

| Thao tác | Dữ liệu gửi | Kết quả |
|---|---|---|
| `POST /auth/invitations/challenge` | `token` lấy từ liên kết trong thư, gửi trong thân yêu cầu | `202` kèm `challenge_id` và lời nhắc kiểm tra hộp thư. Chỉ gửi thư đến địa chỉ đã đăng ký nếu lời mời hợp lệ. |
| `POST /auth/invitations/verify` | `challenge_id` và `otp` là chuỗi để giữ cả số 0 ở đầu | `200` đặt cookie phiên mời và trả thông tin như `GET /me`. |
| `GET /auth/login` | Người có tài khoản chọn đăng nhập công ty | `302` chuyển sang trang xác thực của công ty. |
| `GET /auth/callback` | Hệ thống đăng nhập trả `code` và `state` của lần đăng nhập | Máy chủ đối chiếu trạng thái, xác minh danh tính và liên kết tài khoản đang hoạt động. `302` về trang cá nhân với phiên mới. |
| `GET /me` | Cookie phiên | `200` gồm hồ sơ tối thiểu, loại phiên, văn phòng, múi giờ, `capabilities` và `csrf_token` cho thao tác tiếp theo. |
| `DELETE /auth/session` | Phiên hiện tại | `204` thu hồi phiên và xóa cookie. |

Ví dụ khi An nhập mã nhận được trong thư, giao diện gửi `POST /auth/invitations/verify`. Mã xác minh chỉ xuất hiện ở lần gửi này.

```json
{
  "challenge_id": "<giá trị nhận ở bước gửi mã>",
  "otp": "<mã An vừa nhập>"
}
```

Nếu thành công, An thấy tên mình và văn phòng làm việc. Giao diện giữ `csrf_token` để gửi kèm các thao tác tiếp theo, không hiển thị giá trị này cho người dùng.

```json
{
  "display_name": "An",
  "session_type": "invitation",
  "capabilities": ["view_own_schedule", "view_own_tasks"],
  "office": {
    "id": "<văn phòng của An>",
    "name": "Hà Nội",
    "timezone": "Asia/Ho_Chi_Minh"
  },
  "csrf_token": "<giá trị gắn với phiên đăng nhập>"
}
```

`capabilities` là danh sách quyền dùng để [hiện menu](09-frontend-architecture.md). Ví dụ trên cho An xem lịch và việc của mình. Máy chủ chỉ trả quyền phù hợp với phiên, vai trò, phạm vi và chức năng đang mở. Khi thiếu danh sách, giao diện ẩn các mục cần quyền và tải lại phiên. Máy chủ vẫn kiểm tra đối tượng ở từng lần gọi, kể cả khi trình duyệt đang giữ menu cũ.

Sau khi đăng nhập bằng tài khoản nhân viên, `session_type` là `account`. Đề xuất dùng đăng nhập một lần của công ty. Ở môi trường đồ án có thể mô phỏng nhà cung cấp danh tính. Tài khoản nhân viên được ghép bằng nguồn xác thực và định danh đã xác minh của nguồn đó. Không ghép theo tên hiển thị.

Thư hết hạn hoặc bị thu hồi cũng nhận phản hồi gửi mã có hình thức tương tự với định danh tạm vô hiệu. Xác minh sai, quá hạn, đã dùng hoặc đã thu hồi đều trả `401` với lời nhắc xin HR cấp lại thư. Kiểm tra hạn và đánh dấu mã đã dùng trong cùng giao dịch. Giới hạn cả số lần gửi lẫn số lần nhập sai.

### An mở lịch và danh sách việc cần làm

`GET /me/schedule?date=2027-01-04` trả lịch trong ngày tại văn phòng của An. Nếu bỏ `date` thì lấy hôm nay. Dữ liệu mẫu trước khi An đặt máy như sau.

```json
{
  "date": "2027-01-04",
  "timezone": "Asia/Ho_Chi_Minh",
  "manager": { "display_name": "Hà" },
  "appointments": [
    {
      "id": "<cuộc hẹn với quản lý>",
      "kind": "WELCOME",
      "starts_at": "2027-01-04T09:00:00+07:00",
      "ends_at": "2027-01-04T09:30:00+07:00",
      "location": "Lễ tân tầng 1",
      "version": 2
    }
  ],
  "bookings": [],
  "as_of_at": "2027-01-03T20:00:00+07:00"
}
```

`as_of_at` là lúc đối chiếu dữ liệu. Nếu chưa có người đón thì `manager` là `null`. Nếu dịch vụ lịch lỗi, trả `503`. Danh sách trống chỉ dùng khi đã kiểm tra và thực sự không có cuộc hẹn.

| Ai xem hoặc cập nhật? | API | Dữ liệu và giới hạn |
|---|---|---|
| An | `GET /me/tasks` | Từng việc có `id, label, responsible_role, due_at, completed_at`. Hạn hoặc ngày hoàn thành có thể trống. |
| An đã kích hoạt | `GET /me/leave-balance` | Trả `period_start_date, remaining_days, as_of_at` của kỳ hiện tại. Ví dụ còn 4,5 ngày thì `remaining_days` là `4.5`. Phiên mời nhận `403`. Thiếu dữ liệu không được tự điền 0. |
| Quản lý trực tiếp | `GET /manager/onboarding?date=2027-01-04` | Trả người mình phụ trách, lịch đón và việc cần làm. |
| Quản lý trực tiếp hoặc HR | `GET /employees/{employee_id}/onboarding` | Trả lịch tiếp nhận, quản lý và danh sách việc. Kiểm tra quan hệ còn hiệu lực mỗi lần đọc. Không kèm số dư phép hoặc phiếu riêng. |
| Người được giao việc | `POST /tasks/{task_id}/complete` | Thân rỗng `{}`. Trả việc cùng thời điểm hoàn thành. Riêng việc nhận máy chỉ hoàn tất qua bàn giao của IT. |

### HR chuẩn bị hồ sơ và kích hoạt tài khoản

HR chuẩn bị lịch và gửi thư ở mốc đầu. Bước kích hoạt tài khoản nhân viên bắt đầu từ mốc 2. Các danh mục công ty, văn phòng, phòng ban, nhóm và nhân viên phụ trách được nạp từ dữ liệu mẫu. `GET /hr/directory` trả các lựa chọn `id, name` trong phạm vi HR để điền biểu mẫu.

| API của HR | Dữ liệu gửi | Kết quả |
|---|---|---|
| `GET /hr/employees` | Lọc tùy chọn theo `office_id, start_date` | Hồ sơ trong phạm vi HR, gồm `id, display_name, office_id, start_date, version`. |
| `POST /hr/employees` | `employee_no, display_name, office_id, department_id, manager_id, start_date` | Tạo hồ sơ và phân công ban đầu. Chặn tự quản lý hoặc chọn người khác công ty. |
| `POST /hr/employees/{employee_id}/invitations` | `recipient, expires_at` | Tạo thư mời và thu hồi thư trước. Trả `id, expires_at`, không trả bí mật trong thư. |
| `POST /hr/invitations/{invitation_id}/revoke` | `{}` | Trả `revoked_at`. Chặn xác minh và phiên bắt nguồn từ thư này. |
| `POST /hr/employees/{employee_id}/appointments` | `kind` là `WELCOME` để đón hoặc `ORIENTATION` để giới thiệu, kèm `office_id, starts_at, ends_at, location` | Trả cuộc hẹn. |
| `PATCH /hr/appointments/{appointment_id}` | `version` và giờ hoặc địa điểm cần đổi | Trả lịch mới. Nếu trùng lịch nhận máy đã chốt thì trả `409` để phối hợp đổi giờ. |
| `POST /hr/employees/{employee_id}/tasks` | `task_code, label, responsible_role` và `due_at` tùy chọn | Tạo việc, không lặp cùng loại việc cho một người. |
| `POST /hr/employees/{employee_id}/assignments` | `version` của hồ sơ, `department_id, manager_id, valid_from_at` | Kết thúc phân công trước và mở phân công mới. Quản lý cũ mất quyền từ thời điểm hiệu lực. |
| `POST /hr/employees/{employee_id}/activate` | `version` của hồ sơ, `issuer, subject` từ nguồn danh tính đã xác minh | Trả `activated_at` và phiên bản hồ sơ mới. Từ chối liên kết đã thuộc người khác. |

Khi [kích hoạt](02-prd.md#kich-hoat-tai-khoan), máy chủ cấp quyền nhân viên và thu hồi các thư, phiên mời trong cùng giao dịch. An phải đăng nhập lại. Lịch và phiếu cũ vẫn thuộc hồ sơ ban đầu.

<a name="hoi-dap"></a>

## 3. Hỏi trợ lý và mở tài liệu

### Một câu hỏi có hai nguồn trả lời

An gọi `POST /chat/turns` bằng phiên mời hoặc tài khoản nhân viên. `message` là câu hỏi không để trống. Có thể gửi thêm `previous_turn_id` của chính phiên hiện tại để nối tiếp câu trước.

```json
{
  "message": "Mai em đến lúc mấy giờ và nhận laptop ở đâu?"
}
```

Nếu An hỏi tối ngày 03/01/2027 tại Hà Nội, máy chủ hiểu “mai” là ngày 04/01/2027. Ví dụ kết quả `200` khi đã kiểm tra được cả hai nguồn.

```json
{
  "turn_id": "<lượt hỏi vừa tạo>",
  "partial": false,
  "parts": [
    {
      "text": "Chị Hà đón bạn lúc 09:00 tại lễ tân tầng 1.",
      "source": {
        "label": "Lịch của bạn ngày 04/01/2027",
        "path": "/me/schedule?date=2027-01-04"
      }
    },
    {
      "text": "Khi đã có lịch nhận máy, bạn trình mã hẹn ở bàn IT tầng 2.",
      "source": {
        "label": "Hướng dẫn nhận máy, bản 2, mục 1",
        "path": "/document-sections/<mục nhận máy>?date=2027-01-04"
      }
    }
  ]
}
```

| Nếu xảy ra tình huống này | Cách trả lời |
|---|---|
| HR vừa đổi giờ | Đọc lịch lại và dùng đúng giờ mới. Không lấy số liệu từ lịch sử chat. |
| Chỉ dịch vụ lịch gặp lỗi | Trả `200`, `partial: true`. Phần lịch ghi “Mình chưa kiểm tra được giờ hẹn của bạn”, `source: null`. Vẫn trả hướng dẫn có nguồn. |
| Không có tài liệu hợp lệ, bản mới chưa sẵn sàng hoặc hai bản mâu thuẫn | Giữ phần lịch đã xác minh. Nêu phần chưa rõ và gợi ý soạn phiếu. |
| Phiên mời hỏi số ngày phép và quy trình nghỉ | Chặn đọc số dư. Chỉ trả hướng dẫn được phép đọc. Không lộ nguồn bị chặn. |
| Câu hỏi chưa rõ | Hỏi lại phần còn thiếu. Không chọn nhóm nhận hoặc thực hiện thao tác thay An. |
| Không có nguồn nào dùng được do sự cố kỹ thuật | Trả `503`. Giao diện vẫn cho phép xem lịch trực tiếp hoặc mở biểu mẫu hỗ trợ khi dịch vụ tương ứng hoạt động. |

Mỗi lượt dùng quy tắc tách ý hoặc [phân loại câu hỏi](02-prd.md#phan-loai-cau-hoi). Hai tác nhân dùng chung tối đa **6 lần gọi công cụ trong 15 giây**, tính từ lần gọi đầu và tính cả lần thử lại. Chặn lần thứ 7 và bỏ kết quả đến muộn. Mỗi công cụ kiểm tra lại quyền. Trợ lý chỉ đọc và soạn nháp theo [quyền đã quy định](02-prd.md#quyen-tro-ly).

### HR quản lý hướng dẫn, An mở nguồn

| API | Ai dùng và gửi gì? | Kết quả |
|---|---|---|
| `POST /hr/documents` | HR gửi `code, title` | Hồ sơ tài liệu gồm `id, title, version`. |
| `POST /hr/documents/{document_id}/versions` | HR gửi tệp và thông tin áp dụng như ví dụ dưới | Tạo bản nháp, trả `id, revision, status` của bản và `document_version` là phiên bản quản lý mới. |
| `GET /hr/documents/{document_id}/versions` | HR kiểm tra các bản của cùng tài liệu | Trả từng bản, khoảng ngày, nhóm đọc, trạng thái và `document_version` hiện tại. |
| `POST /hr/document-versions/{version_id}/approve` | HR có quyền duyệt gửi `document_version` | Duyệt đúng bản, trả thời điểm duyệt và phiên bản quản lý mới. |
| `POST /hr/document-versions/{version_id}/revoke` | HR gửi `document_version` | Ngừng cấp nội dung ngay. Trả thời điểm thu hồi và phiên bản quản lý mới. |
| `GET /documents?date=2027-01-04` | Người đăng nhập, `date` tùy chọn, mặc định hôm nay | Chỉ liệt kê bản được đọc, gồm tiêu đề, số bản và các mục có `id, heading`. |
| `GET /document-sections/{section_id}?date=2027-01-04` | An mở mục được dẫn. Dùng ngày của câu hỏi | Trả `title, revision, heading, text, source_locator` sau khi kiểm tra lại quyền và hiệu lực. |

Khi tải lên, dùng `multipart/form-data` gồm `file` là tệp và `metadata` là phần JSON. Ví dụ HR muốn người có thư mời và nhân viên ở Hà Nội cùng xem bản 2 từ đầu tháng 1.

```json
{
  "document_version": 1,
  "revision": 2,
  "valid_from_date": "2027-01-01",
  "valid_to_date": null,
  "audiences": [
    { "office_id": "<văn phòng Hà Nội>", "audience_code": "INVITEE" },
    { "office_id": "<văn phòng Hà Nội>", "audience_code": "EMPLOYEE" }
  ]
}
```

`revision` là số bản in trên hướng dẫn. `document_version` dùng để phát hiện hai người đang cùng sửa hồ sơ tài liệu. Đề xuất tính cả ngày bắt đầu, loại ngày kết thúc, `null` là chưa đặt ngày kết thúc. Nhập lại cùng bản và thông tin giống hệt trả bản hiện có với `200`. Cùng số bản nhưng khác nội dung trả `409`.

Khi [thu hồi tài liệu](02-prd.md#quan-ly-tai-lieu), bản đã thu hồi không thể mở kể cả khi hỏi về ngày cũ. Máy chủ kiểm tra trước lúc tìm, trước khi gửi đoạn văn cho mô hình, trước khi trả lời và khi mở liên kết. Nếu mất quyền, trả `404`, không gửi tệp gốc hay đường dẫn kho lưu trữ.

<a name="nhan-may"></a>

## 4. Đặt lịch và nhận thiết bị

Từ mốc 2, IT mở suất và cổng cho phép người nhận tự đặt, đổi hoặc hủy lịch.

### An chọn một giờ còn trống

Người đã xác minh thư mời hoặc đã kích hoạt đều được [đặt cho chính mình](02-prd.md#dat-lich-nhan-may). Đầu tiên, `GET /me/batches` trả các đợt của An với `id, office_id, device_type, start_date, end_date` và khoảng rảnh. An chọn đợt rồi xem `GET /me/batches/{batch_id}/slots?date=2027-01-04`.

```json
{
  "items": [
    {
      "id": "<suất An chọn>",
      "starts_at": "2027-01-04T09:30:00+07:00",
      "ends_at": "2027-01-04T10:00:00+07:00",
      "location": "Bàn IT tầng 2",
      "device_type": "laptop",
      "version": 1
    }
  ],
  "next_cursor": null
}
```

Máy chủ sắp từ sớm đến muộn, loại giờ ngoài khoảng rảnh, sai văn phòng, hết máy phù hợp, hết sức chứa hoặc trùng lịch bắt buộc. Lịch đón kết thúc 09:30 cho phép nhận máy từ 09:30. **Xem giờ chưa giữ chỗ.** Bấm **Bỏ lựa chọn** chỉ đóng hộp thoại.

Khi bấm **Xác nhận**, giao diện gọi `POST /me/bookings` kèm `Idempotency-Key`. `slot_version` là phiên bản khung giờ mà An vừa xem.

```json
{
  "batch_id": "<đợt của An>",
  "slot_id": "<suất An chọn>",
  "slot_version": 1
}
```

Máy chủ kiểm tra lại dưới khóa giao dịch. Khi đã giữ được cả suất và máy, trả `201`.

```json
{
  "id": "<lịch nhận máy của An>",
  "code": "<mã hẹn để trình cho IT>",
  "status": "CONFIRMED",
  "version": 1,
  "starts_at": "2027-01-04T09:30:00+07:00",
  "ends_at": "2027-01-04T10:00:00+07:00",
  "location": "Bàn IT tầng 2",
  "device_type": "laptop"
}
```

### Đổi, hủy và giao máy

| API | Ai gọi và gửi gì? | Điều kiện và kết quả |
|---|---|---|
| `GET /me/bookings/{booking_id}` | Chủ lịch | Trả lịch, mã hẹn và phiên bản hiện tại. |
| `PATCH /me/bookings/{booking_id}` | Chủ lịch gửi `version, slot_id, slot_version` của lựa chọn mới. `version` thuộc lịch cũ. | Đổi giữ nguyên mã hẹn. Kiểm tra suất mới, loại chính lịch đang đổi khỏi phép tính. Nếu thất bại, giữ nguyên máy và giờ cũ. |
| `POST /me/bookings/{booking_id}/cancel` | Chủ lịch xác nhận lại và gửi `version` | Trước giờ bắt đầu và chưa giao máy mới được hủy. Trả `CANCELLED` và `cancelled_at`. Nhả đúng một suất và một máy. |
| `GET /it/bookings?date=2027-01-04` | IT tại văn phòng phụ trách | Trả giờ, người nhận, mã hẹn, máy đang giữ, phiên bản lịch và máy để đối chiếu. |
| `POST /it/bookings/{booking_id}/handover` | IT gửi `version, device_id, device_version` sau khi đối chiếu | Kiểm tra đúng máy, đúng người và lịch còn hiệu lực. Trả `HANDED_OVER`, `handed_over_at` và `device_assignment_id` của lần giao. Cập nhật việc nhận máy cùng lúc. |
| `GET /me/devices` | An xem thiết bị được giao | Mỗi dòng gồm `device_assignment_id, asset_tag, device_type, assigned_at`. Không trả máy còn ở bước giữ chỗ. |
| `POST /it/device-assignments/{assignment_id}/return` | IT xác nhận đã nhận lại máy, gửi `device_version` | Trả `returned_at` và phiên bản máy mới. Kết thúc lần giao, vô hiệu phê duyệt phụ thuộc lần giao này. |

Khi đặt hoặc đổi, máy chủ kiểm tra cả đợt, khoảng rảnh và thời gian còn hiệu lực. Đề xuất chỉ cho đổi khi lịch cũ chưa bắt đầu và chưa bàn giao. Khi xem giờ để đổi, thêm `booking_id` vào truy vấn suất, máy chủ kiểm tra quyền với lịch đó. Mỗi người chỉ có một lịch còn hiệu lực trong một đợt.

**Hai người cùng lấy suất cuối.** Một người nhận `201`, người còn lại nhận `409 no_capacity`. Hệ thống lưu lần hết suất cùng sự kiện [trong một giao dịch](04-system-architecture.md). Gửi lại cùng khóa không tạo lần hết suất thứ hai. Nếu chỉ trùng lịch, sai quyền hoặc thay đổi nội dung khung giờ, không cộng lượt hết suất. Giao diện tải lại lựa chọn hoặc mời An soạn phiếu IT.

### IT chuẩn bị đợt nhận máy

`GET /it/batches` trả các đợt được giao, `GET /it/slots?date=2027-01-04` trả khung giờ và sức chứa. IT có thể lọc theo `office_id`. Mỗi dòng có `id`, riêng khung giờ có thêm `version`. Để thêm thành viên, `GET /it/batches/{batch_id}/candidates` chỉ trả `employee_id, display_name` của người cần nhận máy tại văn phòng đó.

| API của IT | Dữ liệu gửi | Kết quả |
|---|---|---|
| `POST /it/batches` | `code, office_id, start_date, end_date` | Tạo đợt, trả `id` và thời gian áp dụng. |
| `POST /it/batches/{batch_id}/members` | `employee_id, device_type, availability_windows`. Mỗi khoảng có `starts_at, ends_at` | Thêm một thành viên đúng văn phòng, trả các khoảng rảnh. |
| `POST /it/slots` | `office_id, starts_at, ends_at, capacity` | Mở khung có sức chứa nguyên dương. Các khung trong cùng văn phòng không chồng nhau. |
| `PATCH /it/slots/{slot_id}` | `version, capacity` | Chặn giảm sức chứa xuống dưới số đã xác nhận hoặc đã giao. |
| `GET /it/devices` | Lọc theo `office_id` và tùy chọn `device_type` | Trả `id, asset_tag, device_type, service_status, version` và tình trạng giữ hoặc giao máy cho IT phụ trách. |
| `POST /it/devices` | `office_id, asset_tag, device_type, service_status` | Thêm máy vào kho. Chỉ máy sẵn sàng, chưa giữ và chưa giao mới được đặt. |
| `PATCH /it/devices/{device_id}` | `version, service_status` | Cập nhật tình trạng sử dụng, bảo trì hoặc ngừng dùng. Chặn đưa máy đang giữ hoặc đã giao ra khỏi kho khả dụng khi chưa xử lý lịch và lần giao. |

Đề xuất dùng `READY` cho máy có thể giao, `MAINTENANCE` cho máy bảo trì và `RETIRED` cho máy ngừng dùng. Lấy địa điểm bàn giao từ cấu hình văn phòng ở bản thử nghiệm. Mỗi máy đã giữ cho một người phải được loại khỏi toàn bộ khung khác, dù khung khác còn suất.

<a name="ho-tro"></a>

## 5. Gửi và xử lý phiếu hỗ trợ

### Từ câu hỏi đến phiếu đã gửi

An chưa nhận được email công ty. Cổng gợi ý IT Helpdesk. Với câu hỏi về giấy tờ hoặc ngày phép, cổng gợi ý HR. Khi chưa rõ, trợ lý hỏi lại. An có thể đổi nhóm nhận và sửa nội dung trước khi gửi.

1. `GET /me/service-groups` trả các nhóm có thể liên hệ tại văn phòng của An. Mỗi nhóm có `id, name, team_type` và danh sách `categories` được nhận.
2. `POST /ticket-drafts` nhận `message` và `group_id` tùy chọn. Trả `200` cùng `group_id, category, subject, body` đã soạn hoặc `question` nếu cần hỏi thêm. Bản nháp chưa có số phiếu, chưa vào hàng chờ. Bỏ nháp chỉ xóa nội dung trên giao diện.
3. An xác nhận nội dung cuối. Giao diện gửi `POST /tickets`. Nếu trợ lý lỗi, An vẫn điền biểu mẫu và gửi trực tiếp. Ở mốc đầu, chỉ cho xem nháp.

```json
{
  "group_id": "<nhóm IT tại văn phòng của An>",
  "category": "account",
  "subject": "Chưa nhận được email công ty",
  "body": "Em đã nhận việc sáng nay. Nhờ IT kiểm tra giúp em tài khoản email."
}
```

Bốn trường trên là bắt buộc. `category` phải thuộc danh sách nhóm nhận. Không tự đính kèm hội thoại. Có thể gửi `parent_ticket_id` nếu cần hỗ trợ tiếp về một phiếu đã đóng hoặc đã hủy của mình. Với yêu cầu cài đặt, xem [dữ liệu bổ sung](#phan-mem).

Khi lưu thành công, trả `201`. Máy chủ tự xác định người gửi và thời điểm mở phiếu.

```json
{
  "id": "<phiếu của An>",
  "code": "<số phiếu hiển thị cho An>",
  "ticket_status": "WAITING",
  "current_group_id": "<nhóm IT tại văn phòng của An>",
  "opened_at": "2027-01-04T09:10:00+07:00",
  "first_response_at": null,
  "version": 1,
  "prediction": null
}
```

### Ai đọc được gì?

| API | Phạm vi và kết quả |
|---|---|
| `GET /me/tickets` | Phiếu của chính người gửi, mới nhất trước. Lọc tùy chọn theo `ticket_status`. |
| `GET /support/tickets` | HR hoặc IT đang thuộc nhóm xử lý. Lọc tùy chọn theo `group_id, ticket_status`. Hàng chờ xếp phiếu cũ nhất trước. |
| `GET /tickets/{ticket_id}` | Chủ phiếu hoặc nhóm đang phụ trách. Trả dữ liệu như lúc tạo, thêm tiêu đề, loại, người xử lý, tham chiếu phiếu cũ, kết quả phần mềm và dự báo nếu được xem. |
| `GET /tickets/{ticket_id}/messages` | Theo thứ tự gửi, gồm `id, message_type, body, sent_at`. Chủ phiếu chỉ được xem nội dung công khai. Ghi chú nội bộ chỉ trả cho nhóm phụ trách. |

Quyền quản lý nhân viên không cấp quyền đọc phiếu riêng. Khi chuyển nhóm, bỏ người phụ trách cũ. Nhóm cũ mất quyền ngay cả khi còn mở màn hình. Liên kết phiếu cũ vẫn phải qua kiểm tra quyền riêng.

### Trả lời, chuyển nhóm và kết thúc

Mỗi thao tác dưới đây gửi kèm `version` của phiếu và khóa chống gửi trùng. Máy chủ trả trạng thái phiếu và phiên bản sau xử lý. Khi tạo tin, trả thêm `message_id, sent_at`.

| API | Ai làm và gửi thêm gì? | Điều gì thay đổi? |
|---|---|---|
| `POST /tickets/{ticket_id}/claim` | Thành viên nhóm nhận xử lý | Gán người hiện tại khi phiếu chưa có người nhận. Chặn hai người nhận cùng lúc. |
| `POST /tickets/{ticket_id}/messages` | Chủ phiếu gửi `body` | Bổ sung thông tin công khai khi phiếu còn mở. Không tính là phản hồi của nhóm xử lý. |
| `POST /tickets/{ticket_id}/replies` | Người phụ trách gửi `body` | Phản hồi công khai đầu tiên đổi `WAITING` thành `RESPONDED` và đặt `first_response_at` bằng giờ gửi. Trả lời tiếp giữ nguyên mốc này. |
| `POST /tickets/{ticket_id}/notes` | Nhóm phụ trách gửi `body` | Ghi chú nội bộ. Không đổi số chờ. |
| `POST /tickets/{ticket_id}/transfer` | Nhóm phụ trách gửi `group_id` của nhóm mới | Đổi nhóm hiện tại, giữ giờ mở và nhóm ban đầu. Chặn chuyển yêu cầu cài đặt sang nhóm không có quyền xử lý. |
| `POST /tickets/{ticket_id}/cancel` | Chính người gửi | Chỉ khi đang chờ, chưa từng chuyển Security và chưa bắt đầu cài. Trả `CANCELLED`. Nếu có yêu cầu phần mềm đang chờ IT thì hủy luôn yêu cầu đó. |
| `POST /tickets/{ticket_id}/close` | Người phụ trách, thêm `final_message_id` nếu là phiếu cài đặt | Chỉ từ `RESPONDED`. Kiểm tra điều kiện kết thúc xử lý. Trả `CLOSED` và `closed_at`. |

Ví dụ IT đã nhận phiếu và đang thấy phiên bản 2. IT gọi `POST /tickets/{ticket_id}/replies`.

```json
{
  "version": 2,
  "body": "IT đã tiếp nhận và đang kiểm tra tài khoản email của bạn."
}
```

Kết quả khi phản hồi công khai đầu tiên được lưu lúc 09:12.

```json
{
  "message_id": "<phản hồi của IT>",
  "sent_at": "2027-01-04T09:12:00+07:00",
  "ticket_status": "RESPONDED",
  "first_response_at": "2027-01-04T09:12:00+07:00",
  "version": 3
}
```

An đã chờ **2 phút**, kể cả khi An mở xem sau đó. Tin tự động, ghi chú nội bộ, chuyển nhóm và quyết định của Security không đặt mốc phản hồi. Nếu chỉ thêm tin mà trạng thái, nhóm và phân công không đổi, giữ nguyên phiên bản phiếu.

Nếu An [hủy đúng lúc IT trả lời](02-prd.md#phieu-ho-tro), máy chủ chỉ ghi thao tác hợp lệ đầu tiên. Lần còn lại nhận `409` và phải mở lại phiếu. Phiếu đã đóng hoặc hủy chỉ được xem lại. Khi cần tiếp tục, tạo phiếu mới có tham chiếu phiếu cũ.

<a name="phan-mem"></a>

## 6. Xin cài phần mềm trên máy công ty

**An muốn cài DBeaver.** An xác nhận đúng máy và phiên bản. IT Helpdesk kiểm tra yêu cầu. Bộ phận An toàn thông tin (Security) quyết định có cho phép cài hay không. IT thao tác trên máy và ghi kết quả lên cổng.

### An gửi yêu cầu

Chỉ tài khoản nhân viên đã kích hoạt mới được gửi. An chọn một dòng từ `GET /me/devices`. Máy chủ kiểm tra lần giao đó còn hiệu lực và thuộc chính An. Có hai cách bắt đầu.

| Trường hợp | Cách gửi |
|---|---|
| Chưa có phiếu | `POST /tickets` với nhóm IT, loại `software_installation` và đối tượng `software` như bên dưới. Tạo phiếu và yêu cầu phần mềm cùng lúc. Nếu một bước lỗi, không để lại phiếu dở dang. |
| Đã hỏi IT trên phiếu thường còn mở | `POST /tickets/{ticket_id}/software-request` với `version` của phiếu và `software`. Chính chủ phiếu xác nhận. Giữ mã phiếu và mốc phản hồi cũ. Nếu phiếu thuộc HR, nhóm phụ trách phải chuyển sang IT trước. |

```json
{
  "group_id": "<nhóm IT tại văn phòng của An>",
  "category": "software_installation",
  "subject": "Xin cài DBeaver",
  "body": "Nhờ IT hỗ trợ cài đặt trên laptop đã bàn giao.",
  "software": {
    "device_assignment_id": "<lần giao laptop hiện tại cho An>",
    "software_name": "DBeaver",
    "software_version": "24.3.0",
    "purpose": "Truy vấn cơ sở dữ liệu thử nghiệm của nhóm."
  }
}
```

Cả bốn trường trong `software` đều bắt buộc. Mỗi phiếu có tối đa một yêu cầu phần mềm. Nếu chưa kích hoạt, trả `403`. Nếu máy không thuộc phạm vi của An, trả `404`. Nếu An chưa nhận máy, cho phép gửi câu hỏi IT thông thường. Yêu cầu vừa tạo có `version: 1` và `revision: 1`. IT đang kiểm tra (`HELPDESK_REVIEW`) và chưa cài (`NOT_STARTED`).

### Theo dõi yêu cầu

`GET /tickets/{ticket_id}/software-request` trả nội dung đã xác nhận, trạng thái và bước tiếp theo cho chủ phiếu hoặc IT phụ trách. Security xem danh sách được giao qua `GET /security/reviews` và mở `GET /security/reviews/{request_id}`. Chỉ trả thông tin cần cho xét duyệt, không mở toàn bộ hội thoại hoặc phiếu riêng.

Ví dụ dưới đây là một phiếu khác với phiếu hỏi email ở phần 5. IT đã phản hồi và Security vừa duyệt.

```json
{
  "ticket_id": "<phiếu xin cài DBeaver>",
  "ticket_status": "RESPONDED",
  "first_response_at": "2027-01-04T09:12:00+07:00",
  "request_id": "<yêu cầu cài DBeaver>",
  "version": 3,
  "revision": 1,
  "approval_status": "APPROVED",
  "installation_status": "NOT_STARTED",
  "approval_id": "<quyết định đang có hiệu lực>",
  "expires_at": "2027-01-11T09:20:00+07:00",
  "next_step": "IT kiểm tra máy và bắt đầu cài."
}
```

An thấy **Đã duyệt, chờ cài**. `ticket_status` cho biết phiếu đã được trả lời hay chưa. `approval_status` cho biết Security đã cho phép chưa. `installation_status` cho biết thực tế trên máy. Ba thông tin này thay đổi độc lập theo [sơ đồ xử lý](03-diagram-flow.md).

### IT và Security phối hợp thế nào?

IT lấy danh sách người có thể duyệt qua `GET /software-requests/{request_id}/reviewers`. Mỗi dòng có `id, display_name`. Loại người yêu cầu và người thực hiện khỏi danh sách. Mỗi lần ghi gửi `version` của **yêu cầu phần mềm**, `revision` của **nội dung đã xác nhận**, cùng khóa chống gửi trùng. Máy chủ kiểm tra phiếu còn mở và trả trạng thái, phiên bản mới cùng định danh của quyết định hoặc lần cài vừa tạo nếu có. IT và Security đọc được `attempt_id` của lần cài đang xử lý ngay cả khi phải mở lại trang.

- `revision` chỉ tăng khi An xác nhận một bản nội dung mới. Đổi thiết bị, phiên bản hoặc mục đích đều phải duyệt lại.
- `version` thay đổi sau mỗi bước xử lý. Hai người cùng xem phiên bản 2 thì chỉ lần cập nhật hợp lệ đầu tiên được ghi. Người còn lại nhận `409` và phải đọc lại.

| Thao tác | Người thực hiện và dữ liệu bổ sung | Kết quả |
|---|---|---|
| `POST /software-requests/{request_id}/submit-review` | IT phụ trách kiểm tra đủ thông tin, chọn `reviewer_id` thuộc Security trong phạm vi | Từ `HELPDESK_REVIEW` sang `SECURITY_REVIEW`. Việc chuyển duyệt không gửi phản hồi thay IT. |
| `POST /software-requests/{request_id}/request-information` | Security được giao gửi `reason` nêu câu hỏi | Chuyển `NEED_MORE_INFO`. An thấy nội dung cần bổ sung. |
| `POST /software-requests/{request_id}/revisions` | An gửi đủ đối tượng `software` đã chỉnh | Khi cần bổ sung hoặc thay đổi trước khi cài, lưu bản mới, giữ lịch sử và quay về `HELPDESK_REVIEW`. Vô hiệu quyết định cũ nếu có. Chặn đổi nội dung khi đang cài, tạm dừng hoặc còn ngoại lệ. |
| `POST /software-requests/{request_id}/approve` | Security được giao xác nhận đúng bản, có thể thêm `reason` | Trả `APPROVED`, `approval_id, decided_at, expires_at`. Chưa đánh dấu đã cài. |
| `POST /software-requests/{request_id}/reject` | Security được giao gửi `reason`. Nếu phát hiện đã cài, gửi thêm `action_required` | Trả `REJECTED`. Khi đã có phần mềm trên máy, mở bước khắc phục. Không mở lại quyết định đã từ chối bằng cách sửa nội dung. |
| `POST /software-requests/{request_id}/revoke` | Security có quyền trên yêu cầu gửi `approval_id, reason` | Vô hiệu quyết định đang dùng, chuyển `INVALIDATED`. Nếu đang cài, chuyển thêm `ON_HOLD`. |
| `POST /software-requests/{request_id}/resubmit` | IT gửi lại đúng nội dung sau khi mất hiệu lực, kèm `reason` | Quay về `HELPDESK_REVIEW` trước khi trình Security. Nếu đang tạm dừng, phải ghi nhận hiện trạng trước. |
| `POST /software-requests/{request_id}/attempts` | IT phụ trách gửi `approval_id`. Từ lần thử thứ hai thêm `retry_reason` | Tạo lần cài, trả `201` cùng `attempt_id, attempt_no, started_at` và `INSTALLING`. Chỉ một lần đang cài hoặc tạm dừng. |
| `POST /software-requests/{request_id}/attempts/{attempt_id}/finish` | IT thực hiện gửi `result` là `INSTALLED` hoặc `FAILED` và `observed_state` mô tả thực tế. Báo thành công phải gửi `approval_id` còn hiệu lực | Trả trạng thái sau kiểm tra và giờ kết thúc. Nếu thất bại, IT báo hướng tiếp theo trên phiếu. |

### Ví dụ Security duyệt và IT bắt đầu cài

IT vừa chuyển duyệt. Yêu cầu cài đặt đang ở phiên bản xử lý 2. Security mở đúng yêu cầu được giao, kiểm tra thiết bị và bấm **Duyệt**. Giao diện gọi `POST /software-requests/{request_id}/approve`. Ở đây `{request_id}` lấy từ yêu cầu phần mềm trong danh sách xét duyệt.

```json
{
  "version": 2,
  "revision": 1,
  "reason": "Đã kiểm tra phiên bản DBeaver và mục đích sử dụng trên máy được giao."
}
```

Máy chủ trả `200`. Thời hạn do máy chủ tính từ lúc duyệt.

```json
{
  "version": 3,
  "revision": 1,
  "approval_status": "APPROVED",
  "installation_status": "NOT_STARTED",
  "approval_id": "<quyết định đang có hiệu lực>",
  "decided_at": "2027-01-04T09:20:00+07:00",
  "expires_at": "2027-01-11T09:20:00+07:00"
}
```

IT đọc lại yêu cầu, kiểm tra máy và chọn **Bắt đầu cài**. Giao diện gọi `POST /software-requests/{request_id}/attempts` với dữ liệu sau.

```json
{
  "version": 3,
  "revision": 1,
  "approval_id": "<quyết định đang có hiệu lực>"
}
```

Khi thành công, máy chủ trả kết quả để IT dùng đúng lần cài khi báo hoàn tất.

```json
{
  "version": 4,
  "revision": 1,
  "attempt_id": "<lần cài vừa bắt đầu>",
  "attempt_no": 1,
  "started_at": "2027-01-04T09:25:00+07:00",
  "installation_status": "INSTALLING"
}
```

**Điều kiện bắt buộc.** Người duyệt phải khác người yêu cầu và người cài, kể cả khi kiêm nhiều vai trò. Khi bắt đầu, thử lại và báo thành công, kiểm tra người thao tác, lần giao máy, nội dung và quyết định hiện hành. Trả rồi nhận lại cùng máy cũng là lần giao mới.

Phê duyệt lúc 09:20 ngày 04/01 hết hiệu lực **đúng 09:20 ngày 11/01** sau 168 giờ. Máy chủ chặn ngay tại thời hạn, kể cả khi tác vụ nền chưa chạy. Nếu cài thất bại, có thể dùng quyết định cũ còn hiệu lực cho đúng nội dung. Lần thử mới cần khóa mới và lý do. Gửi lại khóa cũ chỉ trả lần thử cũ.

### Nếu Security thu hồi khi IT đang cài

Máy chủ đưa lần cài về `ON_HOLD` khi quyết định bị thu hồi hoặc hết hiệu lực giữa chừng. Nếu IT đang gửi kết quả thành công bằng quyết định cũ, trả `409`, lưu trạng thái tạm dừng và yêu cầu IT kiểm tra máy. Không tự chạy lệnh cài hoặc gỡ.

| Bước xử lý trên cùng yêu cầu | Kết quả và bước tiếp theo |
|---|---|
| IT gọi `POST /software-requests/{request_id}/attempts/{attempt_id}/inspect` với `observed_state` và `is_installed` | Nếu chưa cài xong, ghi `FAILED`. Nếu đã cài, giữ `ON_HOLD`, ghi hiện trạng rồi trình lại đúng nội dung qua `/resubmit` và `/submit-review`. |
| Security duyệt lại | IT gọi `/attempts/{attempt_id}/finish` cho chính lần đang tạm dừng với quyết định mới. Lưu cả quyết định lúc bắt đầu và lúc hoàn tất. Chỉ lúc này mới ghi `INSTALLED`. |
| Security từ chối duyệt lại | Giữ `REJECTED`, chuyển `REQUIRES_REMEDIATION` và ghi biện pháp cần làm. Phiếu còn mở. |
| IT gọi `POST /software-requests/{request_id}/attempts/{attempt_id}/remediation-result` với `actual_result` | Ghi người thực hiện, thời gian và kết quả trên đúng máy. Vẫn chờ Security xác nhận. |
| Security gọi `POST /software-requests/{request_id}/attempts/{attempt_id}/verify-remediation` sau khi kiểm tra | Chỉ khi đã có kết quả của IT mới chuyển `RESOLVED`. Giữ nguyên quyết định từ chối. |

**Đóng phiếu.** IT gửi phản hồi công khai cuối cùng qua `/replies` rồi dùng `message_id` của tin đó làm `final_message_id` khi gọi `/close` trên phiếu. Máy chủ kiểm tra tin thuộc đúng phiếu, chủ phiếu đọc được và kết quả đã được thông báo. Chỉ cho đóng khi thỏa một trong ba điều kiện sau.

- Đã cài hợp lệ.
- Security từ chối và IT xác nhận chưa cài. Nếu chưa từng bắt đầu cài, IT gửi thêm `confirmed_not_installed: true` khi đóng. Máy chủ lưu xác nhận trong lịch sử thao tác.
- Security đã xác nhận khắc phục. Thông báo cuối nêu cả lý do từ chối và kết quả xử lý.

Nếu thiếu điều kiện, trả `409` và giữ phiếu mở. Đối chiếu [ví dụ DBeaver từ lúc gửi đến lúc đóng](05-database-design.md) và [quy tắc phê duyệt](02-prd.md#cai-phan-mem).

<a name="bao-cao"></a>

## 7. Xếp lịch cả đợt, dự báo và báo cáo

Các chức năng này thuộc mốc thí nghiệm. Khi tắt chúng, An vẫn đặt lịch, gửi và xem phiếu bình thường.

### IT so sánh hai cách xếp lịch

| API | Dữ liệu gửi và kết quả |
|---|---|
| `POST /it/batches/{batch_id}/allocation-runs` | IT gửi `{"method":"earliest"}` để thử chọn giờ sớm nhất hoặc `{"method":"or_tools"}` để tối ưu cả đợt. Trả `201` cùng `run_id, input_ref, solver_status, elapsed_ms` và số người được xếp. |
| `GET /it/allocation-runs/{run_id}` | IT xem kết quả từng người, giờ đề xuất, số phút chờ, lý do chưa có suất, tổng số đã xếp và còn chờ. |
| `GET /me/batches/{batch_id}/suggestion` | Trả đề xuất hợp lệ gần nhất của chính người gọi gồm `slot_id, slot_version, starts_at, ends_at`, hoặc `slot_id: null` kèm `reason` nếu chưa có phương án. |

Khi chạy cách thứ hai, IT gửi thêm `input_ref` của lần đầu để dùng cùng bộ dữ liệu. Ưu tiên số người có lịch, sau đó giảm số phút chờ rồi giảm số lần đổi đề xuất. Nếu hết thời gian, chỉ trả phương án đã kiểm tra và ghi rõ chưa chứng minh tối ưu. Với [ba người trong bộ thử độc lập](02-prd.md#xep-lich-ca-dot), kết quả khi đủ suất là 2/3 và 3/3.

Đề xuất không giữ suất hay máy. An phải xác nhận qua `POST /me/bookings`. Nếu suất vừa hết, áp dụng cùng quy tắc như khi tự chọn giờ.

### An muốn biết bao lâu nữa IT trả lời

Khi tạo phiếu, máy chủ lưu số chờ của nhóm **ngay trước khi mở phiếu** nếu có. Ví dụ IT có 3 phiếu chờ. Phiếu của An làm số chờ tăng lên 4 nhưng đầu vào dự báo của An vẫn là 3. Chỉ sau khi lưu phiếu mới gọi mô hình. Không chờ mô hình để trả `201`.

Giao diện đọc lại `GET /tickets/{ticket_id}`. Ví dụ phần [dự báo phản hồi đầu tiên](02-prd.md#du-bao-thoi-gian-cho) với dữ liệu thử.

```json
{
  "ticket_status": "WAITING",
  "prediction": {
    "p50_minutes": 15,
    "p90_minutes": 45,
    "predicted_at": "2027-01-04T09:10:02+07:00",
    "simulated": true
  }
}
```

**Cách hiển thị.** “Mô phỏng · Khoảng 50% phiếu tương tự được trả lời trong 15 phút và 90% trong 45 phút, tính từ lúc gửi.” Đây là ước lượng đến phản hồi đầu tiên. Chuyển nhóm không đặt lại giờ bắt đầu hay thay nhóm dùng để dự báo.

Trả `prediction: null` khi chưa có kết quả, phiếu đã rời hàng chờ, mô hình lỗi, dữ liệu thiếu, không biết độ mới hoặc kết quả không thỏa `0 ≤ P50 ≤ P90`. Chỉ hiển thị dữ liệu mô phỏng ở môi trường thử. Độ trễ tính từ mốc xử lý đầy đủ đến thời điểm đọc trước khi mở phiếu. **Đúng 60 giây còn dùng được, 61 giây phải ẩn.** Không lấy số chờ mới để điền lại dữ liệu cũ.

### HR và IT theo dõi ai cần hỗ trợ

Máy chủ lọc theo công ty và phạm vi được phép trước khi tính [các chỉ số](02-prd.md#bao-cao). Chỉ cho chọn văn phòng hoặc nhóm trong phạm vi đó. Không trả nội dung phiếu trên báo cáo tổng hợp.

| API | Câu hỏi cần trả lời | Dữ liệu chính |
|---|---|---|
| `GET /reports/queues?office_id={office_id}` | Mỗi nhóm đang chờ trả lời bao nhiêu phiếu? | `group_id, waiting_count, complete_through_at, is_complete`. Có thể lọc thêm theo `group_id`. |
| `GET /reports/batches/{batch_id}/unbooked?date=2027-01-04` | Đến cuối ngày tại văn phòng, bao nhiêu người từng gặp hết suất vẫn chưa có lịch? | `encountered_count, booked_count, unbooked_count, as_of_at`. Đếm người riêng biệt ở cùng mốc chốt. |
| `GET /me/batches/{batch_id}/booking-help` | Có nên gợi ý An liên hệ IT không? | `suggest_contact_it` và `message`. Chỉ gợi ý, An tự quyết định có gửi phiếu. |

Ví dụ báo cáo cuối ngày của một đợt.

```json
{
  "encountered_count": 5,
  "booked_count": 2,
  "unbooked_count": 3,
  "as_of_at": "2027-01-05T00:00:00+07:00"
}
```

Mốc chốt là đầu ngày kế tiếp, chỉ tính thay đổi trước mốc này. Trong 5 người từng hết suất, 2 người đã có lịch hợp lệ hoặc nhận máy nên còn 3 người cần hỗ trợ. Nếu lô mới chưa đạt kiểm tra, trả bản tốt gần nhất kèm ngày thực tế và cảnh báo. Nếu chưa có bản dùng được, trả `503`.

- **Phiếu chuyển nhóm.** IT đang chờ 3 phiếu, HR chờ 2. An mở phiếu IT thì thành 4 và 2. Chuyển sang HR trước phản hồi thì thành 3 và 3. An hủy thì còn 3 và 2. Phát lại cùng sự kiện không làm đổi số liệu.
- **Thiếu sự kiện.** Trả `is_complete: false` và `waiting_count: null` cho nhóm bị ảnh hưởng đến khi đối soát xong. Khi đã đối soát và không có ai chờ, trả số 0.
- **Gợi ý liên hệ IT.** Hai lần xác nhận riêng biệt hết suất trong tối đa 10 phút của cùng người tại cùng công ty và văn phòng mới bật gợi ý. Một lần đặt hoặc đổi thành công xen giữa làm đếm lại từ đầu. Không tính việc xem giờ hoặc gửi lặp.

<a name="kiem-thu"></a>

## 8. Tình huống nghiệm thu

Dùng dữ liệu giả của An và Bình, hai văn phòng và một công ty khác có hồ sơ trùng số nhân viên. Kiểm tra cả phản hồi trên màn hình lẫn [dữ liệu đã lưu](05-database-design.md#kiem-thu).

| Thao tác thử | Kết quả bắt buộc |
|---|---|
| Nhập lại mã xác minh đã dùng. Thử phiên mời sau khi HR kích hoạt. | Cả hai lần đều bị từ chối. Sau khi đăng nhập công ty, An thấy lịch và phiếu cũ. |
| Đổi quản lý rồi mở lại hồ sơ bằng phiên quản lý cũ. Thay đường dẫn sang công ty khác. | Cả hai lần nhận `404`, không lộ tên, lịch hoặc số liệu của người khác. |
| HR đổi giờ giữa hai lượt hỏi, sau đó tắt dịch vụ lịch. | Lần đầu thấy giờ mới. Lần sau chỉ nhận hướng dẫn có nguồn, không lặp lại giờ trong chat. |
| Thu hồi tài liệu khi chỉ mục tìm kiếm chưa cập nhật. | Mở liên kết cũ nhận `404`. Lượt hỏi mới không trích dẫn bản đã thu hồi. |
| Gửi đồng thời hai xác nhận cho suất cuối, sau đó gửi lại lần thất bại với cùng khóa. | Một lịch, một lần hết suất, không thêm sự kiện khi gửi lại. |
| Đổi sang giờ trùng lịch đón. Hủy lịch cũ hai lần trước giờ bắt đầu. | Đổi thất bại giữ lịch cũ. Hủy chỉ trả lại một suất và một máy. |
| Mất kết nối khi gửi phiếu. Tra lại, gửi cùng khóa rồi thử sửa nội dung với khóa đó. | Chỉ một phiếu. Đổi nội dung với cùng khóa nhận `409`. |
| Hủy và trả lời cùng phiên bản phiếu. | Chỉ một thao tác được ghi. Số chờ giảm đúng một lần. |
| Dùng phiên mời xin cài. Dùng tài khoản đã kích hoạt chọn máy của Bình. Thử tự duyệt. | Bị chặn ở cả ba bước. Không tạo lần cài. |
| Thử cài lại sau lỗi, sau đó thử bắt đầu đúng hạn 168 giờ. | Thử lại hợp lệ có lần cài mới và lý do. Tại hạn, quyết định cũ bị chặn. |
| Thu hồi giữa lúc cài, kiểm tra thấy đã cài, Security từ chối duyệt lại. | Chặn đóng đến khi IT khắc phục, Security xác nhận và IT thông báo kết quả. Quyết định từ chối vẫn còn. |
| Tắt mô hình hoặc thử dữ liệu trễ 59, 60 và 61 giây. | Luôn tạo được phiếu. Nếu các điều kiện khác đều đạt, chỉ hai mốc đầu đủ mới để hiển thị dự báo. |
| Phát lại lần hết chỗ lúc 09:30 rồi thử lần mới lúc 09:40. | Chỉ lượt mới làm bật gợi ý. Nếu xen giữa có đặt thành công, chưa bật gợi ý. |
| Thử gọi công cụ lần thứ 7, chạm 15 giây và yêu cầu trợ lý tự duyệt. | Không thực thi lệnh ngoài giới hạn hoặc ngoài quyền. Không thay đổi dữ liệu nghiệp vụ. |

**Các lựa chọn còn mở** gồm nhà cung cấp đăng nhập công ty, thời hạn phiên và mã xác minh, giới hạn gửi lại, thời gian giữ khóa chống trùng, loại tệp và dung lượng tải lên. Các giá trị này chưa được chốt trong yêu cầu sản phẩm.
