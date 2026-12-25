# Tạo hồ sơ và lịch đón

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 1](../specs/07-implementation-plan.md#tuan-1) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Tập lệnh tạo bảng, dữ liệu trong `fixtures/` và bài thử đọc lịch theo từng công ty.

**Cần có trước** · [Khởi tạo nền tảng dự án](00-project-bootstrap.md)

**Nơi triển khai dự kiến** · `services/api/migrations/` · `services/api/app/modules/employees/` · `services/api/app/modules/onboarding/` · `fixtures/` · `tests/integration/`

## Các bước thực hiện

- [ ] Khởi tạo Alembic tại `services/api/`. Viết tập lệnh tạo bảng theo thứ tự công ty, văn phòng, phòng ban, hồ sơ rồi đến phân công và quyền. Ghép công ty vào khóa ngoại.
- [ ] Thêm lịch và việc tiếp nhận. Kiểm tra giờ kết thúc sau giờ bắt đầu, khoảng quản lý không chồng nhau và quản lý khác nhân viên.
- [ ] Viết lệnh nạp mẫu chạy lại được. Tạo lịch riêng của An và Bình, tài khoản mô phỏng cho HR và quản lý. Dùng lại số nhân viên của An ở công ty khác để thử cách ly.

Tạo An và Bình có cùng ngày nhận việc nhưng khác giờ đón. Dùng khóa ghép công ty với hồ sơ để kiểm tra trường hợp trùng số nhân viên giữa hai công ty.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách nạp lại hai lần. An vẫn chỉ có một hồ sơ, một quản lý và một lịch 09:00–09:30. Không thể gán người của công ty khác làm quản lý.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · Hoàn tất [khung giao diện](ui/04-application-layout.md) rồi [mở thư mời và hiển thị lịch](02-invitation-login.md)
