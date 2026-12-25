# Đếm số chờ bằng Flink

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 12](../specs/07-implementation-plan.md#tuan-12) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Luồng số chờ từng nhóm và kiểm thử thứ tự sự kiện.

**Cần có trước** · [Chuyển thay đổi sang Kafka](32-event-delivery.md)

**Nơi triển khai dự kiến** · `data-platform/streaming/queues/` · `tests/integration/`

## Các bước thực hiện

- [ ] Trong Flink, lưu nhóm, trạng thái và phiên bản cuối của từng phiếu. Bỏ bản lặp hoặc phiên bản đã cũ.
- [ ] Tính thay đổi số chờ từ trạng thái trước và sau. Khi chuyển nhóm sau phản hồi, không tăng số chờ ở nhóm mới.
- [ ] Gặp khoảng trống phiên bản thì đánh dấu nhóm chưa đủ dữ liệu và đối chiếu lịch sử. Không ép số âm về 0 để che lỗi.

Thử phiên bản đến theo thứ tự 1, 3, 2 rồi lặp lại 3. Tạm báo dữ liệu chưa đầy đủ khi thiếu phiên bản 2.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với IT có 3 phiếu và HR có 2. Mở phiếu IT được 4 và 2. Chuyển sang HR được 3 và 3. Phát lại vẫn 3 và 3. Hủy còn 3 và 2.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Phát hiện người gặp hết chỗ hai lần](34-capacity-alerts.md)
