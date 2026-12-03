# Phân tích và thiết kế: khung giờ cao điểm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `busiest_window_v1(trips, k)` | `trips: list[int]` (số chuyến từng giờ, ≥ 0; có thể rỗng), `k: int` (độ dài khung) | `tuple[int, int]` = (giờ bắt đầu, tổng số chuyến). VD: `(DAY, 3)` → `(16, 171)` | Bẫy 1 hai khung bằng nhau → khung sớm hơn: `([5, 9, 9, 5], 2)` → `(1, 18)`. Bẫy 2 `k == len(trips)` → `(0, sum(trips))`. Bẫy 3 `k <= 0`, `k > len(trips)`, `trips` rỗng → `None`. Bẫy 4 `trips` giữ nguyên. Bẫy 5 vẫn đúng nhưng chậm hơn GP2 ~100 lần |
| `busiest_window_v2(trips, k)` | Giống v1 | Giống v1 (cùng bộ kết quả) | Giống v1 |
| `window_message(trips, k)` | Giống v1 | `str`: `"Cao điểm {k} giờ: từ giờ thứ {start} đến giờ thứ {start + k - 1}, {tổng} chuyến."` | `k <= 0` → `"Độ dài khung giờ phải lớn hơn 0."`; `k > len(trips)` (kể cả `trips` rỗng) → `"Chưa đủ dữ liệu: cần ít nhất {k} giờ."`; Bẫy 5: 175.200 giờ, k = 1.000 → `"Cao điểm 1000 giờ: từ giờ thứ 8 đến giờ thứ 1007, 50080 chuyến."` trong ~5 ms |

Ghi chú: `k <= 0` được kiểm tra trước `k > len(trips)`, nên `([], 0)` cho thông báo "phải lớn hơn 0".

## 2. Giải pháp 1 — Vét cạn (cộng lại từng khung)

Ý tưởng: Với mỗi giờ bắt đầu `start` từ 0 đến `n - k`, cộng lại k phần tử `trips[start .. start + k - 1]` để được tổng khung. So sánh với tổng lớn nhất hiện có bằng dấu `>` (không phải `>=`), nên khi hai khung bằng nhau khung sớm hơn được giữ lại.

Minh họa trên ví dụ ở mục 1 (k = 3):

| start | Phép tính | Tổng | Lớn nhất đến lúc này |
|---|---|---|---|
| 0 | 12 + 8 + 5 | 25 | (0, 25) |
| 1 | 8 + 5 + 4 | 17 | (0, 25) |
| … | … | … | … |
| 5 | 20 + 45 + 60 | 125 | (5, 125) |
| 6 | 45 + 60 + 38 | 143 | (6, 143) |
| … | … | … | … |
| 15 | 31 + 47 + 66 | 144 | (15, 144) |
| 16 | 47 + 66 + 58 | **171** | **(16, 171)** |
| 17 | 66 + 58 + 40 | 164 | (16, 171) |
| … | … | … | … |
| 21 | 22 + 18 + 15 | 55 | (16, 171) |

22 khung × 2 phép cộng = 44 phép cộng. Kết quả `(16, 171)`.

Mã giả:

```
HÀM busiest_window_v1(trips, k):
    n ← độ dài trips
    NẾU k ≤ 0 HOẶC k > n: TRẢ VỀ None
    best_start ← 0; best_total ← rỗng
    VỚI start TỪ 0 ĐẾN n - k:
        window_total ← trips[start] + trips[start+1] + … + trips[start+k-1]
        NẾU best_total rỗng HOẶC window_total > best_total:
            best_start ← start; best_total ← window_total
    TRẢ VỀ (best_start, best_total)
```

## 3. Giải pháp 2 — Cửa sổ trượt (sliding window)

Ý tưởng: Hai khung liền nhau chung k − 1 giờ, chỉ khác giờ đầu của khung cũ và giờ cuối của khung mới. Vì vậy chỉ cần cộng khung đầu tiên một lần; sau đó mỗi lần trượt sang phải một giờ: `tổng_mới = tổng_cũ + giờ_vào − giờ_ra`. Mỗi khung chỉ tốn 2 phép tính thay vì k − 1, và không cần lát cắt hay `sum()`.

