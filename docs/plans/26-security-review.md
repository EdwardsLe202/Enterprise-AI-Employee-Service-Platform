# Tạo hàng chờ của Security

[Giai đoạn 3 · Phê duyệt phần mềm](README.md#phe-duyet) · [Tuần 9](../specs/07-implementation-plan.md#tuan-9) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Màn hình quyết định, lịch sử các bản và kiểm thử tách quyền.

**Cần có trước** · [Tạo màn hình kiểm tra của Helpdesk](25-helpdesk-review.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/approvals/` · `services/api/app/modules/software_requests/` · `apps/portal/src/app/(workspace)/security/` · `apps/portal/src/features/software-requests/`

## Các bước thực hiện

- [ ] Hiển thị ba trạng thái bằng nhãn chữ riêng cho phiếu, quyết định và cài đặt. Với tài khoản kiêm nhiệm, chỉ bật nút phù hợp với chính yêu cầu đang xem.
- [ ] Tạo hàng chờ Security chỉ có nội dung cần xét. Yêu cầu bổ sung phải có câu hỏi. Bản An gửi lại quay về IT.
- [ ] Ràng buộc quyết định với đúng bản và lần giao. Lưu thời điểm, người duyệt, lý do và hạn. Thu hồi phải dẫn về quyết định gốc.
- [ ] Chặn tự duyệt và hai quyết định cạnh tranh. Kiểm tra An đổi máy sau duyệt và trường hợp IT được phân công lại trùng người duyệt.

Ví dụ duyệt 09:20 ngày 04/01/2027 thì hết hiệu lực đúng 09:20 ngày 11/01/2027. Tính 168 giờ liên tục, gồm cuối tuần.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng tài khoản kiêm hai vai trò. Người gửi và người cài không được tự duyệt. Đổi máy hoặc phiên bản phần mềm làm quyết định trước mất hiệu lực. Sau khi duyệt, màn hình ghi **Đã duyệt, chờ cài**.

**Đối chiếu** · [Phê duyệt và cài đặt](../specs/06-api-specification.md#phan-mem) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Ghi từng lần IT cài](27-installation-attempts.md)
