# Phân tích và thiết kế: số cách ghép thẻ quà tặng

## 1. Input / Output

| Hàm | Đầu vào | Kết quả thường | Trường hợp đặc biệt |
|---|---|---|---|
| `clean_values(values)` | Danh sách số nguyên mệnh giá | List các mệnh giá dương, không trùng, tăng dần | Danh sách rỗng hoặc toàn giá trị không dương trả `[]` |
| `count_pay_ways_v1(amount, values)` | Số nguyên `amount`, list mệnh giá | Số cách chọn thẻ, không tính thứ tự | `amount < 0` trả `0`; `amount = 0` trả `1`; trùng/0/âm được làm sạch; không ghép được trả `0` |
| `count_pay_ways_v2(amount, values)` | Như v1 | Cùng kết quả v1, tính bằng bảng một chiều | Xử lý các trường hợp đặc biệt như v1 |
| `pay_ways_message(amount, values)` | Như v1 | Chuỗi thông báo có số cách và mệnh giá đã làm sạch | `amount <= 0`: `"Số tiền không hợp lệ."`; số cách bằng 0: thông báo không ghép được |

Mỗi thẻ cùng mệnh giá được xem là không phân biệt. Vì vậy, ví dụ `10 + 20` và `20 + 10` là cùng một cách. Đầu vào mệnh giá được giả định là số nguyên.

## 2. Giải pháp 1 — Đệ quy có ghi nhớ

**Ý tưởng:** Tại mỗi bước, chọn số lượng thẻ của mệnh giá hiện tại từ 0 đến mức tối đa có thể, rồi đệ quy sang mệnh giá tiếp theo. Ghi nhớ kết quả theo cặp `(vị_trí_mệnh_giá, số_tiền_còn_lại)` bằng `lru_cache` để không tính lại trạng thái.

**Minh họa với 40 từ thẻ 10, 20:** Thử lần lượt 0, 1, 2, 3, 4 thẻ 10. Các bài toán con còn lại là `ways(20, [20])`, `ways(30, [20])`, `ways(40, [20])`, `ways(10, [20])`, `ways(0, [20])`, lần lượt cho kết quả `1, 0, 1, 0, 1`; tổng cộng 3 cách.

**Mã giả:**

```text
ways(i, remaining):
    nếu remaining = 0: trả 1
    nếu i = số_mệnh_giá: trả 0
    total = 0
    với used từ 0 đến floor(remaining / coin[i]):
        total += ways(i + 1, remaining - used * coin[i])
    trả total
trả ways(0, amount)
```

- Trạng thái lặp lại được dùng chung nhờ bộ nhớ đệm; không có chuỗi đệ quy dài theo `amount`.
- Nếu có `n` mệnh giá và số tiền là `A`, độ sâu stack tối đa là `n + 1` khung (với 6 mệnh giá: tối đa 7).
- Thời gian trường hợp tổng quát bị chặn trên bởi `O(n * A^2)` do mỗi trạng thái duyệt các số lượng đồng xu; bộ nhớ `O(n * A)` cho cache và `O(n)` cho stack.

**Ba câu hỏi kiểm tra đệ quy:**

1. **Điều kiện dừng?** Còn lại 0 đồng thì có đúng 1 cách; hết mệnh giá mà còn tiền thì có 0 cách.
2. **Mỗi lời gọi có tiến gần điều kiện dừng không?** Mỗi lời gọi tăng vị trí mệnh giá thêm 1; số bước hữu hạn, tối đa `n`.
3. **Có ghép các kết quả con đúng không?** Các nhánh ứng với từng số lượng của mệnh giá hiện tại loại trừ nhau và bao quát mọi khả năng, nên cộng số cách của các nhánh.

Trong đệ quy thuần kiểu “dùng thêm một thẻ / bỏ mệnh giá”, cùng trạng thái có thể xuất hiện từ nhiều nhánh. Chẳng hạn, khi đếm 40 từ `[10, 20]`, trạng thái đếm `20` từ `[20]` có thể được gọi qua nhánh bỏ thẻ 10 ngay từ đầu, hoặc qua nhánh dùng hai thẻ 10 rồi bỏ thẻ 10. Cache của giải pháp này chỉ tính trạng thái đó một lần.

## 3. Giải pháp 2 — Quy hoạch động một chiều

**Ý tưởng:** `ways[s]` lưu số cách tạo tổng `s` từ các mệnh giá đã xét. Duyệt mệnh giá ngoài và tổng tiền tăng dần bên trong; thứ tự này cho phép dùng lại một mệnh giá nhiều lần mà không đếm các thứ tự thẻ khác nhau thành cách mới.

**Minh họa với 40 từ thẻ 10, 20:** Khởi đầu `ways[0] = 1`. Sau mệnh giá 10, các ô `ways[10], ways[20], ways[30], ways[40]` đều bằng 1. Khi xét mệnh giá 20, cập nhật `ways[20] = 2`, `ways[30] = 2`, `ways[40] = 3`; đáp án là 3.

