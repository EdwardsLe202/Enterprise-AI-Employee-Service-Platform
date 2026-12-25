# Ghi lịch trong một giao dịch

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 7](../specs/07-implementation-plan.md#tuan-7) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · API đặt lịch và kết quả tranh suất từ hai phiên.

**Cần có trước** · [Chống gửi trùng và phục hồi sau mất mạng](16-safe-retries.md) · [Cho An chọn giờ](19-available-slots.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/bookings/` · `services/api/app/modules/inventory/` · `apps/portal/src/features/bookings/` · `tests/integration/`

## Các bước thực hiện

- [ ] Dùng khóa thao tác lúc xác nhận. Khóa người, lịch, khung rồi máy theo thứ tự ổn định. Kiểm tra lại phiên bản và điều kiện trong giao dịch.
- [ ] Thành công thì lưu lịch, lần thử và sự kiện. Nếu hết suất, lưu lần từ chối riêng. Không tính sai quyền hoặc xung đột giờ là hết suất.
- [ ] Cho giao diện hiển thị mã hẹn sau khi lưu. Viết phép thử đồng thời cả trường hợp chỉ còn một suất lẫn chỉ còn một máy.

`POST /me/bookings` trả 201 khi có lịch. Hết suất trả 409 và lưu một lần thử, không thêm lịch hoặc giữ máy mới.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng hai phiên độc lập cùng đặt suất cuối. Chỉ một người có mã hẹn. Người còn lại thấy giờ khác. Gửi lại kết quả hết suất không tạo thêm lượt thất bại.

**Đối chiếu** · [Nhận máy](../specs/06-api-specification.md#nhan-may) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Đổi và hủy lịch](21-booking-changes.md)
