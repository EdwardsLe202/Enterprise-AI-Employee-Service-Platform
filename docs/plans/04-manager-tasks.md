# Làm trang của quản lý trực tiếp

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 2](../specs/07-implementation-plan.md#tuan-2) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Trang quản lý và bằng chứng quyền thay đổi ngay khi chuyển nhóm.

**Cần có trước** · [Làm màn hình tiếp nhận cho HR](03-hr-onboarding.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/onboarding/` · `services/api/app/modules/employees/` · `apps/portal/src/app/(workspace)/manager/` · `apps/portal/src/features/onboarding/` · `tests/security/`

## Các bước thực hiện

- [ ] Dùng lại điều hướng của portal. Sau khi HR đổi quản lý, tải lại dữ liệu và gỡ hồ sơ đã mất quyền khỏi màn hình, kể cả khi đang mở trang chi tiết.
- [ ] Chọn nhân viên có quan hệ quản lý còn hiệu lực tại thời điểm xem. Chỉ trả trường liên quan đến tiếp nhận.
- [ ] Cho HR đóng phân công cũ và mở phân công mới cùng giao dịch. Thử trước, đúng và sau giờ hiệu lực.
- [ ] Làm danh sách việc theo người phụ trách. Chặn cập nhật thay người khác và chặn hoàn tất việc nhận máy qua đường này.

`GET /manager/onboarding` trả lịch và việc tiếp nhận. Thử thay người quản lý khi trang chi tiết đang mở. Không trả phiếu riêng hoặc số dư phép ở lần tải lại.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách chuyển An từ chị Hà sang quản lý mới. Chị Hà mất quyền ngay lần đọc tiếp theo. Không ai được tự đánh dấu đã bàn giao máy ở trang này.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Làm kho hướng dẫn của HR](05-policy-publishing.md)
