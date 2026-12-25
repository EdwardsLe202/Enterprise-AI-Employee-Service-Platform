# Đo chất lượng bản đầu tiên

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 4](../specs/07-implementation-plan.md#tuan-4) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Video mốc đầu và bảng đánh giá trên 50 ca phát triển.

**Cần có trước** · [Làm trang của quản lý trực tiếp](04-manager-tasks.md) · [Soạn phiếu khi thiếu thông tin](10-ticket-drafts.md)

**Nơi triển khai dự kiến** · `evaluations/datasets/` · `evaluations/rag/` · `tests/e2e/` · `docs/reports/`

## Các bước thực hiện

- [ ] Tách kiểm thử giao diện ở `tests/e2e/` khỏi phép đo tìm nguồn ở `evaluations/rag/`. Ghi rõ phiên bản dữ liệu mẫu, lưu đầu ra thô ngoài Git và chỉ đưa phần tổng hợp vào báo cáo.
- [ ] Viết đáp án, nguồn, hành động cho từng ca. Mỗi tập gồm 15 ca quy định, 10 ngày đầu, 10 quyền, 8 thiếu nguồn và 7 thao tác.
- [ ] Tách dữ liệu phát triển khỏi bộ cuối trước khi so hai chỉ dẫn. Chỉ đọc kết quả trên tập phát triển.
- [ ] Quay một lượt hỏi sau khi đổi giờ và thu hồi nguồn. Ghi lại câu sai, nội dung cần sửa và lệnh chạy lại.

Chuẩn bị 100 ca hội thoại. Mỗi tập 50 ca gồm 15 quy định, 10 ngày đầu, 10 sai quyền, 8 thiếu nguồn và 7 thao tác.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách dựng lại từ dữ liệu mẫu. Quay liền mạch từ thư mời đến câu trả lời có hai nguồn và bản nháp. Giữ kín bộ kiểm tra cuối đến tuần 29.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Nối đăng nhập công ty](12-company-login.md)
