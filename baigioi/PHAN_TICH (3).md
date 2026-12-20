# Phân tích và thiết kế: điểm đánh giá tài xế

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `averages_v1(ratings, drivers)` | `ratings`: `list[tuple[str, Any]]` (danh sách cặp `(mã tài xế, số sao)`); `drivers`: `list[str]` (danh sách mã tài xế cần xét) | `dict[str, tuple[float \| None, int]]`: ánh xạ `mã tài xế chuẩn hóa -> (điểm trung bình làm tròn 2 chữ số, số đánh giá hợp lệ)` theo đúng thứ tự của `drivers` | • **Bẫy 1 (số sao sai `0`, `6`, `4.5`, `"5"`):** bị `is_valid_stars` loại bỏ, không cộng tổng, không tăng số lượng.<br>• **Bẫy 2 (chưa có đánh giá hợp lệ):** trả `(None, 0)` cho tài xế đó, không chia cho 0; `ratings = []` trả `{d: (None, 0) ...}`.<br>• **Bẫy 3 (1–2 đánh giá):** vẫn tính đúng `(round(avg, 2), count)`.<br>• **Bẫy 4 (hoa/thường, khoảng trắng, ngoài danh sách):** gộp `"tx1001 "` về `"TX1001"`; tài xế ngoài `drivers` không xuất hiện; `drivers = []` trả `{}`.<br>• **Bẫy 5:** đúng 100% với mọi bộ dữ liệu đối chứng, nhưng chậm khi $n, k$ rất lớn do $O(k \cdot n)$. |
| `averages_v2(ratings, drivers)` | `ratings`: `list[tuple[str, Any]]`; `drivers`: `list[str]` | `dict[str, tuple[float \| None, int]]`: kết quả giống hệt `averages_v1` trên mọi đầu vào | Xử lý giống hệt `averages_v1` ở Bẫy 1–4; ở **Bẫy 5** (200.000 đánh giá, 20.000 tài xế) chạy tuyến tính $O(n + k)$ chỉ mất khoảng `0.06–0.09 giây`. |
| `warning_lines(ratings, drivers, threshold)` | `ratings`: `list[tuple[str, Any]]`; `drivers`: `list[str]`; `threshold`: `float \| int` (ngưỡng điểm cảnh báo) | `list[str]`: mỗi tài xế trong `drivers` có `count >= 3` và `avg < threshold` tạo một dòng `"<MÃ>: <avg> sao (<count> đánh giá) - cần nhắc nhở"`; nếu không có ai thì trả `["Không có tài xế cần nhắc nhở"]` | • **Bẫy 1 & 4:** bỏ sao sai, chuẩn hóa mã, bỏ qua tài xế ngoài `drivers`.<br>• **Bẫy 2 (0 đánh giá, `avg = None`) & Bẫy 3 (chỉ có 1–2 đánh giá thấp):** điều kiện `count >= 3` loại ngay nên không bị nhắc nhở oan và không lỗi so sánh `None < threshold`.<br>• **Bẫy 5 (200.000 đánh giá, 20.000 tài xế):** dùng `averages_v2` nên hoàn thành trong `< 0.2 giây` (giới hạn 2 giây). |

## 2. Giải pháp 1

Ý tưởng: Duyệt lồng nhau theo từng tài xế cần xét (`averages_v1`). Với mỗi mã tài xế trong `drivers` (sau khi chuẩn hóa), ta quét lại từ đầu đến cuối danh sách `ratings`, lọc các đánh giá có số sao hợp lệ và có mã trùng với tài xế đang xét để cộng dồn tổng sao và số lượng, sau đó tính trung bình làm tròn 2 chữ số (hoặc gán `(None, 0)` nếu số lượng bằng 0).

Minh họa trên ví dụ ở mục 1 (`12` đánh giá, `drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]`):
- Xét `TX1001`: quét 12 đánh giá → khớp ở vị trí 1 (`5`), 3 (`"tx1001 "` → `4`), 12 (`5`) → tổng `14`, số lượng `3` → `(4.67, 3)`.
- Xét `TX1002`: quét lại 12 đánh giá → khớp hợp lệ ở vị trí 2 (`3`), 5 (`4`), 6 (`3`); vị trí 9 có sao `0` bị loại → tổng `10`, số lượng `3` → `(3.33, 3)`.
- Xét `TX1003`: quét lại 12 đánh giá → khớp hợp lệ ở vị trí 4 (`4`), 8 (`3`), 11 (`4`); vị trí 7 có sao `6` bị loại → tổng `11`, số lượng `3` → `(3.67, 3)`.
- Xét `TX1004`: quét lại 12 đánh giá → không khớp lần nào (vị trí 10 của `TX1009` không trùng ai) → `(None, 0)`.

