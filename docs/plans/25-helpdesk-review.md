# Tạo màn hình kiểm tra của Helpdesk

[Giai đoạn 3 · Phê duyệt phần mềm](README.md#phe-duyet) · [Tuần 9](../specs/07-implementation-plan.md#tuan-9) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Trang kiểm tra của IT và bằng chứng chuyển duyệt không giả lập phản hồi.

**Cần có trước** · [Tạo biểu mẫu xin cài DBeaver](24-software-request.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/software_requests/` · `services/api/app/modules/approvals/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/software-requests/`

## Các bước thực hiện

- [ ] Hiển thị lần giao, người giữ, nội dung đã xác nhận và người IT xử lý. Đọc lại dữ liệu khi phiên bản thay đổi.
- [ ] Lọc người xét duyệt theo phạm vi Security, loại chủ phiếu và người cài. Kiểm tra lại phía máy chủ khi gửi.
- [ ] Chuyển sang chờ Security, ghi lịch sử. Tách thao tác trả lời công khai. Chặn chủ phiếu hủy khi đã từng trình duyệt.

Khi gọi `POST /software-requests/{request_id}/submit-review`, kiểm tra phiên bản xử lý, bản nội dung đã xác nhận và người được chọn duyệt.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách chuyển duyệt trước khi trả lời công khai. Phiếu vẫn còn chờ phản hồi. IT không có nút tự duyệt và cũng bị chặn khi gọi thẳng API.

**Đối chiếu** · [Phê duyệt và cài đặt](../specs/06-api-specification.md#phan-mem) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tạo hàng chờ của Security](26-security-review.md)
