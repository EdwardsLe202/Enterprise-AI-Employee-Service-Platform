# Giới hạn số lần gọi và thời gian

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 20](../specs/07-implementation-plan.md#tuan-20) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Kiểm thử giới hạn số lần gọi và thời gian với đồng hồ giả lập.

**Cần có trước** · [Tách tác nhân tra quy định và tác nhân hỗ trợ](57-agent-routing.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/guardrails/` · `packages/ai/src/employee_ai/tools/` · `packages/ai/tests/`

## Các bước thực hiện

- [ ] Tạo bộ đếm theo lượt hỏi, dùng chung giữa hai tác nhân. Tăng nguyên tử trước khi chạy công cụ, tính cả lần thử lại.
- [ ] Ghi thời điểm lần gọi đầu và truyền thời gian còn lại tới các nhánh. Bỏ kết quả về sau hạn.
- [ ] Ghi quyết định chặn và thời gian đã dùng. Thử hai nhánh giành lần gọi cuối và kiểm tra bộ đếm giữa hai phiên.

Hai tác nhân dùng chung 6 lần gọi và 15 giây mỗi lượt. Hết thời gian phải bỏ kết quả muộn, kể cả khi công cụ đã chạy trước hạn.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với 5, 6 và 7 lần gọi, ngay trước và đúng 15 giây. Lần thứ 7 và thao tác chạm hạn phải bị chặn. Hai phiên khác nhau không dùng chung dữ liệu.

**Đối chiếu** · [Quyền và công cụ](../specs/02-prd.md#quyen-tro-ly) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Kiểm tra hành động ngoài quyền](59-agent-permissions.md)
