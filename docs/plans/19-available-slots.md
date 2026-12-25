# Cho An chọn giờ

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 7](../specs/07-implementation-plan.md#tuan-7) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Trang chọn giờ và bảng ca kiểm thử trùng lịch.

**Cần có trước** · [Làm màn hình cho IT chuẩn bị máy](18-device-inventory.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/bookings/` · `apps/portal/src/app/(workspace)/bookings/` · `apps/portal/src/features/bookings/`

## Các bước thực hiện

- [ ] Lấy đúng đợt của người hỏi, lọc theo ngày, giờ rảnh và lịch bắt buộc. Hai khoảng chạm nhau ở đầu mút vẫn hợp lệ.
- [ ] Trừ lịch đã chốt và máy đang giữ ở mọi khung. Sắp giờ từ sớm đến muộn, trả phiên bản của từng khung.
- [ ] Hiện chi tiết trước xác nhận. Khi chưa có chỗ, cho đổi ngày hoặc xem nháp hỏi IT. Bỏ lựa chọn chỉ đóng màn hình.

Gọi `GET /me/batches/{batch_id}/slots`. Lưu `slot_version` theo trường `version` của suất đã xem và gửi khi An xác nhận ở kế hoạch tiếp theo.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với lịch đón 09:00–09:30. Suất 09:15 bị loại, 09:30 có thể chọn. Bỏ lựa chọn không giữ máy.

**Đối chiếu** · [Nhận máy](../specs/06-api-specification.md#nhan-may) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Ghi lịch trong một giao dịch](20-booking-confirmation.md)
