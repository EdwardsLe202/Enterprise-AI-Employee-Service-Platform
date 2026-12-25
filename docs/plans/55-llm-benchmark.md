# So hai cấu hình mô hình trả lời

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 19](../specs/07-implementation-plan.md#tuan-19) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Hai cấu hình llama.cpp và bảng kết quả có thể tái hiện.

**Cần có trước** · [Trả lời bằng tiếng Việt kèm nguồn](08-grounded-answers.md) · [Tạo ba cách tìm trên cùng kho tài liệu](54-retrieval-comparison.md)

**Nơi triển khai dự kiến** · `packages/ai/src/employee_ai/providers/` · `evaluations/rag/` · `docs/reports/`

## Các bước thực hiện

- [ ] Giữ nguyên đoạn trích, câu hỏi, số từ sinh tối đa, thiết bị và mức tải. Ghi rõ một tham số thay đổi giữa hai cấu hình.
- [ ] Đo riêng lượt khởi động lạnh và đã có bộ nhớ đệm. Lưu thời gian đến từ đầu, tổng thời gian, tốc độ và bộ nhớ.
- [ ] So đáp án với số liệu từ API và nguồn chuẩn. Ghi lỗi đổi số, thêm dữ kiện và trả lời khi không có căn cứ.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** xem câu trả lời có giữ đúng ngày, giờ, địa điểm và mục tài liệu. Loại cấu hình làm lộ dữ liệu, kể cả khi chạy nhanh hơn.

**Đối chiếu** · [Trả lời đúng nguồn](../specs/02-prd.md#hoi-nhieu-y) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Chọn cách tìm và trả lời cho bản thử](56-retrieval-selection.md)
