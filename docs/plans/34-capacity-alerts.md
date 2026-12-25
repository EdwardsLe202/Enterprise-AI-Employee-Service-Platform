# Phát hiện người gặp hết chỗ hai lần

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 12](../specs/07-implementation-plan.md#tuan-12) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Luồng phát hiện hết chỗ nhiều lần cùng bộ thời gian mẫu.

**Cần có trước** · [Chuyển thay đổi sang Kafka](32-event-delivery.md)

**Nơi triển khai dự kiến** · `data-platform/streaming/bookings/` · `tests/integration/`

## Các bước thực hiện

- [ ] Dùng thời điểm phát sinh để ghép các lần thất bại trong cùng công ty, nhân viên và văn phòng. Loại lặp theo định danh sự kiện.
- [ ] Đặt hoặc đổi lịch thành công thì xóa chuỗi thất bại. Hủy lịch không được tính là hết chỗ.
- [ ] Phát tín hiệu gợi ý duy nhất cho cùng cặp, giữ tin quá muộn để đối soát. Thử ngay trước, đúng và sau 10 phút.

Hai lần bị từ chối cách nhau đúng 10 phút vẫn đủ điều kiện. Hai lần cách nhau 10 phút 1 giây không đủ.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với lần đầu lúc 09:30, bản phát lại 09:31 và lần mới 09:40. Chỉ lần 09:40 bật gợi ý. Nếu đã đặt thành công lúc 09:35 thì chưa gợi ý. Không tự gửi phiếu.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Nối số liệu vào giao diện](35-queue-dashboard.md)
