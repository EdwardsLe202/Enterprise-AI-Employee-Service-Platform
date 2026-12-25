# Luồng nghiệp vụ · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

Theo An từ lúc mở thư mời đến khi nhận máy và được hỗ trợ. Hai phần cuối giải thích cách làm báo cáo và xử lý khi hệ thống trả sai giờ.

## 1. An vào cổng và gặp ai ngày đầu?

HR cập nhật lịch đón. Chị Hà là quản lý trực tiếp của An nên phụ trách đón An, giới thiệu với nhóm và hướng dẫn công việc trong tuần đầu. Sau khi tài khoản nhân viên được kích hoạt, An phải đăng nhập lại để sử dụng quyền mới.

```mermaid
flowchart TD
    A["HR tạo thư mời cho hồ sơ của An"] --> B["An mở thư và nhập mã dùng một lần"]
    B --> C{"Thư và mã còn hiệu lực?"}
    C -->|Không| D["Chặn truy cập và hướng dẫn liên hệ HR"]
    C -->|Có| E["Mở phiên giới hạn theo hồ sơ mời"]
    E --> F["An xem giờ hẹn, tên quản lý và việc cần làm"]
    F --> K["Chị Hà đón An và giới thiệu với nhóm"]
    K --> L["Chị Hà hướng dẫn công việc tuần đầu"]
    F --> G["HR xác minh hồ sơ và kích hoạt tài khoản"]
    G --> H["Đóng phiên mời và vô hiệu hóa liên kết cũ"]
    H --> I["An đăng nhập bằng tài khoản nhân viên"]
    I --> J["Xem lại lịch, phiếu cũ và số dư phép cá nhân"]
```

**Thử lại sau khi đổi quyền.** Mở liên kết mời trên một trình duyệt khác. Hệ thống phải yêu cầu đăng nhập lại và không trả dữ liệu qua phiên cũ.

## 2. Một câu hỏi có hai nguồn trả lời

“Mai em đến lúc mấy giờ?” cần lịch riêng của An. “Chưa có email thì nhận máy thế nào?” cần quy định đúng văn phòng. Với câu hỏi chỉ có một ý, hệ thống chỉ chạy nhánh liên quan.

```mermaid
flowchart TD
    A["An hỏi giờ đến và cách nhận máy"] --> B{"Phiên còn hợp lệ?"}
    B -->|Không| C["Dừng và yêu cầu xác minh lại"]
    B -->|Có| D["Kiểm tra quyền và nhận diện từng ý"]
    D --> E["Đọc lịch của An qua API"]
    D --> F["Lọc tài liệu theo quyền và ngày áp dụng"]
    E --> G["Giờ từ hồ sơ hoặc báo chưa đọc được"]
    F --> H["Tìm mục phù hợp và kiểm tra lại quyền"]
    H --> I["Diễn giải từ nguồn hợp lệ hoặc báo thiếu căn cứ"]
    G --> J["Ghép từng ý với nguồn tương ứng"]
    I --> J
    J --> K{"Quyền và nguồn vẫn hợp lệ?"}
    K -->|Có| L["Hiện câu trả lời và liên kết nguồn"]
    K -->|Không| M["Loại nội dung bị thu hồi và kiểm tra lại phiên"]
```

An thấy **09:00** theo lịch cá nhân mới nhất. Nếu chưa tìm được hướng dẫn nhận máy áp dụng cho An, trợ lý vẫn trả lời giờ hẹn và đề nghị hỏi HR.

**Câu hỏi có nhiều ý.** “Em chưa có email và chưa nhận máy” cần xử lý cả tài khoản lẫn thiết bị. Nếu chưa rõ An muốn hỏi hay gửi phiếu, trợ lý hỏi lại.