Mã giả:

```plaintext
FUNCTION averages_v1(ratings, drivers):
    result <- empty dict
    FOR each driver IN drivers:
        target <- normalize(driver)
        IF target IN result:
            CONTINUE
        total <- 0
        count <- 0
        FOR each (code, stars) IN ratings:
            IF is_valid_stars(stars) AND normalize(code) == target:
                total <- total + stars
                count <- count + 1
        IF count > 0:
            result[target] <- (round(total / count, 2), count)
        ELSE:
            result[target] <- (None, 0)
    RETURN result
```

## 3. Giải pháp 2

Ý tưởng: Gom nhóm trong **một lần duyệt duy nhất** bằng bảng băm `dict` (`averages_v2`). Đầu tiên khởi tạo bảng băm `stats` chứa các mã tài xế đã chuẩn hóa trong `drivers` với giá trị `[0, 0]` (`[tổng sao, số đánh giá]`); sau đó chỉ duyệt qua `ratings` đúng 1 lần, bỏ qua sao không hợp lệ và tra `key in stats` trong $O(1)$ trung bình để cộng dồn trực tiếp, cuối cùng tính trung bình cho từng khóa trong `stats`.

Minh họa trên ví dụ ở mục 1:
- Khởi tạo `stats = {"TX1001": [0, 0], "TX1002": [0, 0], "TX1003": [0, 0], "TX1004": [0, 0]}`.
- Duyệt 1 lượt qua 12 đánh giá: cộng dồn vào ô tương ứng trong `stats`; gặp `("TX1003", 6)` và `("TX1002", 0)` thì bỏ qua ngay vì sao sai; gặp `("TX1009", 5)` thì `"TX1009" in stats` là `False` nên bỏ qua.
- Kết thúc 1 lượt duyệt: `stats` có `TX1001: [14, 3]`, `TX1002: [10, 3]`, `TX1003: [11, 3]`, `TX1004: [0, 0]` → đổi sang `{'TX1001': (4.67, 3), 'TX1002': (3.33, 3), 'TX1003': (3.67, 3), 'TX1004': (None, 0)}`.

Mã giả:

```plaintext
FUNCTION averages_v2(ratings, drivers):
    stats <- empty dict
    FOR each driver IN drivers:
        target <- normalize(driver)
        IF target NOT IN stats:
            stats[target] <- [0, 0]
    FOR each (code, stars) IN ratings:
        IF is_valid_stars(stars):
            key <- normalize(code)
            IF key IN stats:
                stats[key][0] <- stats[key][0] + stars
                stats[key][1] <- stats[key][1] + 1
    result <- empty dict
    FOR each key, (total, count) IN stats:
        IF count > 0:
            result[key] <- (round(total / count, 2), count)
        ELSE:
            result[key] <- (None, 0)
    RETURN result
```

## 4. Đo thời gian và số thao tác

Cách đếm biến thao tác/so sánh trong phép đo: mỗi lần kiểm tra điều kiện hợp lệ của sao (`is_valid_stars`), mỗi lần so sánh khớp mã (`normalize(code) == target` ở GP1) hoặc kiểm tra thuộc bảng băm (`target not in stats`, `key in stats` ở GP2) đều tăng biến đếm lên `1` (dữ liệu sinh ngẫu nhiên cố định seed với tỷ lệ sao hợp lệ $5/7$, $k = n / 10$).

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| `n = 10.000, k = 1.000` | `1.2100` | `0.00284` | `17.128.000` | `18.127` |
| `n = 20.000, k = 2.000` | `5.0894` | `0.00527` | `68.476.000` | `36.237` |
| `n = 40.000, k = 4.000` | `22.3724` | `0.01051` | `274.088.000` | `72.521` |

Phiên bản Python và máy đo: **Python 3.14.7** trên **Windows 11 64-bit (Build 26300)**, CPU **12th Gen Intel(R) Core(TM) i5-12450H**.