Minh họa trên ví dụ ở mục 1 (k = 3):

| Khung | Phép tính | Tổng | Lớn nhất |
|---|---|---|---|
| 0 | 12 + 8 + 5 (khung đầu) | 25 | (0, 25) |
| 1 | 25 + 4 − 12 | 17 | (0, 25) |
| 2 | 17 + 6 − 8 | 15 | (0, 25) |
| 3 | 15 + 20 − 5 | 30 | (3, 30) |
| … | … | … | … |
| 15 | 106 + 66 − 28 | 144 | (15, 144) |
| 16 | 144 + 58 − 31 | **171** | **(16, 171)** |
| 17 | 171 + 40 − 47 | 164 | (16, 171) |
| … | … | … | … |
| 21 | 67 + 15 − 27 | 55 | (16, 171) |

2 phép cộng cho khung đầu + 21 lần trượt × 2 phép (1 cộng, 1 trừ) = 44 phép. Kết quả `(16, 171)`.

Mã giả:

```
HÀM busiest_window_v2(trips, k):
    n ← độ dài trips
    NẾU k ≤ 0 HOẶC k > n: TRẢ VỀ None
    window_total ← 0
    VỚI h TỪ 0 ĐẾN k - 1: window_total ← window_total + trips[h]
    best_start ← 0; best_total ← window_total
    VỚI new_hour TỪ k ĐẾN n - 1:
        window_total ← window_total + trips[new_hour] - trips[new_hour - k]
        NẾU window_total > best_total:
            best_start ← new_hour - k + 1; best_total ← window_total
    TRẢ VỀ (best_start, best_total)
```

## 4. Đo thời gian và số thao tác

Đo bằng `do_thoi_gian.py`: `timeit.repeat(..., number=1, repeat=5)`, lấy lần nhanh nhất. Dữ liệu `[(h * 37) % 101 for h in range(n)]`. Số thao tác đếm bằng biến đếm `op_count` trong bản sao có đếm của mỗi giải pháp: GP1 đếm phép cộng (cộng k số cần k − 1 phép); GP2 đếm phép cộng của khung đầu và 2 phép (cộng + trừ) mỗi lần trượt.

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| n = 20.000, k = 100 | 0,0079 | 0,0006 | 1.970.199 | 39.899 |
| n = 40.000, k = 100 | 0,0164 | 0,0012 | 3.950.199 | 79.899 |
| n = 80.000, k = 100 | 0,0307 | 0,0023 | 7.910.199 | 159.899 |
| n = 20.000, k = 1.000 | 0,0618 | 0,0006 | 18.981.999 | 38.999 |
| n = 40.000, k = 1.000 | 0,1185 | 0,0011 | 38.961.999 | 78.999 |
| n = 80.000, k = 1.000 | 0,2307 | 0,0023 | 78.921.999 | 158.999 |
| n = 175.200, k = 1.000 (bẫy 5) | 0,5179 | 0,0050 | 174.026.799 | 349.399 |

Công thức khớp với số đếm: GP1 = (n − k + 1)(k − 1); GP2 = (k − 1) + 2(n − k).

Nhận xét:
- Khi n gấp đôi, thời gian của cả hai giải pháp đều gần gấp đôi (tuyến tính theo n).
- Khi k tăng từ 100 lên 1.000, GP1 chậm đi khoảng 8 lần, còn GP2 gần như không đổi: thời gian GP1 phụ thuộc vào k, GP2 thì không.
- GP1 chỉ cần 0,52 giây cho dữ liệu 20 năm vì `sum()` trên lát cắt chạy bằng C. Nếu viết vòng lặp cộng bằng Python thuần thì 174 triệu phép cộng mất vài giây, vượt giới hạn 2 giây. GP2 viết bằng Python thuần vẫn nhanh hơn khoảng 100 lần.

Phiên bản Python và máy đo: Python 3.14.5, macOS 26.6.2 (arm64), Apple M4.

## 5. So sánh

