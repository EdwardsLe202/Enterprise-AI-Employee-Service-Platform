# Thử phục hồi giữa chừng

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 24](../specs/07-implementation-plan.md#tuan-24) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Kịch bản phục hồi đường dữ liệu và bảng so trước sau.

**Cần có trước** · [Lên lịch chạy bằng Airflow](39-batch-recovery.md) · [So hai cỡ dữ liệu](70-batch-benchmark.md)

**Nơi triển khai dự kiến** · `tests/integration/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Lưu kết quả chuẩn của một lần chạy liền mạch. Chọn mốc dừng giữa đọc và công bố trên dữ liệu thử.
- [ ] Dừng một tiến trình, giữ mốc đã xác nhận rồi khởi động lại. Kiểm tra phần dữ liệu phát lại được loại trùng.
- [ ] So khóa, tổng hàng chờ, số người thiếu lịch và các ngày không bị ảnh hưởng. Ghi thời gian bắt kịp.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** số phiếu chờ và người chưa có lịch phải khớp ở cùng thời điểm. Ghi thời gian phục hồi và số sự kiện phải đọc lại.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Nối cảnh báo với nhật ký](72-observability.md)
