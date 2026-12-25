# Nối đăng nhập công ty

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 5](../specs/07-implementation-plan.md#tuan-5) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Luồng đăng nhập công ty thử nghiệm và kiểm thử cách ly danh tính.

**Cần có trước** · [Mở thư mời và hiển thị lịch](02-invitation-login.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/auth/` · `apps/portal/src/app/(auth)/login/` · `apps/portal/src/features/auth/`

## Các bước thực hiện

- [ ] Tạo nhà cung cấp danh tính mô phỏng riêng cho môi trường phát triển, chuẩn bị hai tài khoản trùng tên.
- [ ] Nối trang đăng nhập và đường nhận kết quả. Xác minh yêu cầu đăng nhập, ghép theo nguồn và định danh đã xác nhận.
- [ ] Tạo phiên tài khoản, phân biệt với phiên mời. Thử đăng xuất, tài khoản bị khóa và phản hồi đăng nhập không khớp.

Kiểm tra cả đường `GET /auth/login` và `GET /auth/callback`. Chỉ ghép hồ sơ với cặp `issuer` và `subject` đã xác minh.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với hai người trùng tên. Không tự gộp tài khoản. Đổi công ty hoặc dùng danh tính đã liên kết với người khác phải bị chặn.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Làm nút kích hoạt cho HR](13-employee-activation.md)