| Tiêu chí | Giải pháp 1 (vét cạn) | Giải pháp 2 (cửa sổ trượt) |
|---|---|---|
| Thời gian (Big-O) | O((n − k + 1)·k), xấu nhất O(n²) khi k ≈ n/2 | O(n) |
| Bộ nhớ phụ (Big-O) | O(k): mỗi lần `sum` tạo một lát cắt k phần tử | O(1): chỉ vài biến |
| Kết quả đo | 0,52 s và 174 triệu phép cộng với dữ liệu 20 năm; tăng theo cả n và k | 0,005 s và 349 nghìn phép với dữ liệu 20 năm; không phụ thuộc k |
| Dễ đọc, dễ bảo trì | Rất dễ đọc, đúng với cách nghĩ trực tiếp | Dễ đọc nếu có chú thích; phải cẩn thận chỉ số `new_hour - k` và `new_hour - k + 1` |
| Phù hợp với bối cảnh | Tạm được cho bảng 24 giờ; với dữ liệu nhiều năm và k lớn thì chậm, dễ vượt 2 giây khi dữ liệu tăng hoặc khi không có `sum` bằng C | Phù hợp cả hai: thông báo hằng ngày và báo cáo 20 năm, dư rất nhiều so với giới hạn 2 giây |

Cả hai giải pháp đều cho kết quả ổn định (cùng dữ liệu luôn ra cùng khung, hòa thì chọn khung sớm hơn nhờ dấu `>`) và không sửa list đầu vào.

Giải pháp được chọn và lý do: **Giải pháp 2 — cửa sổ trượt** cho `window_message`.
- Thời gian O(n), không phụ thuộc k. Khung 1.000 giờ trên 175.200 giờ chạy trong 0,005 s, nhanh hơn GP1 khoảng 100 lần và còn rất xa giới hạn 2 giây. Khi dữ liệu dài thêm nhiều năm hay khung dài hơn, GP1 chậm đi theo tích n·k, còn GP2 chỉ tăng theo n.
- Bộ nhớ phụ O(1), không tạo lát cắt tạm.
- Kết quả giống hệt GP1, đã kiểm tra bằng 200 bộ dữ liệu ngẫu nhiên trong test và bằng `assert` trong `do_thoi_gian.py`. Độ phức tạp thêm vào chỉ là một dòng cộng/trừ đã có chú thích, nên chi phí bảo trì không đáng kể.

## 6. Chạy tay

Dữ liệu `[3, 1, 4, 1, 5, 9]`, k = 3 → có 6 − 3 + 1 = 4 khung.

| Khung | Giải pháp 1: tổng, số phép cộng | Giải pháp 2: tổng, số phép cộng |
|---|---|---|
| Giờ 0–2 | 3 + 1 + 4 = 8, 2 phép cộng | 3 + 1 + 4 = 8, 2 phép cộng (khung đầu) |
| Giờ 1–3 | 1 + 4 + 1 = 6, 2 phép cộng | 8 + 1 − 3 = 6, 2 phép (1 cộng, 1 trừ) |
| Giờ 2–4 | 4 + 1 + 5 = 10, 2 phép cộng | 6 + 5 − 1 = 10, 2 phép (1 cộng, 1 trừ) |
| Giờ 3–5 | 1 + 5 + 9 = **15**, 2 phép cộng | 10 + 9 − 4 = **15**, 2 phép (1 cộng, 1 trừ) |
| **Tổng** | Kết quả (3, 15); 4 × 2 = **8 phép cộng** | Kết quả (3, 15); 2 + 3 × 2 = **8 phép cộng/trừ** |

Với k = 3 nhỏ, hai giải pháp tốn cùng 8 phép: GP1 tốn k − 1 = 2 phép mỗi khung, GP2 tốn 2 phép mỗi lần trượt. Khác biệt chỉ lộ ra khi k lớn: với k = 1.000, GP1 tốn 999 phép mỗi khung, GP2 vẫn chỉ 2 phép (xem bảng mục 4). Kết quả này khớp với `count_ops_v1` / `count_ops_v2` trong `do_thoi_gian.py`: `((3, 15), 8)` cho cả hai.
