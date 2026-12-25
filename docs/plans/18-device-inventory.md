# Làm màn hình cho IT chuẩn bị máy

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 7](../specs/07-implementation-plan.md#tuan-7) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Trang quản lý đợt, khung giờ và tồn máy.

**Cần có trước** · [Làm màn hình tiếp nhận cho HR](03-hr-onboarding.md) · [Chống gửi trùng và phục hồi sau mất mạng](16-safe-retries.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/inventory/` · `services/api/app/modules/bookings/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/inventory/`

## Các bước thực hiện

- [ ] Tạo đợt theo văn phòng, thêm người và khoảng rảnh. Ghi loại máy cần giao cho từng người.
- [ ] Làm danh sách kho theo tình trạng máy, phân biệt máy đã giữ và đã giao. Không chuyển máy đang giữ sang bảo trì tùy ý.
- [ ] Cho IT mở khung giờ không chồng nhau, giới hạn sức chứa nguyên dương. Chuẩn bị lịch giữ chỗ giả để thử giảm sức chứa.

Dùng hai khung giờ cùng văn phòng, một laptop sẵn sàng và một máy bảo trì. Một máy đã giữ ở khung trước không còn trống ở khung sau.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách giảm sức chứa xuống dưới số đã đặt. Máy chủ phải từ chối. Máy đang bảo trì không xuất hiện trong số máy có thể giao.

**Đối chiếu** · [Nhận máy](../specs/06-api-specification.md#nhan-may) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Cho An chọn giờ](19-available-slots.md)
