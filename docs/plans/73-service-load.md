# Tạo kịch bản tải bằng Locust

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 25](../specs/07-implementation-plan.md#tuan-25) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Kịch bản tải và kết quả thô theo từng mức.

**Cần có trước** · [Nối cảnh báo với nhật ký](72-observability.md)

**Nơi triển khai dự kiến** · `tests/load/` · `docs/reports/`

## Các bước thực hiện

- [ ] Tạo người dùng Locust với hồ sơ giả và dữ liệu mong đợi riêng. Tách hành trình web khỏi lượt hỏi cần mô hình.
- [ ] Tăng tải theo từng mức đã chọn, ghi thời gian làm nóng, thời gian giữ tải, tỷ lệ lỗi và số bản sao dịch vụ.
- [ ] Kiểm tra cả người nhận, nội dung và thời hạn thay vì chỉ đọc mã HTTP. Cài ngưỡng dừng nếu cạn tài nguyên.

Dùng ba mức 5, 10, 20 phiên web và ba mức riêng 1, 2, 4 phiên chat đồng thời. Ghi số bản sao dịch vụ do KEDA điều chỉnh.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng bản trả giờ cũ dù HTTP 200. Lượt đó phải được tính là lỗi. Báo số việc mỗi giây và thời gian mà 95% yêu cầu đã hoàn tất.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tính độ tin cậy và chi phí](74-reliability-cost.md)
