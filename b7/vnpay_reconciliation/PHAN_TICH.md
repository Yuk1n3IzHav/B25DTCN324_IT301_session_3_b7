# PHÂN TÍCH – VNPAY RECONCILIATION CLI

## 1. Input / Output

| Chức năng | Input | Output |
|---|---|---|
| 1. Tóm tắt | Hai sổ giao dịch | Số giao dịch và tổng tiền của từng sổ |
| 2. Thêm giao dịch | Sổ đích, mã `VP` + ít nhất 4 chữ số, số tiền nguyên dương | Thêm vào cuối sổ và thông báo; dữ liệu sai báo lỗi, không thêm |
| 3. Đối soát | Hai sổ, lựa chọn giải pháp 1 hoặc 2 | Ba nhóm mã: chỉ hệ thống, chỉ ngân hàng, lệch tiền; mã tăng dần |
| 4. Benchmark | Kích thước `n = 1.000, 2.000, 4.000` | Thời gian hai giải pháp (ms) và tỉ lệ so với lần đo trước |
| 5. Thoát | Lựa chọn 5 | `Đã lưu biên bản đối soát. Tạm biệt!` |

### Trường hợp thường và dữ liệu biên

- Hai sổ mẫu có 5 giao dịch. Kết quả: hệ thống tổng `4.299.000đ`, ngân hàng tổng `3.793.000đ`.
- Thêm giao dịch hợp lệ: chuẩn hóa mã thành chữ hoa, bỏ khoảng trắng đầu/cuối, kiểm tra trùng trong chính sổ được chọn rồi mới thêm.
- Mã không đúng định dạng: báo `Mã giao dịch phải gồm VP và 4 chữ số trở lên`.
- Mã đã tồn tại: báo `Mã <MÃ> đã có trong sổ`.
- Tiền rỗng, không phải chữ số hoặc không dương: báo `Số tiền phải là số nguyên dương`. Sổ không bị thay đổi.
- Hai sổ rỗng: cả ba nhóm đều rỗng. Một sổ rỗng: toàn bộ giao dịch của sổ còn lại thuộc nhóm tương ứng “chỉ có ở”.
- Hai sổ khác thứ tự: đối soát theo mã, không dựa vào vị trí.
- Cùng mã nhưng khác tiền: đưa vào nhóm lệch tiền với cả hai số tiền.
- Đối soát chỉ đọc dữ liệu; không sắp xếp trực tiếp hay sửa hai sổ gốc.
- Chọn sai menu phụ: in `Lựa chọn không hợp lệ.`; chọn sai menu chính: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 2. Luồng chương trình

1. Tạo hai sổ mẫu bằng `make_books()`.
2. Hiển thị menu chính trong vòng lặp.
3. Lựa chọn 1: gọi `summary()` cho từng sổ và in số lượng, tổng tiền.
4. Lựa chọn 2: chọn sổ, nhập mã và tiền; gọi `add_tx()`, bắt `ValueError` để chương trình tiếp tục.
5. Lựa chọn 3: chọn giải pháp, gọi hàm đối soát tương ứng rồi in ba nhóm.
6. Lựa chọn 4: gọi `benchmark((1000, 2000, 4000))`, in thời gian và tỉ lệ.
7. Lựa chọn 5: in thông báo kết thúc và thoát.

## 3. Hai giải pháp đối soát

Dữ liệu mẫu:

- Hệ thống: `VP1001`, `VP1002`, `VP1003`, `VP1005`, `VP1006`.
- Ngân hàng: `VP1006`, `VP1001`, `VP1003`, `VP1004`, `VP1002`.

Kết quả của cả hai giải pháp:

- Chỉ hệ thống: `VP1005`.
- Chỉ ngân hàng: `VP1004`.
- Lệch tiền: `VP1003` – hệ thống `89.000đ`, ngân hàng `98.000đ`.

### Giải pháp 1 – Tìm kiếm tuần tự

**Ý tưởng:** Với mỗi giao dịch ở sổ hệ thống, duyệt toàn bộ sổ ngân hàng để tìm mã trùng. Nếu tìm thấy thì so tiền; nếu không thấy thì ghi nhận mã chỉ có ở hệ thống. Sau đó duyệt ngược để tìm mã chỉ có ở ngân hàng. Cuối cùng sắp xếp ba nhóm theo mã.

**Mã giả:**

