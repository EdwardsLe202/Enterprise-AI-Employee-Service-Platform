# Tạo biểu mẫu xin cài DBeaver

[Giai đoạn 3 · Phê duyệt phần mềm](README.md#phe-duyet) · [Tuần 9](../specs/07-implementation-plan.md#tuan-9) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Hai đường gửi yêu cầu và kiểm thử đúng chủ máy.

**Cần có trước** · [Làm nút kích hoạt cho HR](13-employee-activation.md) · [Làm hàng chờ của HR và IT](17-support-queue.md) · [IT xác nhận bàn giao](22-device-handover.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/software_requests/` · `services/api/app/modules/tickets/` · `apps/portal/src/app/(workspace)/tickets/` · `apps/portal/src/features/software-requests/`

## Các bước thực hiện

- [ ] Tạo biểu mẫu chọn lần giao máy hiện tại, phần mềm, phiên bản và mục đích. Chỉ mở cho tài khoản đã kích hoạt.
- [ ] Xử lý tạo phiếu mới cùng yêu cầu hoặc gắn vào phiếu IT còn mở. Bảo đảm mỗi phiếu chỉ có một yêu cầu phần mềm.
- [ ] Lưu bản xác nhận đầu tiên, hiển thị chờ IT. Gửi lại khóa cũ không sinh thêm phiên bản. Kiểm tra cả trường hợp vừa trả máy.

Khi đã có phiếu IT, dùng `POST /tickets/{ticket_id}/software-request`. Khi mở mới, gửi `software` trong `POST /tickets`. Trong cả hai trường hợp, chọn đúng `device_assignment_id`.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng phiên mời, máy của Bình và laptop An đã trả. Cả ba đều bị chặn. Khi An bổ sung trên phiếu cũ, mã phiếu và thời điểm phản hồi đầu tiên không đổi.

**Đối chiếu** · [Phê duyệt và cài đặt](../specs/06-api-specification.md#phan-mem) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tạo màn hình kiểm tra của Helpdesk](25-helpdesk-review.md)