*(Nhận xét số đo: Khi tăng gấp đôi cả $n$ và $k$, thời gian và số phép so sánh của Giải pháp 1 tăng đúng ~4 lần: $1.21\text{s} \to 5.09\text{s} \to 22.37\text{s}$, còn Giải pháp 2 chỉ tăng gấp ~2 lần: $0.00284\text{s} \to 0.00527\text{s} \to 0.01051\text{s}$, nhanh hơn tới **2.129 lần** ở mốc $n = 40.000$.)*

## 5. So sánh

Gọi $n = \text{len}(\text{ratings})$ là số lượt đánh giá và $k = \text{len}(\text{drivers})$ là số tài xế cần xét:

| Tiêu chí | Giải pháp 1 (`averages_v1`) | Giải pháp 2 (`averages_v2`) |
|---|---|---|
| Thời gian (Big-O) | **$O(k \cdot n)$** (với mỗi tài xế trong $k$ tài xế phải duyệt lại toàn bộ $n$ đánh giá) | **$O(n + k)$ trung bình** ($O(k)$ khởi tạo + $O(n)$ duyệt `ratings` 1 lần + $O(k)$ tính trung bình) |
| Bộ nhớ phụ (Big-O) | **$O(1)$** ngoài `dict` kết quả đầu ra $O(k)$ (chỉ dùng biến vô hướng `total`, `count`) | **$O(k)$** cho bảng băm trung gian `stats` lưu cặp `[total, count]` của tối đa $k$ tài xế |
| Kết quả đo | Rất chậm khi dữ liệu tăng: `22.3724 giây` ở $n=40.000, k=4.000$ (ước tính ~560 giây cho tuần thực tế $200.000 \times 20.000$) | Rất nhanh: `0.01051 giây` ở $n=40.000, k=4.000$ và `< 0.18 giây` cho toàn bộ bộ test $n=200.000, k=20.000$ |
| Dễ đọc, dễ bảo trì | Trực quan kiểu vét cạn, dễ viết để làm hàm đối chiếu kiểm thử trên dữ liệu nhỏ | Rất rõ ràng theo 3 pha tách biệt (khởi tạo → gom nhóm → tổng hợp), dễ mở rộng thêm thống kê |
| Phù hợp với bối cảnh | **Không phù hợp** chạy thực tế hàng tuần của Xanh SM vì vượt xa ngưỡng 2 giây ở quy mô $200.000 \times 20.000$ | **Rất phù hợp** cho hệ thống vận hành thực tế hàng trăm nghìn chuyến/tuần, tốn thêm rất ít RAM ($O(k)$ cho 20.000 tài xế chỉ vài MB) |

Giải pháp được chọn và lý do: Chọn **Giải pháp 2 (`averages_v2`)** để cài đặt `warning_lines(ratings, drivers, threshold)` vì ở quy mô thực tế mỗi tuần của Xanh SM ($n = 200.000$ đánh giá, $k = 20.000$ tài xế), Giải pháp 1 cần tới $4 \times 10^9$ lượt lặp trong vòng trong (mất hàng trăm giây, vi phạm yêu cầu hoàn thành trong 2 giây), trong khi Giải pháp 2 tận dụng tra cứu bảng băm $O(1)$ trung bình để gom nhóm chỉ trong **1 lần duyệt** ($O(n + k)$), chạy thực tế dưới `0.2 giây` mà chỉ dùng bộ nhớ phụ $O(k)$ rất nhỏ và vẫn giữ nguyên chính xác thứ tự của `drivers`.

## 6. Chạy tay

Dữ liệu kịch bản mẫu:
- `ratings` (12 phần tử): `1:("TX1001",5)`, `2:("TX1002",3)`, `3:("tx1001 ",4)`, `4:("TX1003",4)`, `5:("TX1002",4)`, `6:("TX1002",3)`, `7:("TX1003",6)`, `8:("TX1003",3)`, `9:("TX1002",0)`, `10:("TX1009",5)`, `11:("TX1003",4)`, `12:("TX1001",5)`.
- `drivers`: `["TX1001", "TX1002", "TX1003", "TX1004"]`.

