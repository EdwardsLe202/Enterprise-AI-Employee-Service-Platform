# Nối số chờ từ Flink qua Feast vào Redis

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 16](../specs/07-implementation-plan.md#tuan-16) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Nguồn số chờ trực tuyến và lịch sử đối chiếu.

**Cần có trước** · [Đếm số chờ bằng Flink](33-queue-stream.md) · [Đối chiếu hai nguồn bằng Trino](40-data-reconciliation.md)

**Nơi triển khai dự kiến** · `ml/features/online/` · `data-platform/streaming/queues/`

## Các bước thực hiện

- [ ] Tạo bảng `queue_snapshots` với số chờ, mốc đã xử lý đủ, giờ sẵn sàng và trạng thái đầy đủ.
- [ ] Khai báo khóa công ty và nhóm trong Feast. Đẩy dữ liệu Flink sang Redis, ngăn cập nhật cũ ghi đè bản mới.
- [ ] So lần đọc trực tuyến với bản PostgreSQL. Mô phỏng hàng không có thay đổi và luồng đã mất kết nối.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng nhóm không có thay đổi suốt một giờ. Dữ liệu vẫn mới nếu hệ thống đã xử lý đủ tới hiện tại.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chụp đầu vào ngay trước lúc mở phiếu](46-ticket-features.md)
