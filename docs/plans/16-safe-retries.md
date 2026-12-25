# Chống gửi trùng và phục hồi sau mất mạng

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 6](../specs/07-implementation-plan.md#tuan-6) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Hàm chống ghi trùng dùng chung, API tra lại và bài thử đồng thời.

**Cần có trước** · [Cho gửi từ biểu mẫu](15-ticket-submission.md)

**Nơi triển khai dự kiến** · `services/api/app/shared/operations/` · `apps/portal/src/lib/` · `tests/integration/`

## Các bước thực hiện

- [ ] Dùng chung cơ chế khóa theo công ty, người thao tác và hành động. So đích, phiên bản và nội dung đã xác nhận.
- [ ] Tra kết quả cũ sau khi kiểm quyền và trước khi so phiên bản mới. Phân biệt đang xử lý, chưa thấy, đã lưu và dùng sai khóa.
- [ ] Giao diện giữ khóa qua lần thử lại. Mô phỏng mất kết nối ngay sau khi lưu, đổi nội dung và thu hồi quyền trước lúc tra lại.

Tra thao tác bằng `POST /operations/lookup` và khóa cũ. Thử cả khi chưa thấy giao dịch, khi đã hoàn tất và khi quyền xem vừa bị thu hồi.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng hai lần gửi đồng thời, ngắt mạng sau khi máy chủ lưu và dùng lại khóa với nội dung khác. Chỉ có một phiếu. Nội dung khác nhận lỗi xung đột.

**Đối chiếu** · [Quy ước gửi lại](../specs/06-api-specification.md#quy-uoc) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Làm hàng chờ của HR và IT](17-support-queue.md)
