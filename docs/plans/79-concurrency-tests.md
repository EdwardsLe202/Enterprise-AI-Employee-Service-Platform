# Thử thời điểm và thứ tự bất thường

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 27](../specs/07-implementation-plan.md#tuan-27) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bộ thử cạnh tranh dữ liệu và ca lỗi nhỏ nhất.

**Cần có trước** · [Kiểm tra phân quyền có hệ thống](78-authorization-matrix.md)

**Nơi triển khai dự kiến** · `tests/integration/` · `services/api/tests/`

## Các bước thực hiện

- [ ] Tạo mô hình đơn giản về số suất, máy được giữ và trạng thái phiếu để so với kết quả thật.
- [ ] Sinh chuỗi thao tác bằng Hypothesis và chạy nhiều phiên cùng lúc trên PostgreSQL thử qua Testcontainers. Chèn lỗi ngay trước và sau khi lưu.
- [ ] Thu nhỏ chuỗi gây lỗi, ghi cách tái hiện và biến mỗi trường hợp đã sửa thành phép thử riêng.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** không vượt sức chứa, không có máy giao đồng thời cho hai người, không ghi trùng và không thực hiện thay đổi chưa xác nhận. Với mỗi lỗi, giữ lại trường hợp nhỏ nhất tái hiện được.

**Đối chiếu** · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Chạy lại các luồng từ trình duyệt](80-browser-acceptance.md)
