# Làm giao diện chat và trích dẫn

[Nhánh giao diện](../README.md#giao-dien) · [Kiến trúc frontend](../../specs/09-frontend-architecture.md) · [Trả lời bằng tiếng Việt kèm nguồn](../08-grounded-answers.md)

**Cần có trước** · [Hiện menu đúng vai trò và phiên đăng nhập](05-role-based-navigation.md) và [kiểm tra quyền với nguồn](../07-policy-access.md)

**Kết quả** · Trang hỏi đáp hiển thị từng ý, nguồn và hướng xử lý khi thiếu dữ liệu.

**Nơi triển khai** · `apps/portal/src/app/(workspace)/chat/` · `apps/portal/src/features/chat/`

## Việc cần làm

- [ ] Tạo ô nhập, vùng tin nhắn, nút gửi và trạng thái đang trả lời. Hỗ trợ xuống dòng và bộ gõ tiếng Việt, chặn gửi lặp. Giữ lịch sử tạm trong phiên hiện tại.
- [ ] Dựng giao diện bằng phản hồi mẫu theo [hợp đồng `POST /chat/turns`](../../specs/06-api-specification.md#hoi-dap). Nối API thật ở bước hỏi đáp có nguồn. Hiển thị từng phần cùng đúng tiêu đề, phiên bản, mục và liên kết. Dùng dữ liệu giả cho câu nhiều ý trước khi nối bước tách ý.
- [ ] Khi mở nguồn, đọc lại qua API. Gỡ nội dung nếu bị thu hồi. Khi thiếu một nguồn, giữ phần xác minh được. Không tự tạo phiếu hoặc giả lập kết quả đã lưu.

## Điều kiện hoàn thành

- [ ] Hỏi trên điện thoại, thử một câu có hai nguồn, một nguồn đã thu hồi và một lần mất mạng. Người dùng đọc được phần còn đúng và có thể thử lại mà không gửi trùng.
- [ ] Ghi kết quả vào bộ kiểm thử chat. Chỉ bổ sung truyền câu trả lời từng phần sau khi API có hợp đồng tương ứng.

**Tiếp theo** · [Nối trang chat với API trả lời có nguồn](../08-grounded-answers.md)
