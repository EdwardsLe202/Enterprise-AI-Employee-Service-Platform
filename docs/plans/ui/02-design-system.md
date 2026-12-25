# Thống nhất màu sắc, chữ và khoảng cách

[Nhánh giao diện](../README.md#giao-dien) · [Kiến trúc frontend](../../specs/09-frontend-architecture.md) · [Khởi tạo nền tảng](../00-project-bootstrap.md)

**Cần có trước** · [Phác thảo hành trình của An](01-ui-ux-design.md)

**Kết quả** · Bảng màu, kiểu chữ và khoảng cách dùng chung cho trang đăng nhập, lịch, phiếu và chat.

**Nơi triển khai** · `apps/portal/src/app/globals.css` · `apps/portal/src/app/layout.tsx`

## Việc cần làm

- [ ] Đặt ngôn ngữ trang là tiếng Việt. Chọn font hiển thị đủ dấu, quy định kiểu tiêu đề, chữ nội dung, nhãn và chú thích.
- [ ] Định nghĩa biến CSS cho nền, chữ, viền, tiêu điểm, thành công, cảnh báo và lỗi. Dùng Tailwind CSS để áp dụng nhất quán. Không gán màu theo từng vai trò.
- [ ] Chọn thang khoảng cách và kích thước nút. Áp dụng ngay vào trang trạng thái của bước khởi tạo và kiểm tra màu chữ trên nền. Nếu có giao diện tối, kiểm tra lại toàn bộ biến.

## Điều kiện hoàn thành

- [ ] Phóng to chữ lên 200%, chuyển qua các nút bằng phím Tab. Không cắt dấu tiếng Việt, mất tiêu điểm hoặc phải đoán trạng thái chỉ bằng màu.
- [ ] Lưu ảnh minh họa các trạng thái sẵn sàng, đang kiểm tra và gián đoạn. Ghi quy ước trong đặc tả giao diện.

**Tiếp theo** · [Làm các thành phần giao diện dùng chung](03-ui-component-library.md)
