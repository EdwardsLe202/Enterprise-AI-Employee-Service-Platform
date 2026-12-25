# Khôi phục mô hình đã chọn

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 23](../specs/07-implementation-plan.md#tuan-23) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Biên bản khôi phục mô hình trên môi trường đã kiểm chứng.

**Cần có trước** · [Chọn mô hình ứng viên](50-model-selection.md) · [Tự động dựng và gỡ môi trường](67-infrastructure-lifecycle.md)

**Nơi triển khai dự kiến** · `ml/serving/` · `deploy/kserve/` · `tests/integration/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Đóng gói phiên bản mô hình đi kèm cấu trúc trường, cấu hình và mẫu đầu vào có đáp án.
- [ ] Nạp lại trong môi trường sạch từ kho đã chọn, kiểm tra phiên bản trước khi phục vụ. Tách kết quả GCS khỏi thử cục bộ.
- [ ] So phản hồi mẫu với bản gốc, thử thiếu tệp, ghi thời gian phục hồi và chi phí. Kiểm kê tài nguyên còn dùng.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cùng đầu vào trước và sau khôi phục. So kết quả, thời gian và chi phí. Gỡ tài nguyên không dùng và kiểm kê phần còn lại.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chuẩn bị bộ một triệu sự kiện](69-large-event-fixtures.md)
