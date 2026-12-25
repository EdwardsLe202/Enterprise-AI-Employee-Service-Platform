# Kiểm tra kết quả trước khi đóng

[Giai đoạn 3 · Phê duyệt phần mềm](README.md#phe-duyet) · [Tuần 10](../specs/07-implementation-plan.md#tuan-10) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Bản chạy 200 giờ và lịch sử yêu cầu từ lúc gửi đến khi đóng.

**Cần có trước** · [Đóng gói bản 160 giờ](23-local-release.md) · [Xử lý thu hồi giữa lúc cài](28-installation-recovery.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/tickets/` · `services/api/app/modules/software_requests/` · `tests/e2e/` · `docs/reports/`

## Các bước thực hiện

- [ ] Chỉ cho kết thúc khi đã cài hợp lệ, bị từ chối và xác minh chưa cài, hoặc Security đã xác nhận khắc phục.
- [ ] Kiểm tra tin cuối công khai thuộc đúng phiếu, đến sau kết quả. Gửi lý do từ chối cùng kết quả khắc phục khi có.
- [ ] Chạy lại bằng ba tài khoản. Thử đóng sớm, ghi lặp, chuyển nhóm trái phép và giữ nguyên mốc phản hồi. Chỉ bật chức năng sau khi đạt.

Thử `POST /tickets/{ticket_id}/close` với tin thuộc phiếu khác, ghi chú nội bộ và tin công khai hợp lệ. Chỉ chấp nhận tin kết quả cuối đúng phiếu.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** theo ví dụ An gửi 09:10, IT trả lời 09:12 và đóng lúc 09:52. Thời gian đến phản hồi đầu là 2 phút, thời gian xử lý toàn phiếu là 42 phút. Lịch sử vẫn giữ quyết định đã thu hồi và lý do từ chối.

**Đối chiếu** · [Phê duyệt và cài đặt](../specs/06-api-specification.md#phan-mem) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Tạo bộ sinh hoạt động giả](30-event-fixtures.md)
