# Chọn mô hình ứng viên

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 17](../specs/07-implementation-plan.md#tuan-17) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Quyết định chọn mô hình và cách khôi phục.

**Cần có trước** · [So hai cấu hình LightGBM với cách tính lịch sử](49-quantile-models.md)

**Nơi triển khai dự kiến** · `ml/training/registry/` · `docs/reports/`

## Các bước thực hiện

- [ ] Đặt trước ngưỡng chất lượng, độ trễ, chi phí và giới hạn suy giảm cho từng nhóm quan trọng.
- [ ] Chọn phiên bản theo tập điều chỉnh. Ghi lý do nếu tiếp tục dùng cách lịch sử, kèm cấu hình dự phòng.
- [ ] Đăng ký bản được chọn cùng phiên bản đầu vào và cách quay về bản cũ. Không cập nhật bản chạy nếu kiểm tra thất bại.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một bản cố tình kém hơn. Bản đó không được thay mô hình đang dùng.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Nối FastAPI với KServe](51-prediction-service.md)
