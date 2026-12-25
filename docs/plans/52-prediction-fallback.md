# Ẩn kết quả không hợp lệ

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 18](../specs/07-implementation-plan.md#tuan-18) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bộ kiểm thử độ mới và giao diện khi không có dự báo.

**Cần có trước** · [Nối FastAPI với KServe](51-prediction-service.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/predictions/` · `apps/portal/src/features/tickets/` · `tests/integration/`

## Các bước thực hiện

- [ ] Tính độ trễ tại thời điểm đọc đầu vào, phân biệt chưa có kết quả, không đủ dữ liệu và dịch vụ lỗi.
- [ ] Từ chối giá trị không hữu hạn, âm hoặc sai thứ tự phân vị. Không trả dữ liệu mô phỏng ra môi trường thật.
- [ ] Kiểm tra lại trạng thái khi mở phiếu và ẩn dự báo ngay khi đã phản hồi, hủy hoặc đóng.

Không dùng dự báo khi độ trễ vượt 60 giây hoặc không biết độ mới. Kiểm tra `0 ≤ P50 ≤ P90` trước khi hiển thị.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với độ trễ 59, 60 và 61 giây. Hai mốc đầu đủ mới. Mốc cuối phải ẩn. Sau khi IT phản hồi, dự báo cũng biến mất.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Theo dõi chất lượng bằng Evidently](53-model-monitoring.md)
