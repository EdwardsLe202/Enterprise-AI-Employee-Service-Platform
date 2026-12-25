# Đóng gói từng dịch vụ

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 23](../specs/07-implementation-plan.md#tuan-23) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Gói triển khai có thể dựng lại và bộ phép thử quyền.

**Cần có trước** · [Kiểm tra kết quả trước khi đóng](29-software-release.md) · [Theo dõi chất lượng bằng Evidently](53-model-monitoring.md) · [Đưa đề xuất lên cổng](62-allocation-portal.md) · [Chạy thử toàn bộ luồng hội thoại](65-chat-regression.md)

**Nơi triển khai dự kiến** · `deploy/helm/` · `infra/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Dùng lại cấu hình dựng image từ [khởi tạo dự án](00-project-bootstrap.md). API và worker dùng ngữ cảnh gốc, portal dùng `apps/portal/`. Thử image phát hành khi không gắn thư mục mã hoặc tệp cấu hình từ máy cá nhân.
- [ ] Đóng gói web, API, worker và dịch vụ mô hình riêng. Ghi phiên bản, đường kiểm tra sức khỏe và cấu hình bắt buộc.
- [ ] Tạo cấu hình Helm cho môi trường thử. Cấp tài khoản riêng từng dịch vụ, giới hạn phạm vi và tách bí mật khỏi gói.
- [ ] Khởi động trên cụm sạch với dữ liệu giả. Dùng bí mật giả để kiểm tra tệp, nhật ký và kết quả dựng không làm lộ giá trị.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một lượt được phép và một lượt bị từ chối. Gài giá trị bí mật giả vào cấu hình thử, xác nhận nó không xuất hiện trong kho mã, gói phát hành hay nhật ký.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tự động dựng và gỡ môi trường](67-infrastructure-lifecycle.md)
