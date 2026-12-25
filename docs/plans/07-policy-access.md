# Giới hạn tài liệu được tìm

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 3](../specs/07-implementation-plan.md#tuan-3) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bộ kiểm thử thu hồi quyền giữa hai lượt đọc.

**Cần có trước** · [Đưa tài liệu vào công cụ tìm kiếm](06-policy-indexing.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/documents/` · `packages/ai/src/employee_ai/rag/retrieval/` · `tests/security/`

## Các bước thực hiện

- [ ] Giữ logic cấp quyền trong module tài liệu của API. Thư viện AI nhận bộ lọc và trả các mục ứng viên để API kiểm tra lại, không tự truy vấn hồ sơ người dùng.
- [ ] Tạo một hàm xác định tập phiên bản hợp lệ theo người đọc và ngày hỏi. Dùng lại ở danh sách tài liệu và tìm kiếm.
- [ ] Gắn điều kiện lọc vào truy vấn Qdrant. Kiểm tra lại từng kết quả với PostgreSQL trước khi dùng, loại cả tiêu đề ngoài quyền.
- [ ] Mở trích dẫn qua API đọc mục, không gửi đường dẫn kho tệp. Thử đổi quyền sau khi tìm nhưng trước khi mở nguồn.

Thử đúng ngày bắt đầu, sát ngày kết thúc và đúng ngày kết thúc hiệu lực. Đường `GET /document-sections/{section_id}` luôn kiểm tra cả quyết định thu hồi hiện tại.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách thu hồi hướng dẫn khi Qdrant vẫn giữ bản cũ. Hỏi lại và mở liên kết cũ đều không thấy nội dung đã thu hồi.

**Đối chiếu** · [Hỏi đáp và tài liệu](../specs/06-api-specification.md#hoi-dap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Dựng giao diện chat với phản hồi mẫu](ui/06-chat-interface.md) rồi [nối API trả lời có nguồn](08-grounded-answers.md)
