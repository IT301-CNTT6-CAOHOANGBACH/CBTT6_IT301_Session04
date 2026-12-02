# Phân tích và thiết kế: báo cáo chi tiêu theo cây danh mục

# Phân tích và thiết kế: báo cáo chi tiêu theo cây danh mục

## 1. Input / Output

Một danh mục có dạng `(tên, list phần tử)`. Phần tử là một số tiền hoặc
một danh mục con cùng dạng. Số âm là khoản hoàn tiền.

| Hàm | Đầu vào | Kết quả |
|---|---|---|
| `category_total(category)` | Một danh mục | Số tiền tổng hợp gồm các giao dịch trực tiếp và mọi danh mục con. Danh mục rỗng trả `0`; số âm được cộng nên làm giảm tổng. |
| `report_lines(category, level=0)` | Một danh mục và mức thụt lề | List chuỗi, mỗi danh mục một dòng; mỗi cấp thêm hai dấu cách. Danh mục cha đứng trước các con theo thứ tự trong list. Danh mục rỗng vẫn có dòng tổng `0đ`. |
| `find_path(category, name)` | Cây và tên cần tìm | Đường dẫn `Gốc > ... > Tên` đến lần khớp đầu tiên theo thứ tự duyệt trước; so sánh sau `normalize`. Không tìm thấy trả `None`. |
| `category_report(category)` | Một danh mục | Các dòng của `report_lines` nối bằng `\n`. |

Với dữ liệu tháng 6, `category_total` trả `985000`, báo cáo có 8 dòng và
`find_path(june, " xe  ÔM ")` trả `Tháng 6 > Di chuyển > Xe ôm`. Hoàn tiền
`-30000` làm tổng cà phê thành `45000`; danh mục `Giải trí` rỗng vẫn được
in với `0đ`. Tên trùng được xử lý theo thứ tự duyệt: ví dụ `Phí` trong nhánh
`A` được chọn trước `Phí` ở nhánh kế tiếp.

## 2. Ba câu hỏi kiểm tra đệ quy và độ sâu call stack

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `category_total` | Danh mục không có phần tử trả tổng khởi đầu `0`. | Cộng từng số tiền với tổng trả về của từng danh mục con. | Mỗi lời gọi nhận danh mục con nhỏ hơn một cấp; lá không còn danh mục con. | `D` lời gọi theo chuỗi danh mục sâu nhất. |
| `report_lines` | Danh mục không có con chỉ tạo dòng của chính nó. | Tạo dòng của cha, rồi nối lần lượt các dòng từ từng con. | Mỗi lời gọi xử lý một con ở cấp dưới; cuối cùng đến danh mục lá. | `D` lời gọi khi tạo báo cáo cho cây sâu `D` cấp. |
| `find_path` | Tên hiện tại khớp thì trả tên; lá không khớp trả `None`. | Tìm con lần lượt; kết quả tìm được được ghép thêm tên cha và trả lên. | Mỗi lời gọi đi xuống một danh mục con; nếu không khớp thì duyệt hữu hạn các con rồi kết thúc. | `D` lời gọi theo nhánh sâu nhất. |
| `category_report` | Không tự đệ quy. | Ghép list dòng bằng ký tự xuống dòng. | Không áp dụng. | Một lời gọi; độ sâu phụ thuộc `report_lines`. |

Ở đây `D` là số danh mục trên nhánh sâu nhất. Với giới hạn 300 cấp và giới
hạn đệ quy Python mặc định thường lớn hơn 300, ba hàm đệ quy không vượt giới
hạn. `report_lines` gọi `category_total` trước khi đệ quy xuống từng con, nên
hai phép duyệt không tạo thành hai chuỗi đệ quy lồng nhau có tổng độ sâu gấp
đôi: mức sâu nhất vẫn tỷ lệ với `D`.

## 3. Cây danh mục tháng 6 và thứ tự gọi `report_lines`

```text
Tháng 6 (985.000đ)
├── Ăn uống (250.000đ)
│   └── Cà phê (45.000đ)
├── Di chuyển (165.000đ)
│   ├── Xe ôm (65.000đ)
│   └── Xăng (100.000đ)
├── Hóa đơn (570.000đ)
└── Giải trí (0đ)
```

Thứ tự lời gọi `report_lines` cho các danh mục (đánh số theo thứ tự vào hàm):

1. `Tháng 6`
2. `Ăn uống`
3. `Cà phê`
4. `Di chuyển`
5. `Xe ôm`
6. `Xăng`
7. `Hóa đơn`
8. `Giải trí`

Hàm thêm dòng của danh mục hiện tại trước, sau đó duyệt list từ trái sang
phải và gọi đệ quy ngay khi gặp một danh mục con. Vì thế đây là duyệt tiền tự
(pre-order) và thứ tự các dòng trong báo cáo giống đúng thứ tự lời gọi.
Các số tiền trực tiếp không sinh lời gọi riêng.

## 4. Giá trị trả về của `find_path` được truyền lên thế nào

