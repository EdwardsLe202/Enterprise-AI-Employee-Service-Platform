# Nối số liệu vào giao diện

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 12](../specs/07-implementation-plan.md#tuan-12) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Trang hàng chờ và gợi ý hỗ trợ cá nhân.

**Cần có trước** · [Đếm số chờ bằng Flink](33-queue-stream.md) · [Phát hiện người gặp hết chỗ hai lần](34-capacity-alerts.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/reports/` · `apps/portal/src/app/(workspace)/reports/` · `apps/portal/src/features/reports/` · `apps/portal/src/features/bookings/`

## Các bước thực hiện

- [ ] Lưu số chờ, mốc đầy đủ và tình trạng đồng bộ từng nhóm. Lấy cả nhóm không có phiếu làm gốc khi đối chiếu.
- [ ] Nối API báo cáo theo quyền với trang HR và IT. Khi số liệu chưa đủ, hiện lời giải thích thay cho con số.
- [ ] Chỉ trả gợi ý đúng người trên trang đặt máy. Nút liên hệ mở bản nháp có thể sửa, chưa gửi yêu cầu.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách bỏ qua một phiên bản rồi gửi tin cũ. Không hiện nhầm số 0 khi chưa biết kết quả. Sau khi đối soát, tổng từng nhóm phải khớp nguồn.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tổ chức kho lịch sử](36-historical-storage.md)
