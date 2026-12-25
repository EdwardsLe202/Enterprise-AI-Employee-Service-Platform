# Chuẩn bị bộ câu hỏi độc lập

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 22](../specs/07-implementation-plan.md#tuan-22) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bộ câu có nguồn và biên bản quyết định có huấn luyện hay không.

**Cần có trước** · [Tách câu hỏi thành từng ý](09-multi-part-chat.md) · [Đo chất lượng bản đầu tiên](11-first-demo.md)

**Nơi triển khai dự kiến** · `ml/datasets/intents/` · `ml/tests/`

## Các bước thực hiện

- [ ] Ghi nhãn theo từng ý, lưu nguồn, câu gốc và biến thể. Tách khỏi bộ đánh giá hội thoại và ma trận quyền.
- [ ] Kiểm tra câu nhiều ý, nhãn con và trường hợp chưa rõ. Nhờ người đọc tiếng Việt rà lại những câu dễ nhầm.
- [ ] Chia theo nhóm câu gốc, lưu phân bố nhãn. Nếu thiếu dữ liệu, ghi số thực có và chuyển sang kiểm tra quy tắc.

Mục tiêu 1.200 câu gồm 800 câu học, 200 câu chọn ngưỡng và 200 câu kiểm tra. Bộ này độc lập với 100 ca hội thoại.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng câu “Em chưa có email và chưa nhận máy”. Phải có cả ý về tài khoản và thiết bị. Nếu chưa đủ dữ liệu, ghi số thực có và dùng tuần này để kiểm tra quy tắc tách ý.

**Đối chiếu** · [Phân loại nhiều ý](../specs/02-prd.md#phan-loai-cau-hoi) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [So cách phân loại](64-intent-classification.md)
