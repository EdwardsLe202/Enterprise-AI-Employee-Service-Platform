# Tạo kết quả đối chứng theo nhóm

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 15](../specs/07-implementation-plan.md#tuan-15) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Bảng đối chứng P50 và P90 để so với mô hình.

**Cần có trước** · [Chia dữ liệu theo thời gian](43-time-split.md)

**Nơi triển khai dự kiến** · `ml/training/baseline/` · `ml/evaluation/` · `docs/reports/`

## Các bước thực hiện

- [ ] Chọn cách tính phân vị cố định, ghi quy tắc xử lý nhóm ít mẫu và nhóm chưa có lịch sử.
- [ ] Tính trung vị và phân vị 90 trên tập học theo nhóm ban đầu. Không tính lại bằng đáp án tập điều chỉnh.
- [ ] Trên tập điều chỉnh, báo sai số phút, tỷ lệ đúng hạn ước lượng và số lượng theo từng nhóm.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng nhóm nhỏ đã sắp thời gian chờ theo thứ tự. Đối chiếu kết quả với phép tính tay và báo số mẫu từng nhóm.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Nối số chờ từ Flink qua Feast vào Redis](45-online-queue.md)
