# Nối FastAPI với KServe

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 18](../specs/07-implementation-plan.md#tuan-18) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Luồng dự báo tách khỏi đường ghi phiếu.

**Cần có trước** · [Chụp đầu vào ngay trước lúc mở phiếu](46-ticket-features.md) · [Chọn mô hình ứng viên](50-model-selection.md)

**Nơi triển khai dự kiến** · `ml/serving/` · `deploy/kserve/` · `services/api/app/modules/predictions/`

## Các bước thực hiện

- [ ] Tạo dịch vụ KServe cho mô hình đã chọn, kiểm tra kiểu dữ liệu và phiên bản đầu vào trước khi tính.
- [ ] Gọi sau khi giao dịch tạo phiếu hoàn tất. Lưu kết quả hợp lệ một lần theo đầu vào và phiên bản mô hình.
- [ ] Cho trang phiếu đọc lại dự báo, ghi rõ phút tính từ lúc gửi. Thử phản hồi thật đến trước khi mô hình trả kết quả.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách tắt KServe. An vẫn có số phiếu và trạng thái, nhưng không có thời gian ước lượng.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Ẩn kết quả không hợp lệ](52-prediction-fallback.md)
