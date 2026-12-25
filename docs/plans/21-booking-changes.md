# Đổi và hủy lịch

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 8](../specs/07-implementation-plan.md#tuan-8) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Giao diện đổi, hủy và kiểm thử trước, đúng giờ hẹn.

**Cần có trước** · [Ghi lịch trong một giao dịch](20-booking-confirmation.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/bookings/` · `services/api/app/modules/onboarding/` · `apps/portal/src/features/bookings/` · `tests/integration/`

## Các bước thực hiện

- [ ] Khi đổi, loại chính lịch đang sửa khỏi phép tính. Khóa cả hai khung theo thứ tự cố định và chỉ nhả máy cũ khi có phương án hợp lệ.
- [ ] Yêu cầu xác nhận hủy trước giờ hẹn, kiểm tra chưa bàn giao. Dùng lại khóa cũ khi gửi lặp.
- [ ] Chặn HR đổi lịch đón trùng lịch đã giữ. Tải lại khi gặp phiên bản cũ, hiển thị lịch còn hiệu lực sau lỗi.

`PATCH /me/bookings/{booking_id}` giữ mã hẹn. `POST /me/bookings/{booking_id}/cancel` chỉ chấp nhận trước giờ bắt đầu và chưa bàn giao.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách đổi sang giờ vừa hết chỗ rồi hủy lịch ban đầu hai lần. Máy và suất chỉ được giải phóng một lần.

**Đối chiếu** · [Nhận máy](../specs/06-api-specification.md#nhan-may) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [IT xác nhận bàn giao](22-device-handover.md)
