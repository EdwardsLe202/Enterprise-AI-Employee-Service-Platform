# Soạn phiếu khi thiếu thông tin

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 4](../specs/07-implementation-plan.md#tuan-4) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Biểu mẫu nháp và kiểm thử không phát sinh phiếu.

**Cần có trước** · [Tách câu hỏi thành từng ý](09-multi-part-chat.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/tickets/` · `apps/portal/src/features/tickets/` · `apps/portal/src/features/chat/`

## Các bước thực hiện

- [ ] Định nghĩa nhóm nhận và loại yêu cầu mẫu theo văn phòng. Gợi ý HR cho giấy tờ, IT cho thiết bị, hỏi lại khi chưa rõ.
- [ ] Chỉ đưa vào bản nháp phần người dùng chọn. Cho sửa nhóm, tiêu đề và nội dung, kiểm tra nội dung không rỗng.
- [ ] Thêm nút bỏ nháp và thông báo chưa gửi. Ở giai đoạn này không bật hành động tạo phiếu.

`POST /ticket-drafts` trả nhóm nhận, loại, tiêu đề và nội dung hoặc câu hỏi cần làm rõ. Không gọi `POST /tickets` ở bước này.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách tạo rồi bỏ nháp. Không có số phiếu, thao tác đặt lịch hay thông báo gửi tới HR.

**Đối chiếu** · [Phiếu hỗ trợ](../specs/06-api-specification.md#ho-tro) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Đo chất lượng bản đầu tiên](11-first-demo.md)
