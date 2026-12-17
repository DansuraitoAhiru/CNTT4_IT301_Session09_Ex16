# Phân tích và thiết kế: giải nén chuỗi lệnh robot

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `decode_v1(commands)` | `commands`: chuỗi ký tự (`str`) chứa lệnh nén | Chuỗi (`str`) đầy đủ các bước `L`, `R`, `U`, `D` sau khi giải nén.<br>VD: `"2[L3[R]]D"` → `"LRRRLRRRD"` | - **Bẫy 1 (số nhiều chữ số, ngoặc rỗng, chuỗi rỗng):** `"10[U]"` → `"UUUUUUUUUU"`; `"R2[]L"` → `"RL"`; `""` → `""`, **Bẫy 2 (ngoặc sai):** `"3[R"`, `"2]R"`, `"R]["` → ném lỗi `ValueError("Chuỗi lệnh không hợp lệ")`, **Bẫy 3 (số sai chỗ / số 0):** `"[R]"`, `"0[R]"`, `"3R"`, `"2[R]3"` → ném lỗi `ValueError("Chuỗi lệnh không hợp lệ")`, **Bẫy 4 (ký tự lạ):** `"2[x]"` → ném lỗi `ValueError("Chuỗi lệnh không hợp lệ")`, (lồng 3.000 tầng):** Nếu cài bằng đệ quy sẽ gặp lỗi tràn ngăn xếp lời gọi hàm (`RecursionError`). |
| `decode_v2(commands)` | `commands`: chuỗi ký tự (`str`) chứa lệnh nén | Giống hệt `decode_v1(commands)` (`str`) | - **Bẫy 1, 2, 3, 4:** Xử lý và trả về / ném `ValueError("Chuỗi lệnh không hợp lệ")` giống hệt `decode_v1`, (lồng 3.000 tầng):** Giải nén thành công, trả về `"R"` mà không bị `RecursionError`. |
| `route_message(commands)` | `commands`: chuỗi ký tự (`str`) chứa lệnh nén | Chuỗi (`str`) dạng `"<số bước> bước: <chuỗi lệnh>"`. Nếu dài hơn 12 bước thì chỉ lấy 12 bước đầu kèm `...`.<br>VD: `"LRRRLRRRD"` → `"9 bước: LRRRLRRRD"`, `"20[R]"` → `"20 bước: RRRRRRRRRRRR..."` | `"10[U]"` → `"10 bước: UUUUUUUUUU"`; `"R2[]L"` → `"2 bước: RL"`; `""` → `"0 bước: "`, **Bẫy 2, 3, 4 (chuỗi lỗi):** Bắt `ValueError` và trả về `"Từ chối: Chuỗi lệnh không hợp lệ"`, (lồng 3.000 tầng):** Dùng giải pháp không đệ quy nên trả về `"1 bước: R"` trong vòng chưa tới 2 giây. |

## 2. Giải pháp 1

**Ý tưởng:**
Dùng **Đệ quy (Recursion)**: duyệt chuỗi lệnh từ trái sang phải; hễ gặp số `k` đi kèm dấu mở ngoặc `[` thì gọi lại chính hàm đó để giải nén phần nằm bên trong cặp ngoặc rồi nhân bản lên `k` lần. Khi gặp dấu đóng ngoặc `]` thì dừng lượt gọi hiện tại và trả đoạn vừa giải nén về cho tầng bên ngoài nối tiếp.

**Minh họa trên ví dụ ở mục 1 (`"2[L3[R]]D"`):**
1. Tầng ngoài đọc được số `2` và dấu `[`, liền gọi đệ quy vào bên trong.
2. Tầng 1 nhận ký tự `'L'`, rồi thấy `3[` nên lại gọi đệ quy sâu thêm một tầng nữa.
3. Tầng 2 đọc `'R'`, gặp `]` nên trả `"R"` về tầng 1 → tầng 1 nhân `3` lần thành `"RRR"` và ghép với `'L'` được `"LRRR"`.
4. Tầng 1 gặp `]` nên trả `"LRRR"` về tầng ngoài → tầng ngoài nhân `2` lần thành `"LRRRLRRR"`, cộng thêm `'D'` ở cuối ra `"LRRRLRRRD"`.

**Mã giả:**

