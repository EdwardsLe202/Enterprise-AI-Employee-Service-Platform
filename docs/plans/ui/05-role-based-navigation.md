# Hiện menu đúng vai trò và phiên đăng nhập

[Nhánh giao diện](../README.md#giao-dien) · [Kiến trúc frontend](../../specs/09-frontend-architecture.md) · [Màn hình tiếp nhận HR](../03-hr-onboarding.md)

**Cần có trước** · [Dựng bố cục đăng nhập và làm việc](04-application-layout.md) và [phiên đăng nhập thật](../02-invitation-login.md)

**Kết quả** · Menu dựa trên quyền của người đang đăng nhập và các chức năng đã sẵn sàng.

**Nơi triển khai** · `apps/portal/src/components/navigation/` · `apps/portal/src/features/auth/` · `services/api/app/modules/auth/`

## Việc cần làm

- [ ] Thêm `capabilities` vào [`GET /me`](../../specs/06-api-specification.md#dang-nhap) để chọn mục có thể mở. Nếu thiếu danh sách quyền hoặc phiên lỗi, ẩn các mục nghiệp vụ chưa xác minh. Không suy quyền từ URL hay tên hiển thị.
- [ ] Kiểm tra phiên mời, nhân viên, quản lý, HR, IT, Security và một người kiêm nhiệm. Chỉ hiện trang đã triển khai. Dùng dữ liệu mô phỏng cho chức năng sẽ có ở tuần sau.
- [ ] Khi đổi tài khoản hoặc bị thu hồi quyền, xóa nội dung riêng đang giữ, làm mới menu và xử lý trường hợp đường dẫn cũ bị từ chối. Backend vẫn kiểm tra từng đối tượng.

## Điều kiện hoàn thành

- [ ] Thử menu với phản hồi mẫu cho HR và quản lý, rồi đăng nhập Bình sau An. Khi các trang nghiệp vụ hoàn thành, kiểm tra lại bằng đường dẫn thật và quyền đã bị thu hồi. Không hiện dữ liệu cũ kể cả lúc chờ tải.
- [ ] Lưu ma trận menu theo phiên. Mỗi khi thêm trang mới, thêm một trường hợp được phép và một trường hợp bị chặn.

**Tiếp theo** · [Màn hình của HR](../03-hr-onboarding.md)
