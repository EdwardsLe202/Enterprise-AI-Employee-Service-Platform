# Chọn một vấn đề có ảnh hưởng lớn

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 28](../specs/07-implementation-plan.md#tuan-28) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Đề xuất thử nghiệm có số liệu trước thay đổi.

**Cần có trước** · [Chạy lại các luồng từ trình duyệt](80-browser-acceptance.md)

**Nơi triển khai dự kiến** · `docs/reports/` · `docs/adr/`

## Các bước thực hiện

- [ ] Gộp lỗi theo tác động, số người gặp, khả năng tái hiện và mức độ nghiêm trọng. Xử lý hết lỗi chặn phát hành trước.
- [ ] Chọn một tình huống đo được trên tập phát triển, ghi số liệu gốc và yếu tố muốn thay đổi.
- [ ] Đặt ngưỡng thành công, mức chi phí, tiêu chí dừng và cách khôi phục. Nếu thiếu thời gian thì ghi lý do hoãn.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách ghi kết quả ban đầu, dữ liệu thử, tiêu chí giữ thay đổi và giới hạn chi phí trước khi sửa.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Thay đổi một yếu tố](82-controlled-improvement.md)
