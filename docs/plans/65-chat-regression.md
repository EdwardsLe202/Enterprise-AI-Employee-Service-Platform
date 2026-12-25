# Chạy thử toàn bộ luồng hội thoại

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 22](../specs/07-implementation-plan.md#tuan-22) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Bộ kiểm thử hội thoại trước phát hành.

**Cần có trước** · [Kiểm tra hành động ngoài quyền](59-agent-permissions.md) · [So cách phân loại](64-intent-classification.md)

**Nơi triển khai dự kiến** · `evaluations/agents/` · `evaluations/rag/` · `tests/e2e/` · `docs/reports/`

## Các bước thực hiện

- [ ] Cố định phiên bản chỉ dẫn, nguồn, mô hình và quyền. Chạy cùng bộ phát triển ở hai cách điều phối.
- [ ] So nội dung câu trả lời, nguồn, nhóm xử lý, số công cụ và thay đổi dữ liệu thực tế. Tách lỗi định tuyến khỏi lỗi tìm nguồn.
- [ ] Chèn một nguồn sai vào bộ thử. Lưu ca lỗi nhỏ nhất, điều kiện quay về quy tắc và kết quả sau khi khôi phục.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một câu được gắn sai nhóm và một câu dẫn sai nguồn. Lỗi chọn nhóm không được cấp thêm quyền. Hệ thống đánh giá phải phát hiện trích dẫn sai.

**Đối chiếu** · [Phân loại nhiều ý](../specs/02-prd.md#phan-loai-cau-hoi) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Đóng gói từng dịch vụ](66-service-packaging.md)
