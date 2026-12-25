# Dùng OR-Tools để xét đồng thời

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 21](../specs/07-implementation-plan.md#tuan-21) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng so OR-Tools với cách chọn giờ sớm nhất.

**Cần có trước** · [Làm cách chọn giờ sớm nhất](60-earliest-allocation.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/bookings/allocation/` · `services/api/tests/`

## Các bước thực hiện

- [ ] Tạo biến chọn người và khung hợp lệ. Ràng buộc một người một suất, đúng văn phòng, không vượt số máy và năng lực IT.
- [ ] Giải lần lượt theo số người, tổng phút chờ và số thay đổi so với đề xuất trước. Ghi giới hạn thời gian.
- [ ] Dùng bộ kiểm tra độc lập loại phương án vi phạm. So hai mức nguồn lực và thử trường hợp hết thời gian tính.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** khi đủ suất phải xếp được 3 người. Bỏ suất 11:00 thì tối đa 2 người. Cả hai cách không được vi phạm điều kiện bắt buộc. Nếu hết giờ tính, ghi rõ chưa chứng minh tối ưu.

**Đối chiếu** · [Ràng buộc xếp lịch](../specs/02-prd.md#xep-lich-ca-dot) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Đưa đề xuất lên cổng](62-allocation-portal.md)
