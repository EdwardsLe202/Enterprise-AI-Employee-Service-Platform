# Chuẩn hóa sự kiện

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 11](../specs/07-implementation-plan.md#tuan-11) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Mẫu sự kiện hợp lệ, mẫu bị loại và kiểm thử giao dịch.

**Cần có trước** · [Ghi lịch trong một giao dịch](20-booking-confirmation.md) · [Kiểm tra kết quả trước khi đóng](29-software-release.md) · [Tạo bộ sinh hoạt động giả](30-event-fixtures.md)

**Nơi triển khai dự kiến** · `services/api/app/events/` · `packages/contracts/` · `tests/contracts/`

## Các bước thực hiện

- [ ] Mở rộng gói hợp đồng đã dùng cho tác vụ lập chỉ mục. Lưu mẫu sự kiện theo phiên bản, kiểm tra cả bên gửi và bên nhận khi thay đổi trường.
- [ ] Định nghĩa cấu trúc chung của `outbox_events` và dữ liệu tối thiểu riêng cho phiếu, đặt lịch, lần thử, phê duyệt, hồ sơ và tài liệu.
- [ ] Tách phiên bản cấu trúc truyền khỏi phiên bản đối tượng. Kiểm tra thứ tự phiên bản theo công ty và đối tượng.
- [ ] Thử mở phiếu, chuyển nhóm, hủy và hết chỗ. Kiểm tra cùng giao dịch không phát hai sự kiện cho cùng một phiên bản.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách gây lỗi trước khi lưu xong. Giao dịch bị hủy không phát sự kiện. Hết suất được lưu thành công vẫn có sự kiện riêng dù chưa có lịch.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Chuyển thay đổi sang Kafka](32-event-delivery.md)
