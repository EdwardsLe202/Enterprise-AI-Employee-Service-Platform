# Tạo ba cách tìm trên cùng kho tài liệu

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 19](../specs/07-implementation-plan.md#tuan-19) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng so sánh ba cách tìm trên cùng tập câu hỏi.

**Cần có trước** · [Giới hạn tài liệu được tìm](07-policy-access.md) · [Đo chất lượng bản đầu tiên](11-first-demo.md)

**Nơi triển khai dự kiến** · `packages/ai/src/employee_ai/rag/retrieval/` · `packages/ai/src/employee_ai/rag/reranking/` · `evaluations/rag/`

## Các bước thực hiện

- [ ] Cố định tài liệu và câu hỏi phát triển, đánh dấu đúng phiên bản và mục nguồn cho từng câu.
- [ ] Chạy tìm theo nghĩa, kết hợp từ khóa rồi xếp hạng lại. Dùng cùng điều kiện quyền, ngày và số kết quả trả về.
- [ ] Lưu thứ tự nguồn, thời gian và số lần tìm sai ở mỗi cách. Kiểm tra thêm câu không dấu và nguồn vừa bị thu hồi.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** trên 50 ca phát triển. Ghi tỷ lệ có đúng nguồn trong 5 kết quả đầu và thời gian tìm. Báo cả những câu không có nguồn hợp lệ.

**Đối chiếu** · [Trả lời đúng nguồn](../specs/02-prd.md#hoi-nhieu-y) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [So hai cấu hình mô hình trả lời](55-llm-benchmark.md)
