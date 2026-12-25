# Tạo quy trình huấn luyện chạy lại được

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 17](../specs/07-implementation-plan.md#tuan-17) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Quy trình huấn luyện có thể chạy lại và hồ sơ lần chạy.

**Cần có trước** · [Tạo kết quả đối chứng theo nhóm](44-historical-quantiles.md) · [Đối chiếu ít nhất 100 trường hợp](47-feature-audit.md)

**Nơi triển khai dự kiến** · `ml/training/pipelines/` · `ml/features/` · `ml/evaluation/`

## Các bước thực hiện

- [ ] Tách bước đọc dữ liệu, kiểm tra, huấn luyện và đo thành các tác vụ Kubeflow có đầu vào và đầu ra rõ ràng.
- [ ] Ghi trong MLflow phiên bản mã, bộ dữ liệu, trường đầu vào, cấu hình, giá trị ngẫu nhiên và tài nguyên.
- [ ] Chạy lại từ dữ liệu đã khóa. Đối chiếu số mẫu, trường và kết quả với lần chạy đầu trong sai số đã công bố.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách chạy lại cùng dữ liệu và cấu hình. Truy ngược được mô hình đến đúng tập học.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [So hai cấu hình LightGBM với cách tính lịch sử](49-quantile-models.md)
