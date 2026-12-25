# Kiểm tra hành động ngoài quyền

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 20](../specs/07-implementation-plan.md#tuan-20) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Báo cáo chặn hành động vượt quyền ở tầng công cụ.

**Cần có trước** · [Giới hạn số lần gọi và thời gian](58-agent-limits.md)

**Nơi triển khai dự kiến** · `tests/security/` · `evaluations/agents/` · `packages/ai/src/employee_ai/observability/` · `docs/reports/`

## Các bước thực hiện

- [ ] Tạo bảng ca được phép và bị cấm theo người dùng, tác nhân và công cụ. Bổ sung tình huống mất quyền giữa lượt.
- [ ] Dùng pytest đối chiếu lời gọi dự kiến, lời gọi thực thi và trạng thái dữ liệu trước sau. Ghi lý do từ chối.
- [ ] Kiểm tra Langfuse chỉ giữ dấu vết đã lọc. Chứng minh một câu trả lời nghe hợp lý nhưng sai nguồn vẫn bị phát hiện.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách thử đủ bốn yêu cầu. Không phát sinh thay đổi nghiệp vụ hay lộ nguồn. Lưu bằng chứng công cụ bị chặn trước khi thực thi.

**Đối chiếu** · [Quyền và công cụ](../specs/02-prd.md#quyen-tro-ly) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Làm cách chọn giờ sớm nhất](60-earliest-allocation.md)
