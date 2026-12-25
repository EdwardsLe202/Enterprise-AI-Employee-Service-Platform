# Quy tắc làm việc trong toàn bộ repo

## Trước khi sửa tệp

1. Chạy `git status --short --branch`. Giữ nguyên công việc chưa commit của người dùng. Đọc [quy trình đóng góp](CONTRIBUTING.md) và kế hoạch liên quan trong [docs/plans](docs/plans/README.md).
2. Mỗi kế hoạch hoặc tính năng độc lập dùng một nhánh và một pull request (PR) riêng. Nếu đang tiếp tục công việc, dùng lại đúng nhánh của nó. Không gộp nhiều kế hoạch vào một PR.
3. Khi bắt đầu việc mới, cập nhật `main` bằng fast-forward và tạo nhánh theo quy ước trong `CONTRIBUTING.md`. Ví dụ, dùng `plan/00-project-bootstrap`, `plan/ui-01-ui-ux-design` hoặc `feature/employee-profile`. Không mang thay đổi chưa hoàn tất của nhánh khác sang nhánh mới.
4. Không làm việc trực tiếp, commit hay push lên `main`. Nếu chưa thể tách công việc an toàn, báo rõ vướng mắc trước khi sửa.

## Chia commit trong cùng một task

- Giữ các commit của cùng một task trên cùng nhánh và cùng PR. Tách công việc thành các thay đổi nhỏ có thể review độc lập. Không dồn cả task nhiều phần vào một commit.
- Mỗi commit có một mục đích rõ ràng. Đặt mã và kiểm thử trực tiếp liên quan cạnh nhau. Giữ tệp khóa cùng thay đổi phụ thuộc. Tách riêng việc định dạng, tái cấu trúc hoặc sửa lỗi không liên quan.
- Chọn tệp hoặc từng phần bằng `git add -- <đường-dẫn>` hoặc `git add -p`. Trước mỗi commit, kiểm tra nhánh, `git diff --cached` và `git diff --cached --check`. Dùng tiêu đề cụ thể theo mẫu trong [CONTRIBUTING.md](CONTRIBUTING.md#chia-commit).
- Giữ nguyên các commit nhỏ trong thời gian review. Không tự gộp commit hay viết lại lịch sử của nhánh.

## Trước khi bàn giao và merge

- Kiểm tra diff, chạy các phép thử phù hợp và cập nhật tài liệu. Ghi rõ bước chưa chạy hoặc chưa đạt. Không đưa `.env`, bí mật hay dữ liệu nhân viên thật vào Git, nhật ký bàn giao hoặc PR.
- Khi được yêu cầu mở PR, dùng [mẫu của repo](.github/pull_request_template.md), chọn đích `main` và cung cấp kết quả kiểm tra thực tế.
- Dừng ở bước chờ review. Chỉ **Squash and merge** khi CI đã đạt, các yêu cầu sửa đã được xử lý, quy tắc GitHub đã thỏa mãn và người dùng đã duyệt, cho phép merge phiên bản mới nhất. Không tự phê duyệt, bật tự động merge hay bỏ qua quy tắc bảo vệ nhánh.
- Nếu có thay đổi sau khi duyệt, chạy lại kiểm tra liên quan và chờ duyệt lại. Sau khi merge, đồng bộ `main` trước khi tạo nhánh kế tiếp.