```text
only_system, only_bank, different = các danh sách rỗng
for mỗi giao dịch S trong system:
    tìm mã S trong bank bằng vòng lặp
    nếu không thấy: thêm mã vào only_system
    nếu thấy và tiền khác: thêm (mã, tiền_system, tiền_bank)
for mỗi giao dịch B trong bank:
    tìm mã B trong system bằng vòng lặp
    nếu không thấy: thêm mã vào only_bank
sắp xếp ba danh sách theo mã
trả về ba danh sách
```

### Giải pháp 2 – Sắp xếp và hai con trỏ

**Ý tưởng:** Tạo hai bản sao gồm mã và tiền, sắp xếp mỗi bản sao theo mã. Dùng hai con trỏ `i`, `j` đi qua hai danh sách đã sắp xếp. Mã nhỏ hơn thuộc riêng sổ đó; mã bằng nhau thì so sánh tiền và tăng cả hai con trỏ. Phần tử còn lại ở cuối thuộc riêng sổ tương ứng.

**Minh họa:** Sau khi sắp xếp, hai sổ mẫu được so sánh theo thứ tự mã:

```text
Hệ thống: VP1001  VP1002  VP1003  VP1005  VP1006
Ngân hàng:VP1001  VP1002  VP1003  VP1004  VP1006
          =       =       lệch    <       =
```

Tại `VP1004`, con trỏ ngân hàng tiến; `VP1005` sau đó được nhận diện là chỉ có ở hệ thống. Kết quả cuối cùng giống giải pháp 1.

**Mã giả:**

```text
S = bản sao system, sắp xếp theo mã
B = bản sao bank, sắp xếp theo mã
i = j = 0
while i < len(S) và j < len(B):
    nếu S[i].mã < B[j].mã: thêm mã S[i] vào only_system; i += 1
    nếu S[i].mã > B[j].mã: thêm mã B[j] vào only_bank; j += 1
    nếu hai mã bằng nhau:
        nếu tiền khác: thêm thông tin lệch tiền
        i += 1; j += 1
thêm phần còn lại của S vào only_system
thêm phần còn lại của B vào only_bank
trả về ba danh sách
```

## 4. Phân tích độ phức tạp và lựa chọn

Gọi `n` là số giao dịch hệ thống, `m` là số giao dịch ngân hàng.

| Tiêu chí | Giải pháp 1 – tìm kiếm tuần tự | Giải pháp 2 – sắp xếp + hai con trỏ |
|---|---|---|
| Tốc độ | `O(n × m)`; chậm nhanh chóng khi dữ liệu tăng | `O(n log n + m log m)`; phù hợp dữ liệu lớn |
| Bộ nhớ phụ | `O(n + m)` cho các danh sách kết quả | `O(n + m)` cho bản sao đã sắp xếp và kết quả |
| Độ dễ đọc | Dễ hiểu, gần với cách đối chiếu thủ công | Cần hiểu sắp xếp và kỹ thuật hai con trỏ |
| Dễ bảo trì | Logic đơn giản nhưng vòng lặp lồng nhau khó đáp ứng tải lớn | Các bước rõ ràng; có thể kiểm tra từng con trỏ |
| Phù hợp bối cảnh | Chỉ phù hợp sổ nhỏ, kiểm tra đơn giản | Phù hợp đối soát cuối ngày và ngày sale |

### Số đo thực nghiệm

Đo bằng `timeit`, tạo dữ liệu giả lập trước khi bắt đầu đo, mỗi kích thước chạy 3 lần và lấy thời gian trung bình một lần. Môi trường thực nghiệm: Python 3.13.5 trong môi trường chạy bài; số đo có thể khác trên máy cá nhân.

| n | Giải pháp 1 (ms) | Tỉ lệ | Giải pháp 2 (ms) | Tỉ lệ |
|---:|---:|---:|---:|---:|
| 1.000 | 22,55 | – | 0,71 | – |
| 2.000 | 87,71 | x3,9 | 1,62 | x2,3 |
| 4.000 | 372,30 | x4,2 | 2,69 | x1,7 |

**Lựa chọn:** Dùng giải pháp 2 cho ngày sale. Khi kích thước tăng gấp đôi, giải pháp 1 tăng thời gian xấp xỉ 4 lần do độ phức tạp gần bậc hai; giải pháp 2 tăng thấp hơn nhiều. Giải pháp 2 cũng không sửa hai sổ gốc vì chỉ sắp xếp bản sao. Đáp ứng kiểm tra 100.000 giao dịch trong giới hạn 2 giây trên môi trường kiểm tra.
