# Làm hàng chờ của HR và IT

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 6](../specs/07-implementation-plan.md#tuan-6) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Màn hình xử lý của HR và IT cùng lịch sử thay đổi.

**Cần có trước** · [Chống gửi trùng và phục hồi sau mất mạng](16-safe-retries.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/tickets/` · `apps/portal/src/app/(workspace)/support/` · `apps/portal/src/features/tickets/`

## Các bước thực hiện

- [ ] Làm danh sách theo nhóm còn hiệu lực. Nhận phiếu, ghi chú riêng, chuyển nhóm và gỡ phân công cũ khi chuyển.
- [ ] Tách tin của chủ phiếu, ghi chú và phản hồi công khai của người phụ trách. Khóa phiếu trước khi ghi giờ phản hồi đầu.
- [ ] Cho hủy trước phản hồi và đóng sau phản hồi. Khi cần tiếp tục, tạo phiếu mới liên kết phiếu đã kết thúc. Thử hai người nhận cùng lúc.

Tạo phiếu lúc 09:10, thêm ghi chú lúc 09:11 và phản hồi công khai lúc 09:12. Thời gian chờ phải bằng 2 phút, kể cả khi An chưa mở tin.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo [quy trình phiếu](../specs/06-api-specification.md#ho-tro). Ghi chú không tính là phản hồi. Nhóm cũ mất quyền sau khi chuyển. Hủy đồng thời với trả lời chỉ có một thao tác thành công.

**Đối chiếu** · [Phiếu hỗ trợ](../specs/06-api-specification.md#ho-tro) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Làm màn hình cho IT chuẩn bị máy](18-device-inventory.md)
