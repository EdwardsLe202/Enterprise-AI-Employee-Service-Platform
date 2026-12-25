# IT xác nhận bàn giao

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 8](../specs/07-implementation-plan.md#tuan-8) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Lịch sử giao trả và ca thử giao cùng máy hai lần.

**Cần có trước** · [Làm trang của quản lý trực tiếp](04-manager-tasks.md) · [Đổi và hủy lịch](21-booking-changes.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/inventory/` · `services/api/app/modules/bookings/` · `apps/portal/src/app/(workspace)/devices/` · `apps/portal/src/features/inventory/` · `apps/portal/src/features/onboarding/`

## Các bước thực hiện

- [ ] Danh sách IT chỉ hiện người và máy đúng văn phòng. Đối chiếu mã hẹn, phiên bản và thiết bị trước khi xác nhận.
- [ ] Cập nhật lịch, lần giao máy và việc đã nhận cùng giao dịch. Không giải phóng suất đã dùng trong khung giờ đó.
- [ ] Trang thiết bị chỉ hiển thị lần giao còn hiệu lực. Khi trả rồi giao lại cùng máy, tạo lần giao mới và giữ lịch sử.

Sau `POST /it/bookings/{booking_id}/handover`, `GET /me/devices` phải trả đúng lần giao. Sau khi trả máy, lần giao cũ không còn trong danh sách.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo [quy trình nhận máy](../specs/06-api-specification.md#nhan-may). An không tự giao máy được. Một laptop không thể có hai người cùng giữ.

**Đối chiếu** · [Nhận máy](../specs/06-api-specification.md#nhan-may) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Đóng gói bản 160 giờ](23-local-release.md)