Mỗi tầng trước hết so sánh tên danh mục hiện tại sau `normalize`. Nếu trùng,
hàm trả tên đó ngay. Nếu chưa trùng, hàm gọi `find_path` lần lượt cho từng
danh mục con. Con không tìm thấy trả `None`; cha nhận `None` thì tiếp tục
thử con kế tiếp. Khi một con trả về đường dẫn khác `None`, cha lập tức thêm
tên mình ở đầu (`Tên cha > kết quả con`) và trả kết quả đó lên tầng trên,
không duyệt các nhánh sau. Nếu mọi con đều trả `None`, tầng hiện tại cũng trả
`None`. Cách này vừa giữ đường dẫn đầy đủ vừa chọn kết quả đầu tiên theo thứ
tự báo cáo.

## 5. Độ phức tạp

Gọi `N` là tổng số phần tử trong các list (giao dịch và tham chiếu danh mục
con) và `D` là số cấp danh mục tối đa.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `category_total` | `O(N)`: mỗi phần tử được thăm một lần. | `O(D)` cho call stack. |
| `report_lines` | `O(ND)` trong trường hợp xấu vì tính lại tổng cho mỗi danh mục; phần tạo dòng là `O(S)` với `S` là tổng độ dài kết quả. | `O(D + S)`: call stack và các dòng kết quả. |
| `find_path` | Tốt nhất `O(D)` nếu gặp ngay trên một nhánh; xấu nhất `O(N)`. | `O(D)` cho call stack và đường dẫn được ghép. |
| `category_report` | Cùng bậc với `report_lines`, cộng thêm `O(S)` để nối chuỗi. | `O(D + S)` cho list dòng và chuỗi kết quả. |

Với cây sâu `D` cấp, mỗi cấp chỉ có một danh mục và có một giao dịch trực
tiếp, `report_lines` tính tổng ở mọi cấp. Giao dịch tại cấp 1 được cộng vào
1 tổng, giao dịch cấp 2 vào 2 tổng, ..., giao dịch cấp D vào D tổng. Tổng số
lượt cộng là `1 + 2 + ... + D = D(D + 1) / 2`, tức `O(D²)`. Đặc biệt, một
giao dịch ở lá được cộng lại `D` lần.

Có thể giảm lặp bằng một phép duyệt hậu tự (post-order) duy nhất: hàm phụ trả
về tổng của từng danh mục, đồng thời lưu/tạo các dòng báo cáo sau khi đã biết
tổng của con. Cách này tính mỗi phần tử một lần, cho thời gian `O(N + S)`;
đổi lại hàm phụ cần quản lý kết quả tổng và thứ tự dòng.

## Nghiên cứu mở rộng

JSON (JavaScript Object Notation) là định dạng văn bản dùng để trao đổi dữ liệu có cấu trúc. Object JSON dùng `{}` với các cặp khóa-giá trị, còn array dùng `[]`; vì vậy có thể biểu diễn cây bằng object `{ "name": ..., "items": [...] }` lồng trong `items`. JSON không có kiểu tuple riêng: array JSON được `json.loads` chuyển thành `list` trong Python, nên chương trình phải đổi từng object danh mục sang tuple `(name, list)` theo cấu trúc mà bài chính sử dụng.

`json.loads(text)` phân tích chuỗi JSON thành các giá trị Python (object thành `dict`, array thành `list`, chuỗi thành `str`, số thành kiểu số và `null` thành `None`). Ngược lại, `json.dumps(value)` chuyển giá trị Python tương thích thành chuỗi JSON; tuple được tuần tự hóa như array nên khi đọc lại sẽ thành list, không khôi phục thành tuple.

Trong [nghien_cuu.py](./nghien_cuu.py), `JULY_JSON` mô tả danh mục tháng 7 với các danh mục con, số tiền hoàn lại âm và một danh mục rỗng. `convert_category` đi qua từng phần tử: object danh mục được đổi tiếp bằng lời gọi đệ quy, còn số tiền được giữ nguyên. Sau khi đổi, `category_report` in báo cáo theo cùng định dạng của bài chính.

Để tự kiểm chứng, hãy chạy `python nghien_cuu.py` sau khi hoàn thành các hàm của bài chính; đối chiếu tổng tháng 7 là `251.000đ` (Ăn uống `185.000đ` và Di chuyển `66.000đ`), dòng hoàn tiền của Cà phê được tính trừ, và danh mục Giải trí xuất hiện với `0đ`. Có thể thử `json.dumps(json_tree)` rồi `json.loads(...)` để quan sát việc array trở thành list. Phần nghiên cứu này có AI hỗ trợ; cần tự chạy và xác nhận kết quả trên máy trước khi nộp.

Nguồn tham khảo:

1. Python Software Foundation, tài liệu chính thức về module `json`, gồm `loads`, `dumps` và bảng chuyển đổi JSON/Python: https://docs.python.org/3/library/json.html
2. Python Software Foundation, hướng dẫn cấu trúc dữ liệu về list: https://docs.python.org/3/tutorial/datastructures.html
