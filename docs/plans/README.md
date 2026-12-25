# Kế hoạch triển khai theo giai đoạn

**Bắt đầu với [Khởi tạo nền tảng dự án](00-project-bootstrap.md).** Trong khoảng 6 giờ đầu, mục tiêu là mở được trang web, kiểm tra kết nối với API và PostgreSQL, rồi nhận một thư thử. Sau đó bắt đầu [phác thảo giao diện](ui/01-ui-ux-design.md) và [tạo hồ sơ, lịch đón](01-employee-data.md).

Thư mục này chia [lộ trình 30 tuần](../specs/07-implementation-plan.md) thành **8 giai đoạn, 90 kế hoạch chính và 6 kế hoạch giao diện chi tiết**. Mỗi kế hoạch xử lý một việc có thể kiểm tra riêng. Các số đầu tên tệp chỉ dùng để sắp xếp thứ tự.

[Cấu trúc dự án](../specs/08-project-structure.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md) · [Nhánh giao diện](#giao-dien)

| Giai đoạn | Tuần | Số kế hoạch | Giờ dự kiến | Giờ lũy kế |
|---|---|---:|---:|---:|
| [1. Khởi tạo, đăng nhập và tra cứu](#nen-tang) | 1–4 | 12 | 80 | 80 |
| [2. Tài khoản, phiếu hỗ trợ và nhận máy](#dich-vu) | 5–8 | 12 | 80 | 160 |
| [3. Phê duyệt phần mềm](#phe-duyet) | 9–10 | 6 | 40 | 200 |
| [4. Dữ liệu và báo cáo](#du-lieu) | 11–14 | 12 | 80 | 280 |
| [5. Dự báo phản hồi đầu tiên](#du-bao) | 15–18 | 12 | 80 | 360 |
| [6. Trợ lý AI và xếp lịch cả đợt](#tro-ly) | 19–22 | 12 | 80 | 440 |
| [7. Hạ tầng, thử tải và phục hồi](#van-hanh) | 23–26 | 12 | 80 | 520 |
| [8. Nghiệm thu, đánh giá và bàn giao](#ban-giao) | 27–30 | 12 | 80 | 600 |

Ước tính cho một người làm 20 giờ mỗi tuần. Ba việc của mỗi tuần lần lượt dự kiến 6, 6 và 8 giờ, đã gồm kiểm thử. Hai tuần dự phòng còn lại nằm ngoài 600 giờ. Đường dẫn mã nguồn trong từng file là vị trí đề xuất khi bắt đầu lập trình.

**Theo dõi tiến độ.** Đánh dấu từng việc nhỏ ngay trong file đang làm. Sau khi kiểm thử đạt và lưu minh chứng đã lọc vào `docs/reports/`, đánh dấu ô tương ứng trong [kế hoạch tổng](../specs/07-implementation-plan.md). Chỉ ghi nhận phần thực sự đã chạy. Nếu bỏ một thí nghiệm vì thiếu tài nguyên, ghi lý do, phạm vi thay thế và giới hạn kết quả.

Mỗi file ghi rõ việc cần có trước. Có thể làm các nhánh độc lập khi đủ đầu vào. Chẳng hạn, sau khi có hồ sơ và đăng nhập, HR có thể chuẩn bị hướng dẫn song song với màn hình của quản lý. Thứ tự trong từng hàng dưới đây là lịch đề xuất khi làm một mình.

<a name="giao-dien"></a>

## Giao diện dùng chung · Tuần 1–3

Sáu file này chia nhỏ phần giao diện của giai đoạn đầu. Thời gian làm giao diện đã được phân bổ trong 90 kế hoạch chính. Khi hoàn thành, đánh dấu từng bước trong file UI rồi nghiệm thu chung với màn hình tương ứng. Bắt đầu ngay sau khi trang trạng thái chạy được. Dùng dữ liệu giả để dựng khung trước, sau đó nối API ở từng màn hình. Nếu thời gian thực tế vượt dự kiến, cập nhật ước tính sau tuần đầu.

| Khi nào | Việc cần làm | Điều kiện để tiếp tục |
|---|---|---|
| Tuần 1, sau khởi tạo | [Phác thảo hành trình của An](ui/01-ui-ux-design.md) | Có bố cục đăng nhập, lịch và chat cho điện thoại và máy tính. |
| Tuần 1, trước khi dựng biểu mẫu | [Màu sắc, chữ và khoảng cách](ui/02-design-system.md) | Trang trạng thái hiển thị rõ chữ tiếng Việt, lỗi và tiêu điểm. |
| Tuần 1, trước khi nối phiên | [Thư viện thành phần](ui/03-ui-component-library.md) | Tái sử dụng được ô nhập, nút, thẻ lịch và thông báo lỗi. |
| Tuần 1, trước [đăng nhập](02-invitation-login.md) | [Bố cục và điều hướng](ui/04-application-layout.md) | Trang đăng nhập và vùng làm việc dùng được ở màn hình nhỏ. |
| Tuần 2, trước [trang HR](03-hr-onboarding.md) | [Menu theo vai trò](ui/05-role-based-navigation.md) | Đổi phiên không làm lộ dữ liệu cũ. Truy cập trực tiếp vẫn kiểm quyền. |
| Tuần 3, trước [hỏi đáp có nguồn](08-grounded-answers.md) | [Giao diện chat](ui/06-chat-interface.md) | Mở đúng nguồn theo từng ý, xử lý được lỗi và tài liệu bị thu hồi. |

Các trang phiếu, thiết bị và xét duyệt tiếp tục dùng lại các thành phần chung trong kế hoạch nghiệp vụ tương ứng. Khi triển khai trang mới, kiểm tra đủ trạng thái đang tải, rỗng, lỗi, mất quyền và thao tác bằng bàn phím.

<a name="nen-tang"></a>

## Giai đoạn 1 · Khởi tạo, đăng nhập và tra cứu

[Tuần 1–4](../specs/07-implementation-plan.md#tra-cuu) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 1 | [Khởi tạo nền tảng dự án](00-project-bootstrap.md) | [Tạo hồ sơ và lịch đón](01-employee-data.md) | [Mở thư mời và hiển thị lịch](02-invitation-login.md) |
| 2 | [Làm màn hình tiếp nhận cho HR](03-hr-onboarding.md) | [Làm trang của quản lý trực tiếp](04-manager-tasks.md) | [Làm kho hướng dẫn của HR](05-policy-publishing.md) |
| 3 | [Đưa tài liệu vào công cụ tìm kiếm](06-policy-indexing.md) | [Giới hạn tài liệu được tìm](07-policy-access.md) | [Trả lời bằng tiếng Việt kèm nguồn](08-grounded-answers.md) |
| 4 | [Tách câu hỏi thành từng ý](09-multi-part-chat.md) | [Soạn phiếu khi thiếu thông tin](10-ticket-drafts.md) | [Đo chất lượng bản đầu tiên](11-first-demo.md) |

**Kết quả cuối giai đoạn** · An mở thư mời, xem đúng lịch, hỏi hai ý và mở đúng nguồn. Bản nháp chưa gửi đi.

<a name="dich-vu"></a>

## Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy

[Tuần 5–8](../specs/07-implementation-plan.md#giao-dich) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 5 | [Nối đăng nhập công ty](12-company-login.md) | [Làm nút kích hoạt cho HR](13-employee-activation.md) | [Hiển thị số ngày phép](14-leave-balance.md) |
| 6 | [Cho gửi từ biểu mẫu](15-ticket-submission.md) | [Chống gửi trùng và phục hồi sau mất mạng](16-safe-retries.md) | [Làm hàng chờ của HR và IT](17-support-queue.md) |
| 7 | [Làm màn hình cho IT chuẩn bị máy](18-device-inventory.md) | [Cho An chọn giờ](19-available-slots.md) | [Ghi lịch trong một giao dịch](20-booking-confirmation.md) |
| 8 | [Đổi và hủy lịch](21-booking-changes.md) | [IT xác nhận bàn giao](22-device-handover.md) | [Đóng gói bản 160 giờ](23-local-release.md) |

**Kết quả cuối giai đoạn** · An đổi sang tài khoản công ty, gửi phiếu và nhận máy. Hai người tranh suất cuối chỉ có một lịch.

<a name="phe-duyet"></a>

## Giai đoạn 3 · Phê duyệt phần mềm

[Tuần 9–10](../specs/07-implementation-plan.md#phan-mem) · 6 kế hoạch · 40 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 9 | [Tạo biểu mẫu xin cài DBeaver](24-software-request.md) | [Tạo màn hình kiểm tra của Helpdesk](25-helpdesk-review.md) | [Tạo hàng chờ của Security](26-security-review.md) |
| 10 | [Ghi từng lần IT cài](27-installation-attempts.md) | [Xử lý thu hồi giữa lúc cài](28-installation-recovery.md) | [Kiểm tra kết quả trước khi đóng](29-software-release.md) |

**Kết quả cuối giai đoạn** · IT chỉ được cài sau khi Security duyệt. Khi thu hồi giữa chừng, phiếu được xử lý đến kết quả cuối.

<a name="du-lieu"></a>

## Giai đoạn 4 · Dữ liệu và báo cáo

[Tuần 11–14](../specs/07-implementation-plan.md#du-lieu) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 11 | [Tạo bộ sinh hoạt động giả](30-event-fixtures.md) | [Chuẩn hóa sự kiện](31-event-contract.md) | [Chuyển thay đổi sang Kafka](32-event-delivery.md) |
| 12 | [Đếm số chờ bằng Flink](33-queue-stream.md) | [Phát hiện người gặp hết chỗ hai lần](34-capacity-alerts.md) | [Nối số liệu vào giao diện](35-queue-dashboard.md) |
| 13 | [Tổ chức kho lịch sử](36-historical-storage.md) | [Giữ lịch sử phòng ban](37-department-history.md) | [Tính người còn thiếu lịch](38-unbooked-report.md) |
| 14 | [Lên lịch chạy bằng Airflow](39-batch-recovery.md) | [Đối chiếu hai nguồn bằng Trino](40-data-reconciliation.md) | [Chạy thử với 100.000 sự kiện gốc](41-baseline-volume.md) |

**Kết quả cuối giai đoạn** · Số chờ và số người chưa có lịch khớp dữ liệu gốc kể cả khi tin đến trễ hoặc được gửi lại.

<a name="du-bao"></a>

## Giai đoạn 5 · Dự báo phản hồi đầu tiên

[Tuần 15–18](../specs/07-implementation-plan.md#du-bao) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 15 | [Tính thời gian thực tế](42-response-labels.md) | [Chia dữ liệu theo thời gian](43-time-split.md) | [Tạo kết quả đối chứng theo nhóm](44-historical-quantiles.md) |
| 16 | [Nối số chờ từ Flink qua Feast vào Redis](45-online-queue.md) | [Chụp đầu vào ngay trước lúc mở phiếu](46-ticket-features.md) | [Đối chiếu ít nhất 100 trường hợp](47-feature-audit.md) |
| 17 | [Tạo quy trình huấn luyện chạy lại được](48-training-pipeline.md) | [So hai cấu hình LightGBM với cách tính lịch sử](49-quantile-models.md) | [Chọn mô hình ứng viên](50-model-selection.md) |
| 18 | [Nối FastAPI với KServe](51-prediction-service.md) | [Ẩn kết quả không hợp lệ](52-prediction-fallback.md) | [Theo dõi chất lượng bằng Evidently](53-model-monitoring.md) |

**Kết quả cuối giai đoạn** · So được dự báo với lịch sử. Khi mất mô hình hoặc dữ liệu cũ, người dùng vẫn tạo phiếu bình thường.

<a name="tro-ly"></a>

## Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt

[Tuần 19–22](../specs/07-implementation-plan.md#tro-ly) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 19 | [Tạo ba cách tìm trên cùng kho tài liệu](54-retrieval-comparison.md) | [So hai cấu hình mô hình trả lời](55-llm-benchmark.md) | [Chọn cách tìm và trả lời cho bản thử](56-retrieval-selection.md) |
| 20 | [Tách tác nhân tra quy định và tác nhân hỗ trợ](57-agent-routing.md) | [Giới hạn số lần gọi và thời gian](58-agent-limits.md) | [Kiểm tra hành động ngoài quyền](59-agent-permissions.md) |
| 21 | [Làm cách chọn giờ sớm nhất](60-earliest-allocation.md) | [Dùng OR-Tools để xét đồng thời](61-optimized-allocation.md) | [Đưa đề xuất lên cổng](62-allocation-portal.md) |
| 22 | [Chuẩn bị bộ câu hỏi độc lập](63-intent-dataset.md) | [So cách phân loại](64-intent-classification.md) | [Chạy thử toàn bộ luồng hội thoại](65-chat-regression.md) |

**Kết quả cuối giai đoạn** · Đo đúng nguồn, chặn công cụ ngoài quyền và so sánh hai cách xếp lịch trên cùng dữ liệu.

<a name="van-hanh"></a>

## Giai đoạn 7 · Hạ tầng, thử tải và phục hồi

[Tuần 23–26](../specs/07-implementation-plan.md#van-hanh) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 23 | [Đóng gói từng dịch vụ](66-service-packaging.md) | [Tự động dựng và gỡ môi trường](67-infrastructure-lifecycle.md) | [Khôi phục mô hình đã chọn](68-model-restore.md) |
| 24 | [Chuẩn bị bộ một triệu sự kiện](69-large-event-fixtures.md) | [So hai cỡ dữ liệu](70-batch-benchmark.md) | [Thử phục hồi giữa chừng](71-pipeline-restart.md) |
| 25 | [Nối cảnh báo với nhật ký](72-observability.md) | [Tạo kịch bản tải bằng Locust](73-service-load.md) | [Tính độ tin cậy và chi phí](74-reliability-cost.md) |
| 26 | [Tự động kiểm thử trước phát hành](75-release-tests.md) | [Kiểm tra gói triển khai](76-artifact-verification.md) | [Diễn tập quay lui khi có tải](77-release-rollback.md) |

**Kết quả cuối giai đoạn** · Từ bản triển khai thử, phát hiện câu trả lời sai, tự quay lui và giữ nguyên dữ liệu vừa ghi.

<a name="ban-giao"></a>

## Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao

[Tuần 27–30](../specs/07-implementation-plan.md#ban-giao) · 12 kế hoạch · 80 giờ

| Tuần | Việc đầu tiên | Việc tiếp theo | Việc cuối tuần |
|---|---|---|---|
| 27 | [Kiểm tra phân quyền có hệ thống](78-authorization-matrix.md) | [Thử thời điểm và thứ tự bất thường](79-concurrency-tests.md) | [Chạy lại các luồng từ trình duyệt](80-browser-acceptance.md) |
| 28 | [Chọn một vấn đề có ảnh hưởng lớn](81-improvement-priority.md) | [Thay đổi một yếu tố](82-controlled-improvement.md) | [Khóa phiên bản sẽ đánh giá](83-release-freeze.md) |
| 29 | [Đánh giá trợ lý tiếng Việt](84-final-chat-evaluation.md) | [Đánh giá dự báo và xếp lịch](85-final-model-evaluation.md) | [So với cách làm thủ công](86-user-study.md) |
| 30 | [Viết README bằng các lệnh đã chạy thật](87-reproducible-setup.md) | [Tập hợp minh chứng](88-evidence-index.md) | [Quay video và diễn tập bảo vệ](89-final-handover.md) |

**Kết quả cuối giai đoạn** · Chạy lại từ một bản sao sạch, báo cáo kết quả có bằng chứng và hoàn thành video 10 phút.

<a name="hoan-thanh"></a>

## Khi nào có thể bàn giao?

- [ ] **Sản phẩm chạy được.** Từ một bản sao sạch, người khác mở thư, tra lịch, xem nguồn, đặt máy, gửi phiếu và theo dõi phê duyệt bằng dữ liệu mẫu.
- [ ] **Đúng quyền và không ghi trùng.** Hoàn thành [14 tình huống API](../specs/06-api-specification.md#kiem-thu) và [10 tình huống dữ liệu](../specs/05-database-design.md#kiem-thu). Không còn lỗi đọc sai quyền, ghi khi chưa xác nhận hoặc ghi trùng.
- [ ] **Kết quả đo có thể kiểm tra lại.** Báo cáo ghi rõ mẫu, dữ liệu đầu vào, phiên bản chạy, cách tính, kết quả, chi phí và giới hạn. Đối chiếu [khung chấm điểm đề xuất](../specs/02-prd.md#cham-diem) với yêu cầu chính thức khi có.
- [ ] **Khôi phục được.** Thử mất dịch vụ, phát lại sự kiện và quay lui bản lỗi. Lưu hướng dẫn trong `docs/runbooks/`, các quyết định kỹ thuật quan trọng trong `docs/adr/`.
- [ ] **Bộ bàn giao đầy đủ.** Kiểm tra kho mã, hướng dẫn chạy, sơ đồ, dữ liệu mẫu, kết quả kiểm thử, video và liên kết. Nêu rõ hạng mục chưa chạy. Không coi phần còn thiếu là đã hoàn thành.

Phạm vi bám theo [tổng quan](../specs/01-project-brief.md) và [yêu cầu sản phẩm](../specs/02-prd.md). Các việc như tự cấp quyền Jira hoặc kho mã, tự cài phần mềm lên máy, tính lương và duyệt nghỉ phép nằm ngoài bản này.
