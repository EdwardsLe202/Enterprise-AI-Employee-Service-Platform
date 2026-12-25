# Chạy thử với 100.000 sự kiện gốc

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 14](../specs/07-implementation-plan.md#tuan-14) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Báo cáo tải gốc để so sánh ở tuần 24.

**Cần có trước** · [Tạo bộ sinh hoạt động giả](30-event-fixtures.md) · [Đối chiếu hai nguồn bằng Trino](40-data-reconciliation.md)

**Nơi triển khai dự kiến** · `fixtures/events/` · `tests/load/` · `docs/reports/`

## Các bước thực hiện

- [ ] Sinh bộ cố định 100.000 sự kiện gốc, lưu phân bố và số lượng người, phiếu, lần thử duy nhất.
- [ ] Chạy từ nguồn đến báo cáo, ghi thời gian từng khâu, dung lượng gốc, tệp tạm, bộ nhớ và số lần chạy lại.
- [ ] Đối chiếu đầu ra với bảng kỳ vọng. Xác định tài nguyên còn trống và điều kiện dừng trước khi tăng tải.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách chạy lại trên cùng cấu hình. Chỉ tăng quy mô ở tuần 24 nếu kết quả đúng và đủ tài nguyên để chạy lại ít nhất một lần.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tính thời gian thực tế](42-response-labels.md)
