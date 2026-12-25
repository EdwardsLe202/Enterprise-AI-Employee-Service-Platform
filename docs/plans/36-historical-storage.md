# Tổ chức kho lịch sử

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 13](../specs/07-implementation-plan.md#tuan-13) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Ba lớp dữ liệu và báo cáo chất lượng lô.

**Cần có trước** · [Chuyển thay đổi sang Kafka](32-event-delivery.md)

**Nơi triển khai dự kiến** · `data-platform/batch/` · `data-platform/lakehouse/` · `data-platform/quality/` · `infra/lakehouse/`

## Các bước thực hiện

- [ ] Đặt cấu trúc bảng Iceberg và quy tắc phân vùng theo ngày. Giữ dữ liệu nhận ban đầu để chạy lại khi đổi cách xử lý.
- [ ] Viết tác vụ Spark chuẩn hóa thời gian, kiểm tra khóa, loại phát lại và lưu riêng bản ghi sai kèm nguyên nhân.
- [ ] Tổng hợp theo ngày và văn phòng. Kiểm tra số dòng gốc bằng số hợp lệ cộng số bị tách ra và bản lặp.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một lô có tin trùng và thiếu trường bắt buộc. Giải thích được từng dòng bị loại. Không thay bản báo cáo tốt bằng dữ liệu lỗi.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Giữ lịch sử phòng ban](37-department-history.md)
