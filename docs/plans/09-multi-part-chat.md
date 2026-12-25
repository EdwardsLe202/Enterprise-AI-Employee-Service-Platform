# Tách câu hỏi thành từng ý

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 4](../specs/07-implementation-plan.md#tuan-4) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bộ ca hai nguồn với kết quả khi một nguồn gián đoạn.

**Cần có trước** · [Mở thư mời và hiển thị lịch](02-invitation-login.md) · [Trả lời bằng tiếng Việt kèm nguồn](08-grounded-answers.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/rag/generation/` · `apps/portal/src/features/chat/` · `services/api/tests/`

## Các bước thực hiện

- [ ] Dùng lại thẻ nguồn trên trang chat. Kiểm tra cả màn hình hẹp khi lịch hợp lệ nhưng phần quy định không có nguồn.
- [ ] Viết quy tắc nhận ra câu hỏi về giờ, người đón và thủ tục. Đổi “mai” theo ngày tại văn phòng.
- [ ] Gọi API lịch bằng phiên hiện tại và tìm hướng dẫn riêng. Ghép theo từng ý, giữ nguyên số liệu và đường dẫn nguồn.
- [ ] Hiển thị trạng thái trả lời một phần. Thử tắt từng nguồn và hỏi lại trên phiên cũ sau khi HR đổi lịch.

Đặt đồng hồ thử ở tối 03/01/2027 tại Hà Nội. Với “mai”, truy vấn ngày 04/01. Trả `partial: true` khi chỉ xác minh được một phần.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách đổi giờ từ 08:30 sang 09:00 giữa hai lượt hỏi. Khi tắt API lịch, câu trả lời chỉ còn phần hướng dẫn và lời báo chưa kiểm tra được giờ.

**Đối chiếu** · [Hỏi đáp và tài liệu](../specs/06-api-specification.md#hoi-dap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Soạn phiếu khi thiếu thông tin](10-ticket-drafts.md)
