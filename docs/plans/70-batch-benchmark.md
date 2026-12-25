# So hai cỡ dữ liệu

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 24](../specs/07-implementation-plan.md#tuan-24) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Báo cáo khả năng xử lý theo quy mô.

**Cần có trước** · [Chuẩn bị bộ một triệu sự kiện](69-large-event-fixtures.md)

**Nơi triển khai dự kiến** · `tests/load/` · `docs/reports/`

## Các bước thực hiện

- [ ] Dùng cùng phiên bản tác vụ, phần cứng và phân vùng ở cả hai cỡ. Ghi lượt làm nóng riêng.
- [ ] Đo thời gian, bộ nhớ, dữ liệu đọc ghi, chi phí và số bản ghi bị loại cho từng lượt. Giữ kết quả cả lượt thất bại.
- [ ] Đối chiếu chất lượng đầu ra trước khi so tốc độ. Nếu chỉ đủ chạy một cỡ, chỉ báo kết quả quan sát được.

Mỗi cỡ thử nên có một lượt làm nóng và ba lượt đo. Nếu chạy ít hơn thì báo số lượt thật, không suy rộng thành số liệu chưa đo.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng số dòng, khóa, tổng theo nhóm và báo cáo cuối ngày. Báo cả thời gian, dung lượng, bộ nhớ, chi phí và lô bị loại.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Thử phục hồi giữa chừng](71-pipeline-restart.md)