```text
Hàm giai_nen_de_quy(chuoi, vi_tri, dang_trong_ngoac):
    ket_qua = danh sách rỗng
    so_lap = 0
    co_so = Sai

    Trong khi vi_tri < độ dài(chuoi):
        ky_tu = chuoi[vi_tri]
        Nếu ky_tu là chữ số:
            so_lap = so_lap * 10 + giá_trị(ky_tu)
            co_so = Đúng
            vi_tri += 1
        Ngược lại nếu ky_tu == '[':
            Nếu không co_so hoặc so_lap == 0: báo lỗi ValueError
            doan_con, vi_tri = giai_nen_de_quy(chuoi, vi_tri + 1, Đúng)
            thêm (doan_con lặp lại so_lap lần) vào ket_qua
            so_lap = 0; co_so = Sai
        Ngược lại nếu ky_tu == ']':
            Nếu co_so hoặc không dang_trong_ngoac: báo lỗi ValueError
            Trả về (ket_qua, vi_tri + 1)
        Ngược lại nếu ky_tu thuộc {'L', 'R', 'U', 'D'}:
            Nếu co_so: báo lỗi ValueError   // vì số không có '[' đi sau
            thêm ky_tu vào ket_qua
            vi_tri += 1
        Ngược lại:
            báo lỗi ValueError              // ký tự lạ

    Nếu co_so hoặc dang_trong_ngoac: báo lỗi ValueError
    Trả về (ket_qua, vi_tri)
```

## 3. Giải pháp 2

**Ý tưởng:**
Dùng **Ngăn xếp (Stack) kết hợp vòng lặp**: chỉ duyệt chuỗi một lần từ trái sang phải, dùng một ngăn xếp để "tạm cất" đoạn lệnh đã có ở tầng ngoài cùng số lần lặp `k` mỗi khi bước vào dấu `[`. Khi gặp dấu `]`, ta lấy cặp vừa cất trên đỉnh ngăn xếp ra, lấy phần hiện tại nhân `k` lần rồi nối lại với đoạn cũ mà không cần gọi đệ quy.

**Minh họa trên ví dụ ở mục 1 (`"2[L3[R]]D"`):**
1. Gặp `2[`: cất đoạn rỗng `""` và số `2` vào stack, bắt đầu gom đoạn mới.
2. Gặp `L`, rồi `3[`: cất đoạn `"L"` và số `3` lên đỉnh stack, bắt đầu gom đoạn mới cho tầng trong cùng.
3. Gặp `R`, rồi `]`: lấy `("L", 3)` từ stack ra, ghép thành `"L" + "R" * 3 = "LRRR"`.
4. Gặp `]` tiếp theo: lấy `("", 2)` từ stack ra, ghép thành `"" + "LRRR" * 2 = "LRRRLRRR"`. Cuối cùng thêm `'D'` để thành `"LRRRLRRRD"`.

**Mã giả:**

```text
Hàm giai_nen_stack(chuoi):
    stack = ngăn xếp rỗng
    hien_tai = danh sách rỗng
    so_lap = 0
    co_so = Sai

    Với mỗi ky_tu trong chuoi:
        Nếu ky_tu là chữ số:
            so_lap = so_lap * 10 + giá_trị(ky_tu)
            co_so = Đúng
        Ngược lại nếu ky_tu == '[':
            Nếu không co_so hoặc so_lap == 0: báo lỗi ValueError
            Đẩy (hien_tai, so_lap) vào stack
            hien_tai = danh sách rỗng
            so_lap = 0; co_so = Sai
        Ngược lại nếu ky_tu == ']':
            Nếu co_so hoặc stack rỗng: báo lỗi ValueError
            doan_truoc, k = Lấy phần tử đỉnh khỏi stack
            nối (hien_tai lặp lại k lần) vào cuối doan_truoc
            hien_tai = doan_truoc
        Ngược lại nếu ky_tu thuộc {'L', 'R', 'U', 'D'}:
            Nếu co_so: báo lỗi ValueError
            thêm ky_tu vào hien_tai
        Ngược lại:
            báo lỗi ValueError

    Nếu co_so hoặc stack không rỗng: báo lỗi ValueError
    Trả về chuỗi ghép từ hien_tai
```

## 4. Đo thời gian và số thao tác

*(Biến đếm số thao tác ghi nhận tổng số lần thêm ký tự vào kết quả + số lần đẩy/lấy dữ liệu tầng ngoặc; mỗi phép chạy đo trung bình qua 10 lần gọi bằng `timeit`.)*

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 1.000 tầng `1[...]` | Lỗi `RecursionError` | `0.000621` | Không hoàn thành | `3.001` |
| 2.000 tầng `1[...]` | Lỗi `RecursionError` | `0.001272` | Không hoàn thành | `6.001` |
| 4.000 tầng `1[...]` | Lỗi `RecursionError` | `0.002536` | Không hoàn thành | `12.001` |
| Chuỗi phẳng 100.000 ký tự | `0.021066` | `0.013095` | `100.000` | `100.000` |

Phiên bản Python và máy đo:
- Python `3.14.5` (giới hạn đệ quy mặc định `sys.getrecursionlimit() = 1000`)
- Máy đo: CPU `12th Gen Intel(R) Core(TM) i5-12450H`, RAM `15.7 GB`, hệ điều hành Windows

## 5. So sánh

