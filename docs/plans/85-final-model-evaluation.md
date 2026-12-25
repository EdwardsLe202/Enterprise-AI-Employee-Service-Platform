# Đánh giá dự báo và xếp lịch

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 29](../specs/07-implementation-plan.md#tuan-29) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng đánh giá dự báo và hiệu quả xếp lịch.

**Cần có trước** · [Chọn mô hình ứng viên](50-model-selection.md) · [Đưa đề xuất lên cổng](62-allocation-portal.md) · [Khóa phiên bản sẽ đánh giá](83-release-freeze.md)

**Nơi triển khai dự kiến** · `ml/evaluation/` · `services/api/tests/` · `docs/reports/`

## Các bước thực hiện

- [ ] Chạy mô hình đã chọn và đối chứng trên phần cuối theo thời gian, chỉ dùng nhãn đủ điều kiện tại mốc chốt.
- [ ] Trình bày sai số, độ phủ, số bị loại và giới hạn dữ liệu giả. Báo riêng chi phí và thời gian dự báo.
- [ ] Đối chiếu thuật toán xếp lịch với cách cũ khi đủ và thiếu suất. Thử trùng lịch đón riêng với bộ ba người.

Chỉ dùng phần 20% dữ liệu cuối đã khóa. Với bài toán lịch, đối chiếu 2/3 và 3/3 khi đủ suất, tối đa 2/3 khi bỏ suất 11:00.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** báo sai số theo nhóm và tỷ lệ phản hồi trước P90. Với lịch, báo số người có lịch, người còn chờ, phút chờ, thời gian tính và số vi phạm bắt buộc. Chỉ chấp nhận phương án có 0 vi phạm.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [So với cách làm thủ công](86-user-study.md)
