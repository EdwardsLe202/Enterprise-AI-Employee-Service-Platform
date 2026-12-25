# Dựng bố cục đăng nhập và làm việc

[Nhánh giao diện](../README.md#giao-dien) · [Kiến trúc frontend](../../specs/09-frontend-architecture.md) · [Đăng nhập bằng thư mời](../02-invitation-login.md)

**Cần có trước** · [Làm các thành phần giao diện dùng chung](03-ui-component-library.md)

**Kết quả** · Hai bố cục dùng chung và trang lịch mẫu co giãn theo màn hình.

**Nơi triển khai** · `apps/portal/src/app/(auth)/` · `apps/portal/src/app/(workspace)/` · `apps/portal/src/components/layouts/`

## Việc cần làm

- [ ] Tạo bố cục gốc với ngôn ngữ, kiểu chữ và cấu hình chung. Tách nhóm đăng nhập đơn giản khỏi nhóm có điều hướng. Giữ trang trạng thái và kiểm tra sức khỏe hoạt động.
- [ ] Làm thanh đầu trang, menu thu gọn, tiêu đề trang và vùng nội dung. Bảo đảm thứ tự Tab hợp lý, phím Escape đóng menu di động và trả tiêu điểm.
- [ ] Đặt trang lịch mẫu ở đường dẫn `/dashboard`. Thêm chờ tải, lỗi, thử lại và trạng thái chưa có lịch. Không dùng tên hoặc quyền cố định của An trong mã thật.

## Điều kiện hoàn thành

- [ ] Mở trực tiếp `/invitation` và `/dashboard` trên màn hình 360, 768 và 1440 pixel. Không có đường dẫn chứa tên nhóm trong ngoặc hoặc hai trang cùng nhận một URL.
- [ ] Lưu kết quả kiểm thử khung trang. Khi nối phiên ở bước đăng nhập, chặn truy cập trang riêng nếu chưa xác minh.

**Tiếp theo** · [Nối phiên đăng nhập và lịch thật](../02-invitation-login.md)
