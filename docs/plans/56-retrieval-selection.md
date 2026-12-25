# Chọn cách tìm và trả lời cho bản thử

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 19](../specs/07-implementation-plan.md#tuan-19) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Báo cáo chọn cách tìm và mô hình trả lời.

**Cần có trước** · [Tạo ba cách tìm trên cùng kho tài liệu](54-retrieval-comparison.md) · [So hai cấu hình mô hình trả lời](55-llm-benchmark.md)

**Nơi triển khai dự kiến** · `packages/ai/src/employee_ai/rag/retrieval/` · `evaluations/rag/` · `docs/reports/`

## Các bước thực hiện

- [ ] Tách ca cần nguồn chuẩn, ca thiếu nguồn và ca bị chặn. Ghi số đạt và tổng số của từng nhóm.
- [ ] Đối chiếu 5 nguồn đầu, nội dung cuối và mục được dẫn. Dùng cùng cách chấm cho mọi phương án.
- [ ] Chọn cấu hình giữ quyền, đạt chất lượng và có chi phí hợp lý. Nếu chưa đạt, ghi điểm yếu và giữ bản đã kiểm tra.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo mục tiêu đề xuất. Trong các ca cần tài liệu có nguồn chuẩn, ít nhất 80% tìm được đúng nguồn trong 5 kết quả đầu và ít nhất 85% trả lời đúng kèm đúng mục. Ghi số đạt trên tổng số đủ điều kiện.

**Đối chiếu** · [Trả lời đúng nguồn](../specs/02-prd.md#hoi-nhieu-y) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tách tác nhân tra quy định và tác nhân hỗ trợ](57-agent-routing.md)
