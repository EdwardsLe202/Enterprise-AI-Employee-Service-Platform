# Tính người còn thiếu lịch

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 13](../specs/07-implementation-plan.md#tuan-13) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Báo cáo người chưa có lịch theo ngày.

**Cần có trước** · [Phát hiện người gặp hết chỗ hai lần](34-capacity-alerts.md) · [Tổ chức kho lịch sử](36-historical-storage.md) · [Giữ lịch sử phòng ban](37-department-history.md)

**Nơi triển khai dự kiến** · `data-platform/batch/bookings/` · `services/api/app/modules/reports/` · `apps/portal/src/features/reports/`

## Các bước thực hiện

- [ ] Tạo danh sách người riêng biệt từng gặp hết chỗ theo từng đợt. Chọn đầu ngày kế tiếp theo múi giờ văn phòng làm mốc loại trừ.
- [ ] Dựng lại lịch gần nhất trước mốc theo thứ tự phiên bản. Loại người đang có lịch hoặc đã nhận máy khỏi danh sách cần hỗ trợ.
- [ ] Trả tổng từng nhóm qua API báo cáo đợt, kèm ngày dữ liệu thực. Thử nhân viên bị từ chối nhiều lần và hủy trước mốc.

Nếu có 5 người từng hết chỗ và 2 người đã có lịch, `GET /reports/batches/{batch_id}/unbooked` trả 3 người còn thiếu lịch.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với 5 người từng hết chỗ và 2 người đã có lịch hợp lệ. Báo cáo còn 3 người. Đặt thành công vào ngày sau không sửa ngược báo cáo ngày trước.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Lên lịch chạy bằng Airflow](39-batch-recovery.md)
