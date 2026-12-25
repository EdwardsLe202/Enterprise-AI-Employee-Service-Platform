# Diễn tập quay lui khi có tải

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 26](../specs/07-implementation-plan.md#tuan-26) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Video quay lui, báo cáo phục hồi và chi phí cuối.

**Cần có trước** · [Khôi phục mô hình đã chọn](68-model-restore.md) · [Thử phục hồi giữa chừng](71-pipeline-restart.md) · [Tính độ tin cậy và chi phí](74-reliability-cost.md) · [Kiểm tra gói triển khai](76-artifact-verification.md)

**Nơi triển khai dự kiến** · `deploy/` · `tests/load/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Tạo hồ sơ thử có giờ đúng 09:00, một quyền vừa bị thu hồi và một phiếu vừa gửi. Ghi trạng thái chuẩn trước thử.
- [ ] Đưa bản sai giờ vào một phần lưu lượng thử. Từ kiểm tra nội dung, tự dừng mở rộng và quay về gói tương thích.
- [ ] So dữ liệu trước sau, đo thời gian phát hiện và khôi phục. Lưu số lượt bị ảnh hưởng. Kiểm kê và gỡ môi trường thử sau khi lưu bằng chứng.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo [luồng khôi phục](../specs/03-diagram-flow.md). Lịch phải là 09:00, quyền vừa thu hồi vẫn bị chặn và phiếu vừa gửi vẫn còn. Lưu thời gian phục hồi, số lượt ảnh hưởng và chi phí. Gỡ môi trường tính phí sau thử nghiệm.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Kiểm tra phân quyền có hệ thống](78-authorization-matrix.md)