**Mã giả:**

```text
ways[0..amount] = 0
ways[0] = 1
với mỗi coin tăng dần:
    với subtotal từ coin đến amount:
        ways[subtotal] += ways[subtotal - coin]
trả ways[amount]
```

Độ phức tạp phần quy hoạch động là `O(n * A)` thời gian và `O(A)` bộ nhớ. Mảng tiền được cập nhật theo thứ tự tăng dần để cho phép dùng nhiều thẻ cùng mệnh giá.

## 4. Đo thời gian và số lời gọi

Đo bằng `timeit`, trung bình mỗi lần gọi, với mệnh giá `[1, 2, 5, 10, 20, 50]`. Mỗi ô v1 chạy 100 lần; mỗi ô v2 chạy 1.000 lần. Số lần gọi v1 lấy từ `cache_info()` của hàm đệ quy tương ứng (hits + misses); số cập nhật v2 là số ô được duyệt trong các vòng lặp.

| Số tiền | v1 (giây/gọi) | v2 (giây/gọi) | Lời gọi v1 | Cập nhật v2 |
|---:|---:|---:|---:|---:|
| 50 | 0.000368518 | 0.000011823 | 1.310 | 218 |
| 100 | 0.000818414 | 0.000028550 | 4.789 | 518 |
| 150 | 0.001598568 | 0.000049340 | 10.447 | 818 |
| 200 | 0.002859938 | 0.000068018 | 18.276 | 1.118 |

**Môi trường đo:** Python 3.12.3, Windows 10 x64 (bản dựng 10.0.19045). Số đo có thể thay đổi theo máy và tải hệ thống.

## 5. So sánh và lựa chọn

| Tiêu chí | Giải pháp 1: đệ quy có nhớ | Giải pháp 2: quy hoạch động 1 chiều |
|---|---|---|
| Thời gian (Big-O) | `O(n * A^2)` trong trường hợp tổng quát | `O(n * A)` |
| Bộ nhớ phụ, kể cả call stack (Big-O) | `O(n * A)` cache + `O(n)` stack | `O(A)`, không dùng call stack đệ quy |
| Kết quả đo | Chậm hơn; 0.002860 giây ở 200 | 0.000068 giây ở 200 |
| Dễ đọc, dễ bảo trì | Cần hiểu cache và cách chọn số lượng thẻ theo từng nhánh | Bảng một chiều, vòng lặp trực tiếp, dễ theo dõi |
| Phù hợp với bối cảnh | Tốt hơn đệ quy thuần và stack chỉ sâu theo số mệnh giá, nhưng làm nhiều công việc hơn | Phù hợp nhất cho số tiền lớn; nhanh, ít bộ nhớ và không lo giới hạn đệ quy |

**Lựa chọn:** `pay_ways_message` sử dụng v2. Trong các phép đo, v2 nhanh hơn rõ rệt và có độ phức tạp tốt hơn; bộ nhớ chỉ `O(A)`. Cả hai hàm vẫn được giữ để đối chiếu hai cách triển khai và kiểm tra kết quả.

## 6. Chạy tay: 40 nghìn đồng từ thẻ 10, 20

### Giải pháp 1

Các lời gọi có cache theo thứ tự:

| Lời gọi | Các trạng thái con theo số lượng thẻ hiện tại | Kết quả |
|---|---|---:|
| `ways(0, 40)` — coin 10 | `ways(1,40)`, `ways(1,30)`, `ways(1,20)`, `ways(1,10)`, `ways(1,0)` | 3 |
| `ways(1, 40)` — coin 20 | `ways(2,40)=0`, `ways(2,20)=0`, `ways(2,0)=1` | 1 |
| `ways(1, 30)` — coin 20 | `ways(2,30)=0`, `ways(2,10)=0` | 0 |
| `ways(1, 20)` — coin 20 | `ways(2,20)=0` (đã có cache), `ways(2,0)=1` (đã có cache) | 1 |
| `ways(1, 10)` — coin 20 | `ways(2,10)=0` (đã có cache) | 0 |
| `ways(1, 0)` | Trường hợp cơ sở: còn 0 | 1 |

Tổng: `1 + 0 + 1 + 0 + 1 = 3`. Các bài toán con có số tiền còn lại 0, 10, 20, 30, 40 tại vị trí mệnh giá cuối được cache; trạng thái lặp lại được trả từ cache thay vì tính lại.

### Giải pháp 2

| Bước | Ô được cập nhật | Giá trị sau cập nhật |
|---|---|---|
| Khởi tạo | `ways[0]` | 1 |
| Xét coin 10 | `ways[10]`, `ways[20]`, `ways[30]`, `ways[40]` | 1, 1, 1, 1 |
| Xét coin 20 | `ways[20] += ways[0]`; `ways[30] += ways[10]`; `ways[40] += ways[20]` | 2, 2, 3 |

Đáp án là `ways[40] = 3`: `10+10+10+10`, `10+10+20`, `20+20`.
