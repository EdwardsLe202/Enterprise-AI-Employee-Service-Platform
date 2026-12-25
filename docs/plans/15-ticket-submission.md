# Cho gửi từ biểu mẫu

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 6](../specs/07-implementation-plan.md#tuan-6) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Biểu mẫu gửi, trang phiếu của tôi và kiểm thử giao dịch.

**Cần có trước** · [Soạn phiếu khi thiếu thông tin](10-ticket-drafts.md) · [Làm nút kích hoạt cho HR](13-employee-activation.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/tickets/` · `apps/portal/src/app/(workspace)/tickets/` · `apps/portal/src/features/tickets/`

## Các bước thực hiện

- [ ] Dùng chức năng phiếu trong `apps/portal/src/features/tickets/` cho cả phần soạn và màn hình xác nhận. Mở hành động gửi ở mốc này, tắt khi phiên không còn hiệu lực.
- [ ] Tạo nhóm theo văn phòng, thành viên có hiệu lực, phiếu, tin và lịch sử. Ánh xạ lại lựa chọn trong bản nháp sang nhóm thật.
- [ ] Kiểm tra nội dung và quyền khi xác nhận. Lưu nhóm ban đầu, nhóm hiện tại, câu hỏi, phiên bản đầu và sự kiện cùng giao dịch.
- [ ] Nối danh sách và trang chi tiết của chủ phiếu. Cho nhập trực tiếp khi chat tắt. Cả phiên mời hợp lệ lẫn tài khoản đều gửi được phiếu thường.

`POST /tickets` tạo phiếu ở trạng thái `WAITING` với `first_response_at` trống. Lấy phiếu từ `GET /me/tickets` để kiểm tra sau khi tải lại trang.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách tắt mô hình. An vẫn tự điền biểu mẫu, gửi phiếu và tìm lại trong **Phiếu của tôi**.

**Đối chiếu** · [Phiếu hỗ trợ](../specs/06-api-specification.md#ho-tro) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Chống gửi trùng và phục hồi sau mất mạng](16-safe-retries.md)
