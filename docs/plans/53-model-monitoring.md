# Theo dõi chất lượng bằng Evidently

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 18](../specs/07-implementation-plan.md#tuan-18) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Báo cáo theo dõi mô hình và biên bản phục hồi tiến trình nền.

**Cần có trước** · [Đưa tài liệu vào công cụ tìm kiếm](06-policy-indexing.md) · [Ẩn kết quả không hợp lệ](52-prediction-fallback.md)

**Nơi triển khai dự kiến** · `ml/monitoring/` · `services/worker/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Theo dõi bằng Evidently chất lượng đầu vào, tỷ lệ thiếu, dữ liệu thay đổi và lỗi dự báo khi đã có phản hồi thật.
- [ ] Tách cảnh báo lô hỏng khỏi suy giảm qua nhiều kỳ. Ghi quyết định sửa nguồn, giữ bản hiện tại hoặc đánh giá lại.
- [ ] Diễn tập dừng tiến trình lập chỉ mục, nối lại từ vị trí đã lưu và đo thời gian ổn định. Kiểm tra không nhân đôi mục tài liệu.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một lô lỗi và một chuỗi dữ liệu thay đổi kéo dài. Ghi quyết định xử lý từng trường hợp. Sau khi phục hồi, mỗi mục tài liệu chỉ có một kết quả.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tạo ba cách tìm trên cùng kho tài liệu](54-retrieval-comparison.md)
