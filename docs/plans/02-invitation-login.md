# Mở thư mời và hiển thị lịch

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 1](../specs/07-implementation-plan.md#tuan-1) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Kịch bản trình duyệt từ thư đến lịch và kiểm thử đăng xuất.

**Cần có trước** · [Tạo hồ sơ và lịch đón](01-employee-data.md) · [Khung giao diện](ui/04-application-layout.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/auth/` · `services/api/app/modules/onboarding/` · `apps/portal/src/app/(auth)/invitation/` · `apps/portal/src/app/(workspace)/dashboard/` · `apps/portal/src/features/auth/` · `apps/portal/src/features/onboarding/` · `services/api/tests/` · `tests/e2e/`

## Các bước thực hiện

- [ ] Hoàn thành [thành phần dùng chung](ui/03-ui-component-library.md) và [hai bố cục](ui/04-application-layout.md) với dữ liệu giả trước khi nối phiên thật. Dùng trang `/invitation` để nhập mã và `/dashboard` để xem lịch.
- [ ] Tạo thư mời, mã xác minh, phiên, nhật ký và bảng lưu thao tác. Khi mở `GET /me`, trả quyền xem lịch và việc cá nhân theo phiên. Chỉ lưu giá trị dùng để kiểm tra bí mật. Cấu hình hạn dùng và giới hạn nhập sai.
- [ ] Nối API cấp thư, gửi mã vào Mailpit, xác minh và hủy phiên. Dùng giao dịch để hai lần nhập mã đồng thời chỉ tạo một phiên.
- [ ] Làm trang nhập mã và lịch hôm nay. Lấy danh tính từ cookie, kiểm tra quyền khi đọc lại. Phân biệt lịch rỗng với không đọc được lịch.

Luồng tối thiểu đi từ `POST /auth/invitations/challenge` đến `POST /auth/invitations/verify`, sau đó đọc `GET /me` và `GET /me/schedule`. Đăng xuất bằng `DELETE /auth/session`.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo [luồng đăng nhập](../specs/06-api-specification.md#dang-nhap). An thấy 09:00, lễ tân tầng 1 và tên chị Hà. Dùng lại mã, dùng thư hết hạn, mở lịch Bình hoặc dùng phiên đã đăng xuất đều bị chặn.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Hiện menu theo quyền](ui/05-role-based-navigation.md) rồi [làm màn hình tiếp nhận cho HR](03-hr-onboarding.md)
