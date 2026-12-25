# Chuyển thay đổi sang Kafka

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 11](../specs/07-implementation-plan.md#tuan-11) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Luồng từ PostgreSQL đến Kafka và kho gốc có thể phát lại.

**Cần có trước** · [Chuẩn hóa sự kiện](31-event-contract.md)

**Nơi triển khai dự kiến** · `infra/streaming/` · `data-platform/ingestion/`

## Các bước thực hiện

- [ ] Thêm cấu hình chạy riêng Kafka và Debezium. Chỉ đọc bảng hàng đợi đã lưu. Chia luồng theo công ty và đối tượng để giữ thứ tự.
- [ ] Viết tiến trình lưu sự kiện gốc, mốc đã đọc và dấu xử lý trùng. Chỉ xác nhận sau khi ghi bền vững.
- [ ] Dừng và nối lại tại thời điểm đã ghi nhưng chưa xác nhận. So sự kiện duy nhất trong kho với nguồn PostgreSQL.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách dừng bộ chuyển, tạo phiếu rồi chạy lại. Phiếu vẫn tạo được khi hệ thống chuyển tin dừng. Khi phát lại, số phiếu gốc không tăng.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Đếm số chờ bằng Flink](33-queue-stream.md)
