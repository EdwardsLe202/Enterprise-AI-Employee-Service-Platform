# Tách tác nhân tra quy định và tác nhân hỗ trợ

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 20](../specs/07-implementation-plan.md#tuan-20) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Sơ đồ gọi công cụ và phép thử hai nhánh độc lập.

**Cần có trước** · [Hiển thị số ngày phép](14-leave-balance.md) · [Chống gửi trùng và phục hồi sau mất mạng](16-safe-retries.md) · [Chọn cách tìm và trả lời cho bản thử](56-retrieval-selection.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/agents/` · `packages/ai/src/employee_ai/tools/` · `packages/ai/src/employee_ai/guardrails/`

## Các bước thực hiện

- [ ] Tầng API cung cấp các thao tác đọc theo phiên. Gói AI nhận công cụ đã giới hạn quyền. Kiểm tra gói có thể chạy với công cụ giả khi chưa khởi động API.
- [ ] Định nghĩa trạng thái một lượt và tách nhánh tài liệu với nhánh dữ liệu cá nhân. Chọn quy tắc hoặc LangGraph cho từng lượt.
- [ ] Tạo danh sách công cụ cho mỗi tác nhân trong MCP. Lấy người gọi từ phiên. Kiểm tra quyền ngay cả khi tác nhân đề nghị công cụ khác.
- [ ] Ghép kết quả đã xác minh theo từng ý, không để tác nhân tự ghi. Khi một nhánh lỗi chỉ trả phần có căn cứ.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với “Em còn mấy ngày phép và xin nghỉ thế nào?”. Một nhánh đọc số dư, nhánh kia mở nguồn. Phiên mời chỉ nhận phần quy định được phép.

**Đối chiếu** · [Quyền và công cụ](../specs/02-prd.md#quyen-tro-ly) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Giới hạn số lần gọi và thời gian](58-agent-limits.md)
