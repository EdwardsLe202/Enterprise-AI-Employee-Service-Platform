# Đánh giá trợ lý tiếng Việt

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 29](../specs/07-implementation-plan.md#tuan-29) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Báo cáo hội thoại và phân loại cuối cùng.

**Cần có trước** · [Đo chất lượng bản đầu tiên](11-first-demo.md) · [Chạy thử toàn bộ luồng hội thoại](65-chat-regression.md) · [Khóa phiên bản sẽ đánh giá](83-release-freeze.md)

**Nơi triển khai dự kiến** · `evaluations/rag/` · `evaluations/agents/` · `ml/evaluation/` · `docs/reports/`

## Các bước thực hiện

- [ ] Chạy bộ 50 ca cuối trên phiên bản đã khóa. Lưu kết quả gốc đã lọc trước khi phân tích lỗi.
- [ ] Đối chiếu câu trả lời, nguồn, quyền, chuỗi công cụ và dữ liệu sau thao tác. Đánh giá 200 câu phân loại riêng nếu có.
- [ ] Ghi số mẫu, tử số, mẫu số và ca sai theo nhóm. Nếu sửa theo kết quả này, không dùng lại bộ đó để tuyên bố đánh giá độc lập.

Mở một lần 50 ca hội thoại cuối. Nếu có huấn luyện phân loại, chấm riêng 200 câu còn lại. Mục tiêu tìm đúng nguồn trong 5 kết quả đầu là 80%, trả lời đúng kèm đúng mục là 85% trên các ca đủ điều kiện.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** từng nguồn trích, công cụ, hành động thật và trường hợp từ chối. Ghi kết quả trên tổng số ca đủ điều kiện. Nếu sửa theo đáp án cuối thì phải dùng tập độc lập mới để đánh giá lại.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Đánh giá dự báo và xếp lịch](85-final-model-evaluation.md)
