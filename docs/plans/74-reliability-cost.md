# Tính độ tin cậy và chi phí

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 25](../specs/07-implementation-plan.md#tuan-25) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Bảng độ tin cậy và chi phí mỗi việc hoàn thành đúng.

**Cần có trước** · [Tạo kịch bản tải bằng Locust](73-service-load.md)

**Nơi triển khai dự kiến** · `tests/load/` · `docs/reports/`

## Các bước thực hiện

- [ ] Gộp lần thử lại theo công việc gốc để tính số việc đúng. Giữ riêng số yêu cầu hợp lệ và lỗi theo từng nguyên nhân.
- [ ] Tính thông lượng, p95, tỷ lệ đúng và chi phí gồm lần thử lại. Ghi rõ thời gian đo và kích thước mẫu.
- [ ] Đối chiếu bằng một tập nhỏ tự tính được, kể cả khi không có việc nào hoàn thành. Đưa ra kết luận phát hành.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo mục tiêu 99,9%, tương ứng tối đa 10 lỗi trên 10.000 lượt. Nếu chạy ít hơn, báo đúng mẫu đã đo. Không có việc nào đạt thì ghi chi phí mỗi việc chưa tính được.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tự động kiểm thử trước phát hành](75-release-tests.md)
