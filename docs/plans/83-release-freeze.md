# Khóa phiên bản sẽ đánh giá

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 28](../specs/07-implementation-plan.md#tuan-28) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Phiên bản dành cho đánh giá độc lập và danh mục tái hiện.

**Cần có trước** · [Diễn tập quay lui khi có tải](77-release-rollback.md) · [Chạy lại các luồng từ trình duyệt](80-browser-acceptance.md) · [Thay đổi một yếu tố](82-controlled-improvement.md)

**Nơi triển khai dự kiến** · `deploy/` · `docs/reports/`

## Các bước thực hiện

- [ ] Tạo danh mục phiên bản ứng dụng, migration, chỉ mục, nguồn, mô hình và dữ liệu có thể tái tạo.
- [ ] Phân biệt bằng chứng đã chạy trên cloud với phần thay đổi cục bộ sau đó. Giữ bộ đánh giá cuối tách khỏi dữ liệu phát triển.
- [ ] Dựng lại từ danh mục đã lưu, kiểm tra cấu hình thiếu và thử các ca mẫu. Khóa tiêu chí chấm trước khi mở tập cuối.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách dựng lại bản đã chọn trong môi trường sạch. Chỉ mở bộ kiểm tra cuối sau khi tái hiện được các kết quả mẫu.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Đánh giá trợ lý tiếng Việt](84-final-chat-evaluation.md)
