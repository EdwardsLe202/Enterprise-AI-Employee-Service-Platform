# Đưa đề xuất lên cổng

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 21](../specs/07-implementation-plan.md#tuan-21) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Màn hình kết quả cả đợt và luồng xác nhận cá nhân.

**Cần có trước** · [Dùng OR-Tools để xét đồng thời](61-optimized-allocation.md) · [IT xác nhận bàn giao](22-device-handover.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/bookings/allocation/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/app/(workspace)/bookings/` · `apps/portal/src/features/bookings/`

## Các bước thực hiện

- [ ] Lưu lần chạy, tham chiếu đầu vào, kết quả từng người và lý do chưa có suất. Cùng đầu vào phải chọn được cả hai thuật toán.
- [ ] Làm trang so sánh cho IT và trang đề xuất cá nhân. Không trả tên người khác trong phản hồi của An.
- [ ] Nối nút xác nhận với API đặt máy hiện có. Kiểm tra lại khung và thiết bị, không tự đổi lịch đã chốt.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách để Bình lấy suất sau khi An xem đề xuất. An phải được báo hết chỗ khi xác nhận. Lúc mới xem đề xuất chưa có máy nào bị giữ.

**Đối chiếu** · [Ràng buộc xếp lịch](../specs/02-prd.md#xep-lich-ca-dot) · [Kiến trúc](../specs/04-system-architecture.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Chuẩn bị bộ câu hỏi độc lập](63-intent-dataset.md)
