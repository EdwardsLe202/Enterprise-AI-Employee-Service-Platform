# Đưa tài liệu vào công cụ tìm kiếm

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 3](../specs/07-implementation-plan.md#tuan-3) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Lệnh lập chỉ mục, danh sách mục lỗi và phép thử phục hồi.

**Cần có trước** · [Làm kho hướng dẫn của HR](05-policy-publishing.md)

**Nơi triển khai dự kiến** · `services/worker/` · `packages/contracts/` · `packages/ai/src/employee_ai/rag/indexing/` · `packages/ai/src/employee_ai/rag/chunking/` · `packages/ai/src/employee_ai/rag/embeddings/` · `packages/ai/tests/` · `tests/integration/`

## Các bước thực hiện

- [ ] Thêm `services/worker`, `packages/ai` và `packages/contracts` vào uv workspace. Khai báo phụ thuộc của API và worker, cập nhật `uv.lock` gốc và cả hai Dockerfile. Dựng từ gốc repo, thử khởi động sạch không gắn thư mục mã từ máy cá nhân.
- [ ] Tách tài liệu theo mục, giữ tiêu đề, vị trí trích và bản gốc. Báo lỗi rõ khi không đọc được tệp.
- [ ] Định nghĩa hợp đồng tác vụ trong `packages/contracts/`, gồm công ty, bản tài liệu và mục cần xử lý. Cho worker đọc việc đang chờ từ PostgreSQL, lấy mục đã duyệt, tính vector bằng BGE-M3 rồi lưu vào Qdrant với khóa ổn định theo công ty và mục.
- [ ] Lưu trạng thái từng mục. Khi chạy lại, cập nhật mục cũ thay vì chèn thêm. Bỏ tác vụ cũ nếu nguồn đã thu hồi.

Mỗi mục có vị trí nguồn và trạng thái lập chỉ mục. Lấy một mục thuộc bản 2 của hướng dẫn nhận máy để thử cập nhật khi bản 1 vẫn còn trong hàng đợi.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách dừng giữa lần nhập rồi chạy lại. Mỗi mục xuất hiện đúng một lần và mở được đúng bản gốc.

**Đối chiếu** · [Hỏi đáp và tài liệu](../specs/06-api-specification.md#hoi-dap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Giới hạn tài liệu được tìm](07-policy-access.md)
