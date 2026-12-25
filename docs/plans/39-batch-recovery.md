# Lên lịch chạy bằng Airflow

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 14](../specs/07-implementation-plan.md#tuan-14) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Quy trình chạy bù và hướng dẫn khôi phục một ngày.

**Cần có trước** · [Tính người còn thiếu lịch](38-unbooked-report.md)

**Nơi triển khai dự kiến** · `data-platform/orchestration/` · `data-platform/quality/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Viết lịch Airflow nhận ngày chạy, kiểm tra dữ liệu gốc rồi lần lượt xử lý, kiểm tra và công bố.
- [ ] Ghi kết quả vào vùng tạm theo ngày. Chỉ thay phân vùng đích khi đủ khóa và các tổng hợp lệ.
- [ ] Thêm lệnh chạy lại một ngày. Lưu số lần chạy, lỗi và phiên bản được công bố cuối cùng.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách bỏ một ngày trong kho thử rồi chạy bù ngày đó hai lần. Tổng và khóa không đổi, các ngày khác giữ nguyên.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Đối chiếu hai nguồn bằng Trino](40-data-reconciliation.md)
