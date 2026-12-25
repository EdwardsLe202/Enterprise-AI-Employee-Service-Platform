# Hiển thị số ngày phép

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 5](../specs/07-implementation-plan.md#tuan-5) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Trang số dư phép và ca hỏi đồng thời số ngày, quy định.

**Cần có trước** · [Tách câu hỏi thành từng ý](09-multi-part-chat.md) · [Làm nút kích hoạt cho HR](13-employee-activation.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/leave/` · `apps/portal/src/app/(workspace)/leave/` · `apps/portal/src/features/leave/` · `apps/portal/src/features/chat/`

## Các bước thực hiện

- [ ] Tạo số dư mẫu theo kỳ cho An và Bình, gồm giá trị lẻ, 0 và trường hợp chưa có dữ liệu.
- [ ] Viết API chỉ đọc theo danh tính tài khoản, từ chối phiên mời. Giữ nguyên số thập phân và mốc cập nhật.
- [ ] Nối thẻ số dư và câu hỏi nhiều ý. Khi không xem được số ngày, vẫn trả phần thủ tục có nguồn được phép.

`GET /me/leave-balance` trả kỳ áp dụng, số ngày còn lại và thời gian cập nhật. Dùng một trường hợp còn 4,5 ngày để phát hiện lỗi làm tròn.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với ba tình huống riêng gồm còn 0 ngày, chưa có dữ liệu và chưa kích hoạt. Chỉ trường hợp đầu được hiện số 0. Không tạo đơn nghỉ.

**Đối chiếu** · [Đăng nhập và hồ sơ](../specs/06-api-specification.md#dang-nhap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Cho gửi từ biểu mẫu](15-ticket-submission.md)
