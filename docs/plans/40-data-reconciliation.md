# Đối chiếu hai nguồn bằng Trino

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 14](../specs/07-implementation-plan.md#tuan-14) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng chênh lệch và minh chứng truy ngược nguồn.

**Cần có trước** · [Lên lịch chạy bằng Airflow](39-batch-recovery.md)

**Nơi triển khai dự kiến** · `data-platform/reconciliation/` · `docs/reports/`

## Các bước thực hiện

- [ ] Dùng Trino truy vấn hai nguồn với cùng mốc chốt, múi giờ, công ty và phạm vi. So cả từng khóa lẫn số tổng.
- [ ] Tách trường hợp chỉ có ở một bên, khác nhóm hoặc khác trạng thái. Chặn công bố khi chưa giải thích được chênh lệch.
- [ ] Nối nguồn, tác vụ và bảng báo cáo trong DataHub. Thử lần theo chỉ số sai đến bản ghi đầu vào.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một lô cố ý thiếu khóa. Báo cáo cũ vẫn mở được và hiển thị đúng ngày. Sau khi sửa, hai nguồn khớp tại mốc so sánh.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chạy thử với 100.000 sự kiện gốc](41-baseline-volume.md)