*(Gọi `N` là độ dài chuỗi nén đầu vào và `M` là độ dài chuỗi lệnh sau khi giải nén.)*

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | `O(N + M)` — duyệt qua `N` ký tự đầu vào và tạo ra `M` ký tự đầu ra | `O(N + M)` — duyệt qua `N` ký tự đầu vào và tạo ra `M` ký tự đầu ra |
| Bộ nhớ phụ (Big-O) | `O(D + M)` với `D` là độ sâu tầng ngoặc (tốn bộ nhớ cho cả call stack của Python lẫn chuỗi kết quả) | `O(D + M)` với `D` là độ sâu tầng ngoặc (lưu trong `list` stack tự quản lý, nhẹ hơn call stack của hệ thống) |
| Kết quả đo | Thất bại với `RecursionError` từ 1.000 tầng trở lên; chuỗi phẳng 100.000 ký tự mất `0.021066` giây | Hoàn thành toàn bộ các mức: 4.000 tầng chỉ mất `0.002536` giây; chuỗi phẳng 100.000 ký tự nhanh hơn rõ rệt (`0.013095` giây) |
| Dễ đọc, dễ bảo trì | Rất tự nhiên khi nghĩ theo từng cặp ngoặc lồng nhau, nhưng phải truyền và trả chỉ số `vi_tri` qua lại giữa các lời gọi | Cấu trúc vòng lặp phẳng, kiểm soát trạng thái tập trung một chỗ (`stack`, `hien_tai`, `so_lap`), dễ debug |
| Phù hợp với bối cảnh | **Không phù hợp** — bị sập với `RecursionError` khi gặp chuỗi lồng 3.000 tầng, làm robot đứng chặn lối đi | **Rất phù hợp** — chạy nhanh, ổn định, không phụ thuộc giới hạn đệ quy, xử lý tốt chuỗi 3.000–4.000 tầng dưới 3 mili-giây |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (Ngăn xếp / Stack)** cho hàm `route_message` vì:
1. Đáp ứng yêu cầu sống còn của bối cảnh thực tế: chịu được chuỗi lồng 3.000 tầng (và thậm chí 4.000 tầng) chỉ trong vài mili-giây mà không bao giờ bị `RecursionError` giữa chừng (trong khi Giải pháp 1 bị lỗi ngay từ 998 tầng).
2. Tốc độ thực tế nhanh hơn cả trên chuỗi phẳng lẫn chuỗi lồng sâu do không tốn chi phí tạo/hủy stack frame của hàm đệ quy.
3. Dễ kiểm soát bộ nhớ và bắt lỗi cú pháp ngay khi gặp ký tự sai đầu tiên.

## 6. Chạy tay

| Ký tự | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| *(ban đầu)* | Gọi `giai_nen(vi_tri=0, trong_ngoac=Sai)` | `stack = []`, `hien_tai = ""`, `so_lap = 0` |
| `2` | Tầng 0: đọc `so_lap = 2` | `so_lap = 2` |
| `[` | Tầng 0 gọi đệ quy → **Tầng 1** (`vi_tri=2`, `trong_ngoac=Đúng`) | Đẩy `("", 2)` vào stack → `stack = [("", 2)]`, `hien_tai = ""`, `so_lap = 0` |
| `L` | Tầng 1: thêm `'L'` → `ket_qua = "L"` | `hien_tai = "L"` |
| `3` | Tầng 1: đọc `so_lap = 3` | `so_lap = 3` |
| `[` | Tầng 1 gọi đệ quy → **Tầng 2** (`vi_tri=5`, `trong_ngoac=Đúng`) | Đẩy `("L", 3)` vào stack → `stack = [("", 2), ("L", 3)]`, `hien_tai = ""`, `so_lap = 0` |
| `R` | Tầng 2: thêm `'R'` → `ket_qua = "R"` | `hien_tai = "R"` |
| `]` | Tầng 2 kết thúc, trả `"R"` về Tầng 1. Tầng 1 nối `"R" * 3` → `ket_qua = "LRRR"` | Pop `("L", 3)` khỏi stack → `hien_tai = "L" + "R"*3 = "LRRR"`, `stack = [("", 2)]` |
| `]` | Tầng 1 kết thúc, trả `"LRRR"` về Tầng 0. Tầng 0 nối `"LRRR" * 2` → `ket_qua = "LRRRLRRR"` | Pop `("", 2)` khỏi stack → `hien_tai = "" + "LRRR"*2 = "LRRRLRRR"`, `stack = []` |
| `D` | Tầng 0: thêm `'D'` → trả về kết quả `"LRRRLRRRD"` | `hien_tai = "LRRRLRRR" + "D" = "LRRRLRRRD"` |

Độ sâu lồng lớn nhất mỗi giải pháp chịu được:
- **Giải pháp 1 (Đệ quy):** tối đa **997 tầng** (với giới hạn đệ quy mặc định `1000` của Python; từ tầng 998 trở lên sẽ văng `RecursionError`).
- **Giải pháp 2 (Ngăn xếp / Stack):** **không bị giới hạn bởi độ sâu đệ quy** (chỉ phụ thuộc vào RAM của máy, xử lý mượt 3.000–4.000+ tầng và có thể lên tới hàng trăm nghìn tầng).