Bản đầu dùng quy tắc tách ý. Bản thử nghiệm so sánh thêm [cách phân loại câu hỏi](02-prd.md#phan-loai-cau-hoi). Hai tác nhân dùng chung hạn mức 6 lần gọi trong 15 giây. Khi hết hạn mức, trợ lý chỉ trả phần đã xác minh. Xem [quyền của từng tác nhân](02-prd.md#quyen-tro-ly).

## 3. Khi nào một suất nhận máy được đặt?

IT khai báo số máy và số lượt bàn giao. Dù An tự chọn giờ hay nhận gợi ý từ phương án xếp cả đợt, lịch chỉ có hiệu lực khi dịch vụ đặt lịch cấp mã hẹn.

```mermaid
flowchart TD
    A["Loại giờ trùng lịch đón hoặc giới thiệu, kiểm tra máy và sức chứa"]
    A --> B["Liệt kê giờ trống cho An"]
    A --> C["OR-Tools đề xuất lịch cho cả đợt"]
    B --> D{"An có suất phù hợp?"}
    C --> D
    D -->|Không| E["Nêu lý do và gợi ý giờ khác hoặc nhờ IT"]
    D -->|Có| F["Hiện ngày, giờ, nơi nhận và loại máy"]
    F --> G{"An xác nhận?"}
    G -->|Không| H["Giữ nguyên lịch"]
    G -->|Có| I["Kiểm tra quyền và mã yêu cầu"]
    I -->|Không hợp lệ| H
    I -->|Đã xử lý| J["Trả kết quả đã lưu"]
    I -->|Yêu cầu mới| K{"Đề xuất còn đúng và còn suất?"}
    K -->|Có| L["Lưu lịch, cập nhật sức chứa và trả mã hẹn"]
    K -->|Không| M["Giữ lịch cũ nếu có"]
    M --> E
```

**Nếu hai người cùng bấm xác nhận**, việc kiểm tra chỗ và ghi lịch diễn ra trong cùng một giao dịch. Khi đổi lịch, chỉ nhả chỗ cũ nếu đặt được chỗ mới. Nếu xác nhận bị từ chối vì hết suất, dịch vụ giữ nguyên lịch và sức chứa, lưu kết quả cùng sự kiện `BOOKING_REJECTED_NO_CAPACITY`. Gửi lại cùng mã không tạo thêm sự kiện. Nếu An chọn nhờ IT, chuyển sang luồng 4.

**Hủy lịch đã đặt.** Trong ví dụ đầu, An gặp chị Hà từ 09:00 đến 09:30. Hệ thống loại suất 09:15–09:45, có thể đề xuất suất 09:30–10:00. [Ví dụ xếp lịch cho ba người](02-prd.md#xep-lich-ca-dot) dùng bộ lịch độc lập.

```mermaid
flowchart TD
    A["An chọn hủy lịch đã đặt"] --> B{"Xác nhận đúng mã hẹn?"}
    B -->|Không| C["Giữ lịch hiện tại"]
    B -->|Có| D["Kiểm tra quyền và mã thao tác"]
    D -->|Ngoài quyền| E["Từ chối"]
    D -->|Đã xử lý| F["Trả lại kết quả đã lưu"]
    D -->|Mới| G{"Lịch còn hiệu lực, chưa đến giờ và chưa giao máy?"}
    G -->|Có| H["Hủy lịch và trả một suất cùng máy đã giữ"]
    G -->|Không| I["Giữ nguyên dữ liệu, hướng dẫn liên hệ IT"]
```

## 4. An gửi phiếu và nhận phản hồi

An có thể sửa nháp trước khi gửi. Trợ lý hiển thị mã phiếu ngay khi hệ thống lưu thành công. Mô hình dự báo có thể phản hồi sau.

```mermaid
sequenceDiagram
    actor An
    participant Web as Cổng web
    participant API as Dịch vụ phiếu
    participant Team as HR hoặc IT
    Web-->>An: Xem nháp và nhóm nhận
    alt An hủy
        An->>Web: Bỏ nháp
        Web-->>An: Chưa gửi phiếu
    else An xác nhận
        An->>Web: Gửi nội dung đã xem
        Web->>API: Nội dung và mã yêu cầu
        API->>API: Kiểm tra quyền và nội dung
        alt Không hợp lệ
            API-->>Web: Từ chối, không ghi dữ liệu
            Web-->>An: Báo chưa gửi được
        else Hợp lệ
            API->>API: Tra mã yêu cầu của An
            opt Yêu cầu mới
                API->>API: Lưu phiếu và sự kiện
            end
            API-->>Web: Mã phiếu và trạng thái
            Web-->>An: Hiện phiếu của An
            Team->>API: Phản hồi phiếu được giao
            An->>Web: Mở lại phiếu
            Web->>API: Đọc theo quyền hiện tại
            API-->>Web: Trả phản hồi đã lưu
            Web-->>An: Hiện câu trả lời
        end
    end
```

Với phiếu mới, dịch vụ lấy số phiếu đang chờ ngay trước khi lưu nếu dữ liệu còn mới. Nếu An mất kết nối ngay sau khi bấm gửi, cổng tra lại bằng mã yêu cầu cũ. Ràng buộc duy nhất trong kho nghiệp vụ ngăn hai lần gửi đồng thời tạo hai phiếu.

### Vòng đời phiếu hỗ trợ

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> [*] : Bỏ nháp
    DRAFT --> WAITING : Xác nhận gửi
    WAITING --> CANCELLED : Hủy hợp lệ
    WAITING --> RESPONDED : Phản hồi đầu tiên
    RESPONDED --> CLOSED : Thông báo kết quả và đóng
    CANCELLED --> [*]
    CLOSED --> [*]
```

`DRAFT` chỉ là bản nháp trên giao diện. Trường `ticket_status` bắt đầu ở `WAITING` khi phiếu được lưu. Chỉ hủy được khi đang chờ, chưa từng chuyển sang xét duyệt và chưa bắt đầu cài. Hủy và trả lời cùng lúc thì thao tác hợp lệ ghi trước có hiệu lực. Phiếu đã đóng hoặc hủy là điểm kết thúc. Nếu cần hỗ trợ tiếp, tạo phiếu mới có tham chiếu mã cũ.

Chỉ ghi `first_response_at` một lần khi người phụ trách gửi tin đầu tiên hiển thị cho người gửi. Chuyển nhóm, ghi chú nội bộ và thông báo tự động giữ nguyên trạng thái phiếu. Với phiếu cài phần mềm, chỉ đóng sau khi đã thông báo kết quả cuối theo luồng 4a. Nếu máy đã cài nhưng Security từ chối duyệt lại, phải hoàn tất khắc phục trước khi đóng.

### 4a. Ai duyệt yêu cầu cài phần mềm?

An muốn cài DBeaver trên laptop công ty. An cần có tài khoản đã kích hoạt và máy đã bàn giao cho mình. Nếu thiếu một trong hai điều kiện, An có thể gửi phiếu hỏi IT. Chỉ bộ phận An toàn thông tin (Security) được duyệt cài đặt.

```mermaid
flowchart TD
    A["An xác nhận phần mềm, phiên bản, máy và mục đích"] --> B["Helpdesk kiểm tra và chuyển phiếu"]
    B --> C{"Security xét duyệt"}
    C -->|Cần bổ sung| D["An bổ sung trên cùng phiếu"]
    D --> B
    C -->|Từ chối trước khi cài| E["Báo lý do cho An và dừng"]
    C -->|Đồng ý| F["Đã duyệt, chờ Helpdesk cài"]
    F --> G{"Phê duyệt còn hiệu lực và khớp yêu cầu?"}
    G -->|Không| H["Chặn cài đặt và yêu cầu xét lại"]
    H --> B
    G -->|Có| I["Helpdesk cài trên máy và kiểm tra kết quả"]
    I -->|Mất hiệu lực| M["Tạm dừng và kiểm tra theo sơ đồ trạng thái bên dưới"]
    I -->|Còn hiệu lực| J{"Cài thành công?"}
    J -->|Có| K["Helpdesk báo đã cài cho An"]
    J -->|Không| L["Ghi nhận lỗi và thông báo bước tiếp theo"]
```

**Khi An đổi máy**, hệ thống kiểm tra ai đang được giao máy mới. Nếu máy thuộc Bình, hệ thống từ chối yêu cầu. Nếu IT đã giao máy cho An, hệ thống giữ phiếu cũ, tạo phiên bản mới và gửi Security duyệt lại.

**Quyết định của Security · `approval_status`**

```mermaid
stateDiagram-v2
    [*] --> HELPDESK_REVIEW
    HELPDESK_REVIEW --> CANCELLED : Hủy khi còn chờ
    HELPDESK_REVIEW --> SECURITY_REVIEW : Chuyển xét duyệt
    SECURITY_REVIEW --> NEED_MORE_INFO : Thiếu thông tin
    NEED_MORE_INFO --> HELPDESK_REVIEW : Gửi bổ sung
    SECURITY_REVIEW --> REJECTED : Từ chối
    SECURITY_REVIEW --> APPROVED : Duyệt
    APPROVED --> INVALIDATED : Mất hiệu lực
    INVALIDATED --> HELPDESK_REVIEW : Trình lại
    REJECTED --> [*]
    CANCELLED --> [*]
```

`INVALIDATED` bao gồm hết hạn 7 ngày, bị thu hồi, thay đổi nội dung hoặc đổi chủ máy. Lưu lý do cụ thể. Phê duyệt chỉ cho phép bắt đầu khi quyết định còn hiệu lực và khớp với yêu cầu. Khi kết thúc phiếu, giữ nguyên lịch sử các quyết định.

**Kết quả trên thiết bị · `installation_status`**

```mermaid
stateDiagram-v2
    [*] --> NOT_STARTED
    NOT_STARTED --> INSTALLING : Phê duyệt hợp lệ
    INSTALLING --> INSTALLED : Đã kiểm tra
    INSTALLING --> FAILED : Có lỗi
    FAILED --> INSTALLING : Thử lại hợp lệ
    INSTALLING --> ON_HOLD : Mất hiệu lực
    ON_HOLD --> FAILED : Chưa cài xong
    ON_HOLD --> INSTALLED : Duyệt lại sau khi cài
    ON_HOLD --> REQUIRES_REMEDIATION : Đã cài, bị từ chối
    REQUIRES_REMEDIATION --> RESOLVED : IT và Security xử lý
    RESOLVED --> [*]
    INSTALLED --> [*]
```

- Khi Security duyệt lần đầu, `approval_status = APPROVED` nhưng `installation_status = NOT_STARTED`. Nếu bị từ chối trước khi cài, giữ `NOT_STARTED` và thông báo lý do.
- Sau lỗi, chỉ thử lại nếu quyết định còn hiệu lực và nội dung khớp, kể cả khi phải trình duyệt lại. Mỗi lần thử dùng mã mới và ghi lý do.
- Tại đúng hạn 7 ngày, chặn bắt đầu và báo thành công theo quyết định cũ. Nếu đang cài, chuyển `ON_HOLD`. Helpdesk ghi tình trạng thực tế và báo Security. Cổng không tự gỡ hoặc tự cài lại. Nếu máy đã cài xong, Helpdesk chỉ được xác nhận kết quả sau khi Security duyệt lại đúng nội dung.

**Nếu DBeaver đã có trên máy của An nhưng Security từ chối duyệt lại**, giữ `approval_status = REJECTED`. Phiếu vẫn mở trong lúc `installation_status = REQUIRES_REMEDIATION`. Helpdesk thực hiện biện pháp do Security chỉ định, ghi kết quả và chờ Security xác nhận để chuyển sang `RESOLVED`. Trạng thái này có nghĩa là đã khắc phục ngoại lệ. Helpdesk thông báo cho An lý do từ chối và kết quả xử lý rồi mới [đóng phiếu](02-prd.md#phieu-ho-tro).

## 5. Từ sự kiện đến báo cáo và dự báo

Ba nhánh có mục đích khác nhau. Nhánh trực tuyến cập nhật số chờ. Nhánh lịch sử dùng để học từ các phiếu đã có phản hồi. Nhánh cuối ngày giúp HR thấy ai còn vướng.

```mermaid
flowchart TD
    A["PostgreSQL lưu lịch, phiếu và sự kiện"]
    A --> B["Debezium và Kafka chuyển sự kiện"]
    B --> C["Flink loại tin trùng và xử lý tin trễ"]
    C --> D["Đếm phiếu chờ theo công ty và nhóm"]
    C --> E["Phát hiện hai lần hết chỗ trong 10 phút"]
    E --> F["Gợi ý nhờ IT nếu chưa đặt được"]
    D --> G["Feast Push cập nhật Redis"]
    A --> H["Dựng lại số chờ đã biết trước mỗi phiếu"]
    H --> I["So P50 và P90 với phân vị lịch sử"]
    I --> J["KServe phục vụ mô hình đã duyệt"]
    G --> K["Đọc số chờ ngay trước khi mở phiếu"]
    K -->|Còn mới| J
    J --> L["Hiện P50 và P90 có nhãn mô phỏng"]
    K -->|Cũ hoặc chưa rõ| M["Chỉ hiện mã và trạng thái phiếu"]
    J -->|Lỗi hoặc sai thứ tự| M
```

**Dự báo cho An.** Nếu có 3 phiếu chờ trước khi An gửi, dùng 3 làm đầu vào. Ví dụ P50 là 15 phút và P90 là 45 phút đến phản hồi đầu tiên. Ẩn cả hai nếu không xác minh được độ mới, luồng chậm hơn 60 giây, dự báo âm hoặc P90 nhỏ hơn P50. Dù có dự báo hay không, dịch vụ vẫn lưu phiếu.

**Khi có phản hồi.** Từ 3 phiếu đang chờ, thêm phiếu của An thành 4. Phát lại sự kiện mở phiếu vẫn là 4. Sau phản hồi đầu tiên của IT, số chờ còn 3. Nếu tin mở cũ đến sau phản hồi, số chờ vẫn là 3.

**Khi chuyển nhóm và hủy.** Xét một lần chạy khác, Helpdesk chuyển phiếu của An sang HR trước khi có phản hồi. Mỗi thay đổi được tính theo phiên bản của phiếu.

| Sự kiện | IT | HR | Tổng |
|---|---:|---:|---:|
| Ban đầu | 3 | 2 | 5 |
| An gửi phiếu IT | 4 | 2 | 6 |
| Helpdesk chuyển phiếu cho HR | 3 | 3 | 6 |
| Phát lại lần chuyển | 3 | 3 | 6 |
| An hủy phiếu đang chờ | 3 | 2 | 5 |
| Tin mở cũ đến muộn | 3 | 2 | 5 |

Sau phản hồi đầu tiên, chuyển nhóm không làm tăng số chờ. Thiếu phiên bản thì tạm dừng công bố số liệu liên quan và đối chiếu với hồ sơ gốc.

**Báo cáo cuối ngày**

```mermaid
flowchart TD
    A["Airflow chạy Spark theo ngày"] --> B["Iceberg lưu dữ liệu gốc"]
    B --> C{"Đủ khóa và đúng kiểu dữ liệu?"}
    C -->|Không| D["Cách ly lô lỗi và giữ báo cáo tốt gần nhất"]
    D --> E["Sửa nguồn và chạy bù đúng ngày"]
    E --> B
    C -->|Có| F["Loại trùng và ghép phòng ban tại ngày phát sinh"]
    F --> G["Tổng hợp người từng gặp hết chỗ"]
    G --> H["Trino đối chiếu cùng mốc chốt"]
    I["Lịch còn hiệu lực trong PostgreSQL"] --> H
    H --> J["Báo cáo người còn vướng kèm thời điểm dữ liệu"]
```

Ví dụ, báo cáo có 5 người từng gặp hết chỗ. Đối chiếu thấy 2 người đã có lịch, HR còn 3 trường hợp cần hỗ trợ. Khi báo cáo chậm, cổng vẫn dùng lịch hiện hành để kiểm tra chỗ.

## 6. Nếu bản mới trả sai giờ thì sao?

Kịch bản thử dùng lịch đã đổi sang 09:00. Máy chủ có thể trả mã thành công nhưng câu trả lời vẫn ghi 08:30. Bài kiểm tra phải so cả nội dung và dữ liệu thực tế sau thao tác.

```mermaid
flowchart TD
    A["Kiểm thử quyền, nguồn và gửi lặp"] --> B{"Đạt và gói có chữ ký hợp lệ?"}
    B -->|Không| C["Chặn phát hành và lưu ca lỗi"]
    B -->|Có| D["Cho một phần lưu lượng thử dùng bản mới"]
    D --> E{"Đúng giờ, đúng quyền và không ghi sai?"}
    E -->|Có| F["Tăng tải từng mức và theo dõi tỷ lệ lỗi"]
    E -->|Không| G["Ngừng bản lỗi và tự quay lui"]
    G --> H["Thử lại với lịch và quyền hiện tại"]
    H --> I{"Hiện 09:00 và chặn liên kết đã thu hồi?"}
    I -->|Có| J["Ghi thời gian phục hồi và số lượt bị ảnh hưởng"]
    I -->|Không| K["Giữ luồng lỗi ở trạng thái dừng để điều tra"]
```

Quay lui phiên bản ứng dụng và các thành phần tương thích. Giữ nguyên lịch đã cập nhật, quyền đã thu hồi và các giao dịch hợp lệ. Dùng mã truy vết đã loại thông tin riêng để nối cảnh báo, nhật ký và lần gọi công cụ gây lỗi.
