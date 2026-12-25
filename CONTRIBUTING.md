# Quy trình đóng góp

Mỗi [kế hoạch](docs/plans/README.md) hoặc tính năng độc lập đi từ một nhánh riêng đến một pull request (PR) vào `main`. Mã, kiểm thử và tài liệu phục vụ cùng một thay đổi đi chung PR. Không commit hoặc push trực tiếp lên `main`.

## Đặt tên nhánh

Dùng chữ thường, số và dấu gạch nối. Giữ nguyên số và tên tệp kế hoạch, bỏ đuôi `.md`. Với kế hoạch trong `docs/plans/ui/`, thêm `ui-` trước số.

| Phạm vi | Ví dụ |
|---|---|
| Kế hoạch chính | `plan/00-project-bootstrap` |
| Kế hoạch giao diện | `plan/ui-01-ui-ux-design` |
| Tính năng độc lập | `feature/employee-profile` |
| Sửa lỗi | `fix/database-reconnection` |
| Tái cấu trúc | `refactor/api-configuration` |
| Tài liệu | `docs/development-workflow` |
| Sửa lỗi khẩn cấp | `hotfix/login-failure` |

## Bắt đầu công việc

Chạy `git status --short --branch` trước. Nếu đang làm tiếp, quay lại nhánh hiện có. Nếu còn thay đổi của việc khác, giữ chúng trên nhánh tương ứng trước khi chuyển việc.

Khi thư mục làm việc sạch, tạo nhánh mới từ `main` đã đồng bộ. Ví dụ cho [kế hoạch 01](docs/plans/01-employee-data.md) sau khi kế hoạch 00 đã merge.

```sh
git switch main
git pull --ff-only origin main
git switch -c plan/01-employee-data
```

Nếu Git báo lịch sử phân kỳ, kiểm tra các commit cục bộ trước khi tiếp tục. Không dùng force push để đồng bộ `main`.

## Chia commit

Một task có thể cần nhiều commit trên cùng nhánh. Người review cần thấy rõ mỗi commit thay đổi gì và kiểm tra bằng cách nào. Nếu hai phần có thể review hoặc hoàn tác độc lập, tách chúng thành hai commit. Không gộp cả task nhiều phần vào một commit, cũng không cần chia theo số tệp hoặc số dòng.

Đặt tiêu đề theo mẫu `type(scope): mô tả ngắn`. Ví dụ, trong cùng một PR khởi tạo có thể có các commit sau.

- `feat(api): add liveness and database readiness checks` gồm mã và kiểm thử các phản hồi HTTP.
- `feat(portal): show connection status and retry failed checks` gồm trang và kiểu hiển thị các trạng thái.
- `test(smoke): verify HTTP endpoints and Mailpit delivery` gồm phép thử kết nối giữa các dịch vụ.

Giữ tệp khóa cùng thay đổi phụ thuộc. Khi một tệp chứa nhiều thay đổi độc lập, dùng `git add -p` để chọn từng phần. Xem thứ tự commit bằng `git log --oneline --reverse origin/main..HEAD` trước khi mở PR. Khi nhận phản hồi, thêm commit nhỏ cho từng chỉnh sửa để người review dễ đối chiếu.

## Kiểm tra và mở PR

1. Đối chiếu thay đổi với tiêu chí nghiệm thu. Cập nhật tài liệu, kết quả và phần chưa kiểm tra. Chỉ đưa các tệp thuộc phạm vi công việc vào commit.
2. Chạy `git diff --cached --check` và xem `git diff --cached` trước khi commit. Với mã ứng dụng, chạy `make check`. Khi thay đổi kết nối giữa các dịch vụ, chạy thêm `make up` và `make smoke` theo [README](README.md). Kiểm tra liên kết và định dạng khi chỉ sửa tài liệu.
3. Kiểm tra toàn bộ thay đổi bằng `git diff --stat origin/main...HEAD`. Push nhánh làm việc bằng `git push -u origin HEAD`, sau đó mở PR vào `main` theo [mẫu PR](.github/pull_request_template.md).

## Review và merge

[Ruleset của `main`](https://github.com/EdwardsLe202/Enterprise-AI-Employee-Service-Platform/rules/30507408) bắt buộc mở PR và có kết quả đạt từ job `check` của GitHub Actions. Repo hiện dùng quy trình tự review nên GitHub không yêu cầu approval từ tài khoản thứ hai. Chủ dự án tự xem xét và quyết định merge.

- Người review đối chiếu diff, tiêu chí nghiệm thu, kết quả kiểm thử và rủi ro. Sửa theo phản hồi trên cùng nhánh và yêu cầu review lại nếu có commit mới.
- Chỉ merge khi chủ dự án đã duyệt phiên bản mới nhất, các yêu cầu sửa đã được xử lý, job `check` của [workflow Bootstrap](.github/workflows/ci.yml) đã đạt và các điều kiện bảo vệ nhánh đã thỏa mãn.
- Giữ các commit riêng trong suốt quá trình review. Chỉ chọn **Squash and merge** sau khi được duyệt để mỗi PR tạo một commit trên `main`. Sau khi merge, chạy `git switch main` và `git pull --ff-only origin main` trước khi tách nhánh mới.

Khi làm việc với Codex, áp dụng thêm [hướng dẫn dành cho agent](AGENTS.md). Codex phải chờ chủ dự án cho phép merge.