| Bước | Giải pháp 1 (ghi sau mỗi tài xế — mỗi bước quét hết 12 đánh giá) | Giải pháp 2 (ghi `stats` `[tổng, số lượng]` sau mỗi đánh giá trong 1 lần quét) |
|---|---|---|
| Khởi tạo | `result = {}` | `TX1001:[0,0], TX1002:[0,0], TX1003:[0,0], TX1004:[0,0]` |
| 1 | Xét **`TX1001`** (quét 12 đánh giá: khớp #1=`5`, #3=`4`, #12=`5`) → `total=14, count=3` → `TX1001: (4.67, 3)` | Đánh giá #1 `("TX1001", 5)` hợp lệ → `TX1001:[5,1], TX1002:[0,0], TX1003:[0,0], TX1004:[0,0]` |
| 2 | Xét **`TX1002`** (quét 12 đánh giá: khớp #2=`3`, #5=`4`, #6=`3`; bỏ #9 vì sao `0`) → `total=10, count=3` → `TX1002: (3.33, 3)` | Đánh giá #2 `("TX1002", 3)` hợp lệ → `TX1001:[5,1], TX1002:[3,1], TX1003:[0,0], TX1004:[0,0]` |
| 3 | Xét **`TX1003`** (quét 12 đánh giá: khớp #4=`4`, #8=`3`, #11=`4`; bỏ #7 vì sao `6`) → `total=11, count=3` → `TX1003: (3.67, 3)` | Đánh giá #3 `("tx1001 ", 4)` → `"TX1001"` → `TX1001:[9,2], TX1002:[3,1], TX1003:[0,0], TX1004:[0,0]` |
| 4 | Xét **`TX1004`** (quét 12 đánh giá: không khớp lần nào) → `total=0, count=0` → `TX1004: (None, 0)` | Đánh giá #4 `("TX1003", 4)` hợp lệ → `TX1001:[9,2], TX1002:[3,1], TX1003:[4,1], TX1004:[0,0]` |
| 5 | *(Giải pháp 1 đã xong sau 4 tài xế = **4 lần duyệt** `ratings`)* | Đánh giá #5 `("TX1002", 4)` hợp lệ → `TX1001:[9,2], TX1002:[7,2], TX1003:[4,1], TX1004:[0,0]` |
| 6 | — | Đánh giá #6 `("TX1002", 3)` hợp lệ → `TX1001:[9,2], TX1002:[10,3], TX1003:[4,1], TX1004:[0,0]` |
| 7 | — | Đánh giá #7 `("TX1003", 6)` **sao sai (6)** → bỏ qua, giữ nguyên `stats` |
| 8 | — | Đánh giá #8 `("TX1003", 3)` hợp lệ → `TX1001:[9,2], TX1002:[10,3], TX1003:[7,2], TX1004:[0,0]` |
| 9 | — | Đánh giá #9 `("TX1002", 0)` **sao sai (0)** → bỏ qua, giữ nguyên `stats` |
| 10 | — | Đánh giá #10 `("TX1009", 5)` hợp lệ nhưng `"TX1009" not in stats` → bỏ qua, giữ nguyên `stats` |
| 11 | — | Đánh giá #11 `("TX1003", 4)` hợp lệ → `TX1001:[9,2], TX1002:[10,3], TX1003:[11,3], TX1004:[0,0]` |
| 12 | — | Đánh giá #12 `("TX1001", 5)` hợp lệ → `TX1001:[14,3], TX1002:[10,3], TX1003:[11,3], TX1004:[0,0]` *(xong sau **1 lần duyệt** `ratings`, đổi ra `{'TX1001': (4.67, 3), 'TX1002': (3.33, 3), 'TX1003': (3.67, 3), 'TX1004': (None, 0)}`)* |

- **Số lần duyệt qua danh sách `ratings`:** Giải pháp 1 duyệt **`4` lần** ($k = 4$); Giải pháp 2 chỉ duyệt **`1` lần**.
- **Số phép so sánh:** Giải pháp 1 thực hiện **`92` phép kiểm tra/so sánh** (`4` kiểm tra trùng tài xế + `48` lần kiểm tra `is_valid_stars` + `40` lần so sánh chuỗi mã tài xế trên 10 đánh giá hợp lệ $\times 4$ lượt; tính riêng số cặp `(driver, rating)` phải xét là $4 \times 12 = 48$), Giải pháp 2 chỉ thực hiện **`26` phép kiểm tra/tra cứu** (`4` lần kiểm tra khởi tạo `target not in stats` + `12` lần kiểm tra `is_valid_stars` + `10` lần tra bảng băm `key in stats`).
