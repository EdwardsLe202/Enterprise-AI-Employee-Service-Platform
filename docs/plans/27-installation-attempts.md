# Ghi từng lần IT cài

[Giai đoạn 3 · Phê duyệt phần mềm](README.md#phe-duyet) · [Tuần 10](../specs/07-implementation-plan.md#tuan-10) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Nhật ký từng lần cài và bộ thử thời hạn.

**Cần có trước** · [Tạo hàng chờ của Security](26-security-review.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/software_requests/` · `services/api/app/modules/approvals/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/software-requests/` · `tests/integration/`

## Các bước thực hiện

- [ ] Khi bắt đầu, khóa yêu cầu và đối chiếu lần giao, người cài, hạn và quyết định. Loại yêu cầu có lần đang cài hoặc tạm dừng.
- [ ] Ghi số thứ tự lần thử, thời điểm, kết quả và người thực hiện. Kiểm tra lại điều kiện khi báo xong, không tự chạy lệnh trên máy.
- [ ] Sau lỗi chỉ cho thử lại bằng thao tác mới có lý do. Dùng đồng hồ giả lập để kiểm tra hạn thay vì đợi bảy ngày.

`POST /software-requests/{request_id}/attempts` trả thông tin lần cài. Khi báo xong, IT phải dùng đúng `attempt_id` và quyết định còn hiệu lực.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** ở ba thời điểm trước hạn một giây, đúng hạn và sau hạn một giây. Chỉ thời điểm đầu có thể bắt đầu. Thử lại sau lỗi tạo lần mới, gửi lặp cùng khóa thì không.

**Đối chiếu** · [Phê duyệt và cài đặt](../specs/06-api-specification.md#phan-mem) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Xử lý thu hồi giữa lúc cài](28-installation-recovery.md)
