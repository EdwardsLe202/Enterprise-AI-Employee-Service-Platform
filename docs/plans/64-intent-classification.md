# So cách phân loại

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 22](../specs/07-implementation-plan.md#tuan-22) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Kết quả chọn cách định tuyến hoặc giới hạn khi thiếu mẫu.

**Cần có trước** · [Chuẩn bị bộ câu hỏi độc lập](63-intent-dataset.md)

**Nơi triển khai dự kiến** · `ml/training/intents/` · `ml/evaluation/` · `docs/reports/`

## Các bước thực hiện

- [ ] Dùng cùng định nghĩa nhãn cho quy tắc, TF-IDF và mô hình ngôn ngữ. Chỉ học từ tập huấn luyện.
- [ ] Chọn ngưỡng trên tập điều chỉnh, thử câu cần hai công cụ và câu phải hỏi lại. Nếu thiếu mẫu, kiểm thử phương án quy tắc.
- [ ] So macro-F1, khả năng tìm đủ từng ý, độ chính xác toàn bộ nhánh, độ trễ và chi phí. Ghi phương án giữ lại.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng điểm macro-F1, tỷ lệ tìm đủ từng ý, tỷ lệ chọn đúng toàn bộ nhóm xử lý, độ trễ và chi phí. Giữ cách đơn giản nếu cách mới chưa cải thiện.

**Đối chiếu** · [Phân loại nhiều ý](../specs/02-prd.md#phan-loai-cau-hoi) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chạy thử toàn bộ luồng hội thoại](65-chat-regression.md)
