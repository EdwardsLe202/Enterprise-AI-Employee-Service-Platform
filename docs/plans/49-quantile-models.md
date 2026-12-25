# So hai cấu hình LightGBM với cách tính lịch sử

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 17](../specs/07-implementation-plan.md#tuan-17) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng so hai cấu hình với phân vị lịch sử.

**Cần có trước** · [Tạo quy trình huấn luyện chạy lại được](48-training-pipeline.md)

**Nơi triển khai dự kiến** · `ml/training/response_time/` · `ml/evaluation/`

## Các bước thực hiện

- [ ] Huấn luyện từng cấu hình LightGBM cho hai phân vị 0,5 và 0,9 trên cùng tập dữ liệu.
- [ ] So sai số tuyệt đối trung bình của P50, pinball loss từng phân vị và tỷ lệ thời gian thực tế không vượt P90.
- [ ] Thử riêng giờ cao điểm, nhóm ít phiếu và trường hợp P90 nhỏ hơn P50. Ghi số dự báo bị ẩn và chi phí.

So ít nhất hai cấu hình LightGBM với phân vị lịch sử. P90 là thời gian mà khoảng 90% phiếu tương tự đã được trả lời nếu mô hình được hiệu chỉnh tốt.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** trên tập điều chỉnh, kể cả một đợt cao điểm. Báo riêng các phiếu bị loại và lý do. Giữ tập cuối chưa mở.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chọn mô hình ứng viên](50-model-selection.md)
