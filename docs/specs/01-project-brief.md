# Tổng quan · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

Nhân viên có thể hỏi bằng tiếng Việt để xem lịch, tra quy định, đặt giờ nhận máy và nhờ bộ phận nhân sự (HR) hoặc kỹ thuật (IT) hỗ trợ. Người sắp đi làm có thể dùng cổng ngay cả khi chưa có email công ty.

## Ngày mai An đến lúc mấy giờ?

Tối Chủ nhật, An đọc lại thư mời nhận việc ở Hà Nội. Thư ghi 08:30 nhưng HR vừa đổi lịch. An mở liên kết trong thư, nhập mã xác minh rồi hỏi trợ lý.

> **An** · Mai em đến lúc mấy giờ? Chưa có email công ty thì em nhận laptop thế nào ạ?
>
> **Trợ lý** · Sáng thứ Hai 04/01/2027, chị Hà, quản lý trực tiếp của bạn, sẽ đón bạn lúc **09:00** tại lễ tân tầng 1. Bạn sẽ gặp nhóm đến 09:30.
>
> Để nhận máy, bạn trình mã hẹn tại bàn IT tầng 2. Bước này chưa cần email công ty. Bạn muốn xem giờ trống sau 09:30 không?

Đây là ví dụ giả lập. Trợ lý lấy **giờ đón** từ lịch cá nhân mới nhất của An và **cách nhận máy** từ hướng dẫn của IT. An chỉ có lịch nhận máy sau khi chọn giờ và xác nhận. Nếu hết chỗ, An có thể gửi phiếu nhờ IT hỗ trợ.

## Ai dùng cổng này?

| Người dùng | Việc cần làm |
|---|---|
| Người sắp nhận việc | Xem lịch, người đón, giấy tờ cần mang và hướng dẫn đúng văn phòng. |
| Nhân viên mới | Đặt, đổi hoặc hủy giờ nhận máy. Theo dõi việc cần làm và phiếu hỗ trợ. |
| Nhân viên đã kích hoạt tài khoản | Xem số ngày phép, tra quy định và xin cài phần mềm trên máy đã nhận. |
| Quản lý trực tiếp | Xem lịch đón người mình quản lý, giới thiệu với nhóm và hướng dẫn công việc tuần đầu. |
| Nhân sự (HR) | Cập nhật lịch và tài liệu, trả lời phiếu, theo dõi ai còn cần hỗ trợ. |
| Hỗ trợ kỹ thuật (IT Helpdesk) | Mở suất, giao máy, xử lý phiếu và cài phần mềm đã được duyệt. |
| An toàn thông tin (Security) | Xem xét yêu cầu cài phần mềm, đề nghị bổ sung, duyệt hoặc từ chối kèm lý do. |

Ví dụ, An muốn cài DBeaver để làm việc với cơ sở dữ liệu. Trợ lý soạn phiếu, An xác nhận, IT kiểm tra và Security xét duyệt. Sau khi được duyệt, IT mới cài và báo kết quả. Nhờ vậy, An biết yêu cầu đang chờ ai xử lý.

## Năm phần của sản phẩm

| Phần | Xem yêu cầu chi tiết |
|---|---|
| Trước ngày nhận việc (Preboarding) | [Mở thư mời và xem lịch đón](02-prd.md#thu-moi) |
| Ngày đầu đi làm (Onboarding) | [Nhận máy](02-prd.md#dat-lich-nhan-may) và [kích hoạt tài khoản](02-prd.md#kich-hoat-tai-khoan) |
| Nhân viên tự tra cứu (Employee Self-Service) | [Hỏi cùng lúc về lịch riêng và quy định chung](02-prd.md#hoi-nhieu-y) |
| Hỗ trợ kỹ thuật (IT Service Management) | [Gửi phiếu](02-prd.md#phieu-ho-tro) và [xin cài phần mềm](02-prd.md#cai-phan-mem) |
| Trợ lý và phân tích (AI & Analytics) | [Xếp lịch cả đợt](02-prd.md#xep-lich-ca-dot), [dự báo thời gian chờ](02-prd.md#du-bao-thoi-gian-cho) và [xem báo cáo](02-prd.md#bao-cao) |

## Ba mốc triển khai

1. **Tra cứu.** An đăng nhập bằng thư mời, hỏi lịch và mở hướng dẫn. Nếu HR đổi giờ, An thấy giờ mới. Người khác không mở được lịch của An.
2. **Bản dùng thử.** An đặt máy, gửi phiếu và theo dõi duyệt phần mềm. Hai người tranh suất cuối chỉ có một người đặt được. Gửi lại cùng yêu cầu vẫn chỉ tạo một phiếu.
3. **Bản bảo vệ.** So sánh hai cách xếp lịch, đo sai số dự báo và thử phục hồi khi có tải. Nếu đủ dữ liệu, so sánh cách nhận diện nhiều ý trong một câu tiếng Việt.

Kế hoạch tham khảo ước tính 80 giờ cho mốc đầu và 160 giờ lũy kế cho hai mốc chạy trên máy cá nhân. Cần tính thêm công sức cho bước duyệt phần mềm. Phạm vi hiện tại chưa gồm tuyển dụng, tính lương, tạo hoặc duyệt đơn nghỉ, tự cấp quyền hay tự cài phần mềm.

## Đo hiệu quả thế nào?

Cho hai nhóm thử tìm giờ hẹn, tra giấy tờ, đặt máy và gửi phiếu. Một nhóm dùng thư và tài liệu mẫu trước, nhóm kia dùng trợ lý trước. Đổi cách làm và hồ sơ ở lượt sau.

- **Người mới** hoàn thành đúng bao nhiêu việc, mất bao lâu, phải hỏi HR mấy lần và có bao nhiêu phiếu chuyển nhầm?
- **IT** xếp được lịch cho bao nhiêu người khi đủ và thiếu máy? Có lần nào vượt sức chứa không?
- **An toàn dữ liệu.** Dừng phát hành nếu xảy ra một lần đọc sai quyền hoặc thay đổi dữ liệu khi chưa được phép.

Ghi số người tham gia và số lượt thử. Kết quả mô phỏng chỉ phản ánh các tình huống đã thử. Khi chuẩn bị bảo vệ, xem [cách chấm điểm Module III](02-prd.md#cham-diem).
