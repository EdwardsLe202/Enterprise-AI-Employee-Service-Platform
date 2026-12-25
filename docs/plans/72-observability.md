# Nối cảnh báo với nhật ký

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 25](../specs/07-implementation-plan.md#tuan-25) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng theo dõi và quy trình tìm nguyên nhân một yêu cầu lỗi.

**Cần có trước** · [Nối số liệu vào giao diện](35-queue-dashboard.md) · [Ẩn kết quả không hợp lệ](52-prediction-fallback.md) · [Đóng gói từng dịch vụ](66-service-packaging.md)

**Nơi triển khai dự kiến** · `infra/observability/` · `packages/ai/src/employee_ai/observability/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Truyền định danh lần gọi từ API đến dịch vụ phụ thuộc qua OpenTelemetry. Tách nhật ký kỹ thuật khỏi nội dung người dùng.
- [ ] Đưa số liệu lên Prometheus và Grafana, nối liên kết sang Jaeger và Loki. Cảnh báo cả lỗi nội dung trên dữ liệu thử.
- [ ] Làm gián đoạn dịch vụ lịch trong môi trường thử. Định vị bước lỗi và rà lại dữ liệu riêng trong các công cụ quan sát.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một lỗi dịch vụ lịch có chủ đích. Từ cảnh báo tìm được bước lỗi mà không cần xem mã đăng nhập hoặc nội dung phiếu.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tạo kịch bản tải bằng Locust](73-service-load.md)
