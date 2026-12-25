# Tính thời gian thực tế

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 15](../specs/07-implementation-plan.md#tuan-15) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng thời gian đến phản hồi đầu và thống kê phiếu bị loại.

**Cần có trước** · [Làm hàng chờ của HR và IT](17-support-queue.md) · [Đối chiếu hai nguồn bằng Trino](40-data-reconciliation.md)

**Nơi triển khai dự kiến** · `ml/datasets/response_time/` · `ml/tests/`

## Các bước thực hiện

- [ ] Chọn một dòng cho mỗi phiếu tại mốc chốt. Lấy thời điểm mở và phản hồi công khai đầu tiên từ lịch sử.
- [ ] Tính phút chờ, tách phiếu bị hủy, chưa trả lời và có thời gian sai. Giữ nhóm nhận ban đầu kể cả khi chuyển nhóm.
- [ ] Đối chiếu bằng tay các phiếu có ghi chú, tin tự động, phản hồi lặp và phê duyệt kéo dài.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng phiếu DBeaver ở tuần 10. Nhãn phải là 2 phút. Phiếu chưa trả lời không được gán 0 phút.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chia dữ liệu theo thời gian](43-time-split.md)
