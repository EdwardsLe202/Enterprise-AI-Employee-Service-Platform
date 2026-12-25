# Làm kho hướng dẫn của HR

[Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu](README.md#nen-tang) · [Tuần 2](../specs/07-implementation-plan.md#tuan-2) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Kho 20 hướng dẫn và lịch sử duyệt, thu hồi.

**Cần có trước** · [Làm màn hình tiếp nhận cho HR](03-hr-onboarding.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/documents/` · `apps/portal/src/app/(workspace)/hr/documents/` · `apps/portal/src/features/documents/`

## Các bước thực hiện

- [ ] Sau khi HR duyệt hoặc thu hồi một bản, lưu thông tin chờ xử lý cùng giao dịch. Khi chưa có worker, hiển thị rõ tài liệu đang chờ lập chỉ mục.
- [ ] Đặt giới hạn tệp, lưu tệp gốc ngoài thư mục công khai. Tạo hồ sơ tài liệu, phiên bản, mục và nhóm được đọc.
- [ ] Tính dấu nhận diện nội dung. Kiểm tra số bản, ngày hiệu lực và đối tượng đọc trước khi HR duyệt.
- [ ] Làm danh sách các bản, nút thu hồi và hàng đợi cập nhật chỉ mục. Thử cùng tiêu đề nhưng khác công ty.

Tạo đủ 20 tài liệu mẫu. Chọn một hướng dẫn có hai phiên bản, một bản dành riêng cho nhân viên và một bản dành cho cả người có thư mời.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách nhập lại cùng bản hai lần. Chỉ một bản được áp dụng. Tệp khác nội dung nhưng cùng số bản phải bị từ chối. An chỉ thấy tài liệu đã duyệt cho đúng nhóm.

**Đối chiếu** · [Hỏi đáp và tài liệu](../specs/06-api-specification.md#hoi-dap) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Đưa tài liệu vào công cụ tìm kiếm](06-policy-indexing.md)
