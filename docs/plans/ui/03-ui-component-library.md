# Làm các thành phần giao diện dùng chung

[Nhánh giao diện](../README.md#giao-dien) · [Kiến trúc frontend](../../specs/09-frontend-architecture.md) · [Đăng nhập bằng thư mời](../02-invitation-login.md)

**Cần có trước** · [Thống nhất màu sắc, chữ và khoảng cách](02-design-system.md)

**Kết quả** · Bộ thành phần đủ dựng trang nhập mã, thẻ lịch và thông báo trạng thái.

**Nơi triển khai** · `apps/portal/src/components/ui/` · `apps/portal/src/components/shared/`

## Việc cần làm

- [ ] Khởi tạo shadcn/ui theo cấu hình của portal. Trước tiên thêm nút, nhãn, ô nhập và thẻ. Khi đến nghiệp vụ cần xác nhận mới thêm hộp thoại và bảng.
- [ ] Tạo trạng thái đang tải, rỗng, bị từ chối, lỗi có nút thử lại. Thông báo lỗi gắn với trường tương ứng. Nút đang gửi chặn bấm lặp.
- [ ] Thử bằng form nhập mã và thẻ lịch. Dùng dữ liệu giả cho trạng thái chờ, thành công và hết hạn. Component dùng chung nhận nội dung qua tham số, giữ logic phiên ở tính năng đăng nhập.

## Điều kiện hoàn thành

- [ ] Dùng bàn phím gửi mã, thử nhập sai rồi sửa. Thông báo được đọc đúng, tiêu điểm không mất và chỉ có một lần gửi khi bấm liên tiếp.
- [ ] Lưu kiểm thử thành phần cạnh mã giao diện. Dùng lại các thành phần này cho đăng nhập và trang lịch.

**Tiếp theo** · [Dựng bố cục đăng nhập và làm việc](04-application-layout.md)
