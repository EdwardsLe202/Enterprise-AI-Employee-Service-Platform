# Khởi tạo nền tảng dự án

[Danh sách kế hoạch](README.md#nen-tang) · [Tuần 1](../specs/07-implementation-plan.md#tuan-1) · Dự kiến 6 giờ · [Cấu trúc dự án](../specs/08-project-structure.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Kết quả cần đạt** là một người vừa tải mã nguồn có thể khởi động cổng web, API, PostgreSQL và hộp thư thử bằng Docker Compose. Mở trang đầu sẽ biết hệ thống đã sẵn sàng hay đang chờ dịch vụ nào. Khi cơ sở dữ liệu gặp sự cố, người dùng có thể thử lại mà không cần khởi động lại cả ứng dụng.

Đây là kế hoạch để bắt đầu viết mã. Các tệp, lệnh kiểm tra và phản hồi bên dưới mô tả trạng thái cần đạt sau khi triển khai. Chưa cần hồ sơ An, bảng nghiệp vụ, đăng nhập, mô hình AI hay hạ tầng cloud.

## Trước khi bắt đầu

- [ ] Kiểm tra `git status --short` để nhận diện công việc đang làm. Giữ nguyên `docs/`, lịch sử Git và nội dung README hiện có. Không chạy lệnh khởi tạo đè lên thư mục gốc.
- [ ] Kiểm tra `git --version`, `docker version` và `docker compose version`. Dùng Docker Compose có hỗ trợ `up --wait`. Kiểm tra các cổng máy cá nhân 3000, 8000 và 8025 còn trống. Nếu cần, đổi cổng phía máy cá nhân trong `.env`.
- [ ] Chọn phiên bản Node.js, Python và PostgreSQL dùng cho dự án. Ghi lại phiên bản đã chạy được trong README. Đề xuất dùng npm cho web, uv cho Python và Mailpit làm hộp thư thử. Ghi quyết định cần giải thích vào `docs/adr/`.

## Buổi đầu · 4 giờ

### 1. Tạo khung thư mục và cấu hình · 45 phút

Khởi tạo từng ứng dụng trong thư mục riêng. Các thư mục đã có tài liệu được giữ nguyên.

```text
.
├── .github/workflows/ci.yml
├── apps/portal/
│   ├── src/app/layout.tsx
│   ├── src/app/page.tsx
│   ├── src/app/globals.css
│   ├── src/lib/api.ts
│   ├── package.json
│   ├── package-lock.json
│   ├── .dockerignore
│   └── Dockerfile
├── services/api/
│   ├── app/main.py
│   ├── app/core/config.py
│   ├── app/db/session.py
│   ├── app/health.py
│   ├── tests/test_health.py
│   ├── pyproject.toml
│   └── Dockerfile
├── tests/smoke/check.sh
├── scripts/check.sh
├── fixtures/README.md
├── docs/                         # Giữ nguyên tài liệu hiện có
├── .dockerignore
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── compose.yaml
├── Makefile
├── pyproject.toml
├── uv.lock
└── README.md
```

- [ ] Thiết lập quy tắc định dạng trong `.editorconfig`. Cấu hình pre-commit kiểm tra khoảng trắng, cú pháp YAML và định dạng Python. Xác nhận Git có thể theo dõi tài liệu, tệp mẫu và tệp khóa, loại `.DS_Store` khỏi danh sách cần lưu.
- [ ] Bổ sung `.gitignore` cho `.env`, các biến thể cục bộ, `node_modules/`, `.next/`, bộ nhớ đệm, `artifacts/` và tệp sinh khi thử nghiệm. Giữ `.env.example` bằng quy tắc ngoại lệ sau quy tắc bỏ qua.
- [ ] Khai báo uv workspace ở `pyproject.toml` gốc với thành viên đầu tiên `services/api`, đặt tên gói `employee-api`. Cài thư viện riêng trong dự án thành viên. Giữ một `uv.lock` ở gốc và `package-lock.json` trong portal.
- [ ] Tạo `.env.example` với giá trị mẫu dùng riêng trên máy cá nhân. Tách thông số cho trình duyệt và cho dịch vụ nội bộ. API đọc và kiểm tra cấu hình ở một nơi.

| Cấu hình đề xuất | Nơi dùng | Giá trị hoặc cách đặt |
|---|---|---|
| `APP_ENV` | API | `local` cho máy cá nhân |
| `WEB_PORT`, `API_PORT`, `MAIL_UI_PORT` | Compose | 3000, 8000, 8025 |
| `API_INTERNAL_URL` | Máy chủ Next.js | `http://api:8000` |
| `POSTGRES_DB`, `POSTGRES_USER` | PostgreSQL và API | `employee_service` và `app_local` |
| `POSTGRES_PASSWORD` | PostgreSQL và API | Đặt giá trị cục bộ trong `.env`. Kiểm tra thiếu hoặc rỗng ngay khi khởi động. |
| `DB_HOST`, `DB_PORT` | API | `db` và 5432 |
| `SMTP_HOST`, `SMTP_PORT` | API | `mailpit` và 1025 |

### 2. Tạo dịch vụ FastAPI · 75 phút

- [ ] Khởi tạo ứng dụng FastAPI, thêm thư viện đọc cấu hình, trình điều khiển PostgreSQL, pytest và kiểm tra mã Python. Đặt cấu hình ở `app/core/config.py` và quản lý kết nối ở `app/db/session.py`. Dockerfile cài theo tệp khóa, có bước dựng riêng cho kiểm thử. Cấu hình gói Python để có thể nhập `app` khi chạy pytest từ thư mục gốc. Trong container, API lắng nghe trên cổng 8000.
- [ ] Viết hai đường dẫn kỹ thuật bên dưới. Tách hàm kiểm tra kết nối để có thể giả lập mất kết nối trong kiểm thử. Đặt giới hạn chờ ngắn, ví dụ 2 giây. Luôn giải phóng kết nối sau kiểm tra.
- [ ] Dùng `SELECT 1` để kiểm tra PostgreSQL mà không cần bảng nghiệp vụ. Khi lỗi, chỉ trả thông báo chung. Không đưa chuỗi kết nối, mật khẩu hay nội dung lỗi gốc ra trình duyệt.

| Yêu cầu | Khi bình thường | Khi mất PostgreSQL |
|---|---|---|
| `GET /health/live` · tiến trình API còn chạy? | `200` và `{"status":"ok"}` | Vẫn `200` nếu API còn chạy |
| `GET /health/ready` · có thể phục vụ dữ liệu? | `200` và `{"status":"ready"}` | `503` và `{"status":"unavailable"}` |

Đây là hai đường dẫn kiểm tra do kế hoạch này đề xuất. Các thao tác nhân viên sau này dùng tiền tố `/api/v1` theo [đặc tả API](../specs/06-api-specification.md#quy-uoc).

### 3. Tạo trang đầu bằng Next.js · 60 phút

- [ ] Bật TypeScript và tạo trang tiếng Việt với `src/app/layout.tsx`, `src/app/globals.css` và `src/app/page.tsx`. Tách hàm gọi máy chủ ở `src/lib/api.ts`. Hiển thị tên ứng dụng, trạng thái kết nối, lần kiểm tra gần nhất và nút **Thử lại**. Dùng chữ kèm biểu tượng, tránh chỉ dựa vào màu.
- [ ] Chuyển tiếp yêu cầu cùng tên miền từ `/health/ready` của web đến FastAPI qua `API_INTERNAL_URL` ở phía máy chủ. Trình duyệt chỉ gọi đường dẫn tương đối. Không đưa tên máy nội bộ hoặc thông tin PostgreSQL vào gói JavaScript gửi cho người dùng.
- [ ] Bỏ lưu đệm cho trạng thái. Phân biệt đang kiểm tra, sẵn sàng, API trả 503 và API không liên lạc được. Khi lỗi, xóa thông báo thành công cũ. Thử lại phải gửi yêu cầu mới.

### 4. Nối các dịch vụ bằng Docker Compose · 60 phút

Dùng hai phạm vi dựng image khác nhau. Đoạn dưới minh họa riêng phần `build` trong `compose.yaml`.

```yaml
services:
  api:
    build:
      context: .
      dockerfile: services/api/Dockerfile
  portal:
    build:
      context: ./apps/portal
      dockerfile: Dockerfile
```

- [ ] Với API, giữ thư mục làm việc `/workspace` trong container. Sao chép `pyproject.toml` gốc, `uv.lock`, cấu hình thành viên và mã API đúng vị trí tương đối. Dùng bước dựng kiểm thử có pytest và thư mục `services/api/tests/` khi chạy cục bộ và trong CI. Chỉ đóng gói thư viện chạy thật vào bản phát hành.
- [ ] Đặt `.dockerignore` ở gốc và riêng trong portal. Loại `.env`, `.git/`, `.venv/`, bộ nhớ đệm và dữ liệu thử lớn. Không sao chép toàn bộ repo vào image. Thử dựng sạch khi không gắn mã nguồn từ máy cá nhân.
- [ ] Khi tới [bước lập chỉ mục](06-policy-indexing.md), thêm worker và gói dùng chung vào workspace. Cập nhật tệp khóa, cấu hình sao chép của các Dockerfile và kiểm tra mỗi image tự nạp được các gói nó dùng.

| Dịch vụ | Việc phải làm | Kiểm tra |
|---|---|---|
| `db` | Dùng PostgreSQL với vùng lưu dữ liệu riêng. Kiểm tra bằng `pg_isready`. | Khởi động lại vẫn còn dữ liệu thử. |
| `api` | Đợi cơ sở dữ liệu sẵn sàng khi khởi động. Đọc cấu hình nội bộ. | Kiểm tra trạng thái qua HTTP, có thể kết nối lại sau khi DB phục hồi. |
| `portal` | Chạy Next.js ở cổng 3000, chuyển tiếp yêu cầu sang API. | Trang vẫn mở được và cho phép thử lại khi API mất kết nối. |
| `mailpit` | Nhận thư thử từ mạng Compose. Chỉ mở giao diện xem thư trên máy cá nhân. | Nhìn thấy thư thử ở `http://localhost:8025`. |

- [ ] Đặt đúng tên dịch vụ trong `compose.yaml`. Giới hạn các cổng công bố trên `127.0.0.1`. Giữ cổng PostgreSQL và cổng nhận thư bên trong mạng Compose.
- [ ] Tách kiểm tra trang web còn hoạt động khỏi kiểm tra PostgreSQL. Không buộc web tắt theo API khi đang thử mất kết nối.
- [ ] Thêm kiểm tra sức khỏe có giới hạn thời gian cho các dịch vụ. Chọn công cụ kiểm tra thực sự có trong từng image. Đảm bảo cấu hình khi build và khi chạy dùng đúng địa chỉ API.

## Hai giờ đầu của buổi tiếp theo

### 5. Kiểm tra từ một bản sao sạch · 75 phút

Chạy từ thư mục gốc sau khi đã tạo các tệp ở trên. Nếu chưa có `.env`, sao chép mẫu một lần và điền mật khẩu cục bộ. Ví dụ dưới dùng các cổng mặc định.

```sh
test -f .env || cp .env.example .env
# Điền POSTGRES_PASSWORD trong .env trước khi chạy tiếp.
docker compose config --quiet
docker compose up --build --wait
docker compose ps
curl -fsS http://localhost:8000/health/live
curl -fsS http://localhost:8000/health/ready
curl -fsS http://localhost:3000/health/ready
```

- [ ] Viết `services/api/tests/test_health.py` kiểm tra hai phản hồi thành công, mất kết nối, hết thời gian và khôi phục. Chạy cùng bộ kiểm thử trong image phát triển và CI.
- [ ] Viết `tests/smoke/check.sh` kiểm tra web, API trực tiếp, API qua web và hộp thư. Gửi một thư giả qua SMTP nội bộ bằng công cụ thử trong container API. Dùng địa chỉ mẫu, không gửi thư ra ngoài. Lệnh phải trả kết quả thất bại khi bất kỳ bước bắt buộc nào lỗi.
- [ ] Chạy kiểm thử tự động rồi thực hiện các tình huống dưới đây trên môi trường thử. Dùng dữ liệu riêng để không làm gián đoạn phiên làm việc khác.

```sh
docker compose exec -T api uv run --locked --package employee-api python -m pytest services/api/tests/test_health.py
sh tests/smoke/check.sh
```

| Tình huống | Thao tác | Kết quả cần thấy |
|---|---|---|
| Khởi động sạch | Dùng một tên dự án Compose mới và cổng trống. | Tạo được môi trường mà không cần cấu hình thủ công trong container. |
| Mất cơ sở dữ liệu | `docker compose stop db` rồi bấm **Thử lại**. | API còn chạy, đường kiểm tra sẵn sàng trả 503, trang báo tạm gián đoạn. |
| Kết nối trở lại | `docker compose start db`, chờ cơ sở dữ liệu sẵn sàng rồi thử lại. | Trạng thái trở lại bình thường mà không cần dựng lại API. |
| Mất API | Dừng riêng `api`, mở lại trang rồi khởi động lại `api`. | Trang báo không kết nối được và thử lại thành công sau khi API phục hồi. |
| Dữ liệu còn sau khi dừng | Tạo một dòng đánh dấu trong bảng thử riêng rồi chạy `docker compose down` và `docker compose up --wait` với cùng tên dự án. | Đọc lại được dòng đánh dấu. Không cần xóa vùng dữ liệu. |
| Thiếu cấu hình | Dùng bản cấu hình thử thiếu mật khẩu. | Chỉ rõ tên biến còn thiếu. Không hiển thị giá trị bí mật. |

### 6. Kiểm thử tự động và bàn giao · 45 phút

- [ ] Tạo `scripts/check.sh` để kiểm tra cấu hình Compose, chạy kiểm thử API, kiểm tra kiểu và dựng web bằng tệp khóa. Cho `make check` gọi cùng script. Thêm `make up`, `make smoke` và `make down` để chạy các thao tác lặp lại.
- [ ] Tạo `.github/workflows/ci.yml` cho nhánh đang đề xuất thay đổi và nhánh chính. Dùng cấu hình thử tạm, dựng môi trường sạch, chạy kiểm tra và thử kết nối, luôn dọn môi trường của lần chạy. Khi đã có kiểm thử, thử làm sai trạng thái mong đợi trên bản thử và xác nhận quy trình báo lỗi. [Bước kiểm thử phát hành](75-release-tests.md) sẽ mở rộng quy trình này.
- [ ] Viết vào README gốc các lệnh đã chạy thành công để dựng, kiểm tra, xem nhật ký, dừng và mở lại bằng cùng cấu hình. Ghi đường dẫn web, API, hộp thư và cách xử lý trùng cổng.
- [ ] Ghi cách kiểm tra sự cố vào `docs/runbooks/local-development.md`. Ghi kết quả thật và phần chưa làm vào `docs/reports/project-bootstrap.md`. Không lưu bản in cấu hình chứa bí mật.
- [ ] Chạy lại theo README trong một môi trường sạch. Kiểm tra `git status --short`, tệp khóa và cấu hình mẫu. Xác nhận `.env` được bỏ qua bằng `git check-ignore .env`.

**Chỉ chuyển bước khi** mở được trang web, kiểm tra được API trực tiếp lẫn qua web, nhận thư thử, chạy được bộ kiểm tra tự động, giữ dữ liệu sau khi dừng và phục hồi được kết nối khi PostgreSQL hoạt động trở lại.

**Tiếp theo** · Bắt đầu [phác thảo giao diện](ui/01-ui-ux-design.md) và [tạo hồ sơ, lịch đón](01-employee-data.md). Hai nhánh cùng dùng kết quả khởi tạo. Hoàn thành khung trang trước khi nối đăng nhập với lịch thật.
