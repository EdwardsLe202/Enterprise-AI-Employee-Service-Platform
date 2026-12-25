# Làm nút kích hoạt cho HR

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 5](../specs/07-implementation-plan.md#tuan-5) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Biên bản kích hoạt và kiểm thử giữ nguyên hồ sơ.

**Cần có trước** · [Làm màn hình tiếp nhận cho HR](03-hr-onboarding.md) · [Nối đăng nhập công ty](12-company-login.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/employees/` · `services/api/app/modules/auth/` · `apps/portal/src/features/onboarding/` · `tests/integration/`

## Các bước thực hiện

- [ ] Trên trang HR, hiển thị hồ sơ cần liên kết, thông tin đã xác minh và bước xác nhận cuối.
- [ ] Khóa hồ sơ, kiểm tra phiên bản và liên kết duy nhất. Cấp quyền nhân viên, thu hồi phiên mời, lưu lịch sử trong một lần ghi.
- [ ] Chuyển phiên cũ về màn hình đăng nhập. Thử gây lỗi giữa lúc kích hoạt để chắc chắn không tồn tại trạng thái nửa chừng.

`POST /hr/employees/{employee_id}/activate` phải vô hiệu tất cả phiên mời, gồm cả phiên trên thiết bị thứ hai.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách để trang cũ mở khi HR kích hoạt. Trang cũ bị từ chối, tài khoản mới vẫn thấy lịch và công việc trước đó.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Hiển thị số ngày phép](14-leave-balance.md)
