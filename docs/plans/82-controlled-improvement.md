# Thay đổi một yếu tố

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 28](../specs/07-implementation-plan.md#tuan-28) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Quyết định giữ hay bỏ thay đổi kèm số liệu.

**Cần có trước** · [Chọn một vấn đề có ảnh hưởng lớn](81-improvement-priority.md)

**Nơi triển khai dự kiến** · `evaluations/` · `tests/load/` · `docs/reports/`

## Các bước thực hiện

- [ ] Khóa dữ liệu, mô hình, phần cứng và cấu hình không liên quan. Ghi rõ một yếu tố được phép thay đổi.
- [ ] Chạy lại hai bản theo cùng thứ tự mẫu. So từng câu đúng thành sai, sai thành đúng và các trường hợp bị từ chối.
- [ ] Kiểm tra quyền, thời gian, độ đúng và chi phí. Nếu không chạy vòng tối ưu, giữ bản trước và ghi rõ giới hạn.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** so sánh từng câu thay đổi kết quả. Quay về bản trước nếu chất lượng giảm, phát sinh lỗi quyền hoặc vượt chi phí đã chốt.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Khóa phiên bản sẽ đánh giá](83-release-freeze.md)
