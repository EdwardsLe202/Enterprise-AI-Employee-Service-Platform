# Làm màn hình tiếp nhận cho HR

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 2](../specs/07-implementation-plan.md#tuan-2) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Trang HR và kiểm thử hai người sửa một lịch.

**Cần có trước** · [Mở thư mời và hiển thị lịch](02-invitation-login.md) · [Menu theo quyền](ui/05-role-based-navigation.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/employees/` · `services/api/app/modules/onboarding/` · `services/api/app/modules/auth/` · `apps/portal/src/app/(workspace)/hr/` · `apps/portal/src/features/onboarding/`

## Các bước thực hiện

- [ ] Nối [menu theo quyền](ui/05-role-based-navigation.md) với `GET /me`. Thử đường dẫn trực tiếp khi người xem chưa được phép vào khu vực HR.
- [ ] Tạo danh sách hồ sơ theo văn phòng và biểu mẫu tìm quản lý. Kiểm tra phạm vi cả lúc mở và lúc lưu.
- [ ] Thêm cấp lại, thu hồi thư và vô hiệu phiên liên quan. Gửi qua hộp thư thử. Kiểm tra mẫu dữ liệu đủ 30 thư.
- [ ] Tạo và sửa lịch đón, giới thiệu theo múi giờ văn phòng. Gửi phiên bản đã đọc, yêu cầu tải lại khi có người sửa trước.

Tạo lịch qua `POST /hr/employees/{employee_id}/appointments`. Khi gọi `PATCH /hr/appointments/{appointment_id}` với phiên bản cũ, trả 409 và giữ lịch đang có.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách mở lịch trên hai cửa sổ. HR đổi giờ ở cửa sổ đầu. Cửa sổ còn lại phải tải lại trước khi ghi đè. Cấp lại thư phải vô hiệu thư cũ.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Làm trang của quản lý trực tiếp](04-manager-tasks.md)
