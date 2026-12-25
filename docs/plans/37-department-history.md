# Giữ lịch sử phòng ban

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 13](../specs/07-implementation-plan.md#tuan-13) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng lịch sử phòng ban và phép thử chuyển nhóm qua ngày.

**Cần có trước** · [Tổ chức kho lịch sử](36-historical-storage.md)

**Nơi triển khai dự kiến** · `data-platform/batch/assignments/` · `tests/integration/`

## Các bước thực hiện

- [ ] Lưu khoảng hiệu lực cho từng lần phân công cùng thời điểm hệ thống ghi nhận. Chặn các khoảng chồng nhau.
- [ ] Khi nhận thay đổi trễ, xác định khoảng cần chia lại, giữ các mốc trước và sau thay đổi.
- [ ] Ghép theo công ty, nhân viên và lúc xảy ra sự kiện. So báo cáo trước và sau khi nhận bổ sung.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với An chuyển nhóm ngày 15. Một sự kiện ngày 14 đến vào ngày 16 vẫn tính cho nhóm cũ.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tính người còn thiếu lịch](38-unbooked-report.md)
