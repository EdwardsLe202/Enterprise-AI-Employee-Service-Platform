# Trả lời bằng tiếng Việt kèm nguồn

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 3](../specs/07-implementation-plan.md#tuan-3) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Trang hỏi đáp tiếng Việt và ví dụ câu trả lời có thể mở đúng mục.

**Cần có trước** · [Giới hạn tài liệu được tìm](07-policy-access.md) · [Giao diện chat](ui/06-chat-interface.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/rag/generation/` · `packages/ai/src/employee_ai/rag/citations/` · `packages/ai/src/employee_ai/providers/` · `apps/portal/src/app/(workspace)/chat/` · `apps/portal/src/features/chat/`

## Các bước thực hiện

- [ ] Làm theo [kế hoạch giao diện chat](ui/06-chat-interface.md). Thay phản hồi mẫu bằng `POST /chat/turns` và hiển thị từng phần từ API, thử bằng bàn phím và trên điện thoại trước khi nối mô hình.
- [ ] Chuẩn bị câu hỏi có đáp án, thiếu nguồn và nguồn mâu thuẫn. Chỉ đưa đoạn đã kiểm tra vào mô hình.
- [ ] Tách lời diễn giải khỏi dữ liệu trích dẫn. Nối nguồn bằng mã mục có trong kết quả tìm, loại nguồn mô hình tự thêm.
- [ ] Hiển thị từng phần câu trả lời với nút mở nguồn. Xử lý khi mô hình chậm, không phản hồi hoặc nguồn vừa mất hiệu lực.

`POST /chat/turns` trả danh sách `parts`. Mỗi ý có lời trả lời và nguồn riêng. Thiếu căn cứ thì để trống nguồn, không tự tạo liên kết.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với câu “Chưa có email công ty thì em nhận máy ở đâu?”. Khi hai nguồn mâu thuẫn, trợ lý nói rõ phần chưa xác minh và gợi ý hỏi HR.

**Đối chiếu** · [Hỏi đáp và tài liệu](../specs/06-api-specification.md#hoi-dap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tách câu hỏi thành từng ý](09-multi-part-chat.md)
