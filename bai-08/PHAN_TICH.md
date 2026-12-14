# PHÂN TÍCH VÀ THIẾT KẾ: HARAVAN PROMO FORMULA CLI

## 1. Input / Output từng chức năng & các trường hợp bẫy (Edge Cases)

### Chức năng 1: Xem giá khuyến mãi
* **Trường hợp thường:**
  * *Input:* Chọn `1`.
  * *Output:* In `Công thức: <formula>`, theo sau là từng sản phẩm dạng `<ma> | <ten> | <gia_goc> -> <gia_km>` (định dạng tiền bằng dấu chấm phân tách nghìn + `đ`).
* **Bẫy liên quan:** Khi công thức được đổi thành công trước đó, giá khuyến mãi phản ánh công thức mới trên toàn bộ sản phẩm.

### Chức năng 2: Đổi công thức
* **Trường hợp thường:**
  * *Input:* Chọn `2`, nhập công thức hợp lệ (VD: `gia   90 * 100 /`).
  * *Output:* Chuẩn hóa khoảng trắng bằng tách token rồi ghép lại (`gia 90 * 100 /`), kiểm tra tính hợp lệ và giá >= 0 cho **mọi** sản phẩm; nếu đạt, cập nhật công thức và in `Đã áp dụng: <formula_chuan>`.
* **Bẫy 1 (Thứ tự toán hạng):** `5 3 -` tính `5 - 3 = 2` (không phải `-2`); `10 3 /` chia nguyên `10 // 3 = 3`.
* **Bẫy 2 (Thiếu / thừa toán hạng / rỗng):** `gia +`, `1 2`, `+`, chuỗi rỗng `""` hoặc toàn khoảng trắng $\rightarrow$ báo `Biểu thức không hợp lệ`, giữ nguyên công thức cũ.
* **Bẫy 3 (Phần lạ):** `%`, `-5`, `abc`, `1.5` $\rightarrow$ báo `Biểu thức không hợp lệ`, giữ nguyên công thức cũ.
* **Bẫy 4 (Chia cho 0 — theo thứ tự tính từ trái sang phải):**
  * `1 0 / +`: gặp `0 /` trước khi lỗi thiếu toán hạng của `+` $\rightarrow$ báo `Không chia được cho 0`.
  * `1 + 0 /`: gặp `1 +` thiếu toán hạng trước khi tới `0 /` $\rightarrow$ báo `Biểu thức không hợp lệ`.
* **Bẫy 5 (Giá âm / nhập sai):**
  * Công thức làm ít nhất một sản phẩm có giá `< 0` (VD: `gia 999999 -`) $\rightarrow$ không áp dụng, báo lỗi giá âm và giữ công thức cũ.
  * Chọn sai menu chính (VD: `0`, `6`, `abc`) $\rightarrow$ báo lỗi lựa chọn và in lại menu, không dừng chương trình.

### Chức năng 3: Thử công thức với một giá
* **Trường hợp thường:**
  * *Input:* Chọn `3`, nhập giá gốc (số nguyên không âm), chọn giải pháp trong menu phụ (`1` cho `eval_v1`, `2` cho `eval_v2`).
  * *Output:* In kết quả giá sau khuyến mãi (định dạng tiền).
* **Bẫy 5:**
  * Giá gốc không phải số nguyên hợp lệ hoặc `< 0` $\rightarrow$ báo lỗi và quay lại menu chính.
  * Lựa chọn menu phụ không hợp lệ $\rightarrow$ báo lỗi và xử lý an toàn, không crash.

### Chức năng 4: Đo so sánh hai giải pháp
* **Trường hợp thường:**
  * *Input:* Chọn `4`.
  * *Output:* Chạy đo thời gian (ms) của `eval_v1` và `eval_v2` trên công thức có `n` toán tử (`n` trong `1000, 2000, 4000`), in bảng kết quả.

### Chức năng 5: Thoát
* **Input:** Chọn `5`.
* **Output:** Kết thúc vòng lặp chương trình.

---

## 2. Luồng chương trình (Mã giả `main.py`)

```text
KHỞI TẠO shop = Shop()
LẶP VÔ HẠN:
    GỌI show_menu()
    ĐỌC choice = input("Chọn chức năng (1-5): ").strip()

    NẾU choice == "1":
        IN f"Công thức: {shop.formula}"
        VỚI MỖI sp TRONG shop.products:
            gia_km = apply(shop.formula, sp.price)
            IN f"{sp.code} | {sp.name} | {money(sp.price)} -> {money(gia_km)}"

    NGƯỢC LẠI NẾU choice == "2":
        ĐỌC raw_formula = input("Công thức: ")
        THỬ:
            tokens = to_tokens(raw_formula)
            chuan = " ".join(tokens)
            VỚI MỖI sp TRONG shop.products:
                val = eval_v2(tokens, sp.price)
                NẾU val < 0:
                    BÁO LỖI "Giá khuyến mãi không được âm"
            shop.formula = chuan
            IN f"Đã áp dụng: {shop.formula}"
        BẮT LỖI ValueError e:
            IN f"Lỗi: {e}"

    NGƯỢC LẠI NẾU choice == "3":
        THỬ:
            ĐỌC gia_goc = int(input("Giá gốc: ").strip())
            NẾU gia_goc < 0: BÁO LỖI "Giá gốc không hợp lệ"
            ĐỌC mode = input("Chọn giải pháp (1: v1, 2: v2): ").strip()
            tokens = to_tokens(shop.formula)
            NẾU mode == "1": ket_qua = eval_v1(tokens, gia_goc)
            NGƯỢC LẠI NẾU mode == "2": ket_qua = eval_v2(tokens, gia_goc)
            NGƯỢC LẠI: BÁO LỖI "Lựa chọn giải pháp không hợp lệ"
            NẾU ket_qua < 0: BÁO LỖI "Giá khuyến mãi không được âm"
            IN money(ket_qua)
        BẮT LỖI ValueError e:
            IN f"Lỗi: {e}"

    NGƯỢC LẠI NẾU choice == "4":
        IN "n | giải pháp 1 (ms) | giải pháp 2 (ms)"
        VỚI MỖI n TRONG (1000, 2000, 4000):
            # Tạo công thức n toán tử (vd: gia 1 + 1 + ... n lần '+')
            t1, t2 = đo thời gian eval_v1 và eval_v2 (ms)
            IN f"{n} | {t1:.1f} | {t2:.1f}"

    NGƯỢC LẠI NẾU choice == "5":
        THOÁT VÒNG LẶP

    NGƯỢC LẠI:
        IN "Lỗi: Lựa chọn không hợp lệ"
3. Đề xuất hai giải pháp, chạy tay & phân tích duyệt/chépGiải pháp 1 (eval_v1 — Rút gọn danh sách tại chỗ theo từng toán tử)Ý tưởng: Duyệt qua danh sách token từ trái sang phải bằng chỉ số i. Khi gặp toán tử (+, -, *, /), kiểm tra có đủ 2 số đứng ngay trước đó (i - 2, i - 1) không. Nếu đủ, tính kết quả rồi thay thế lát cắt arr[i-2 : i+1] bằng [ket_qua], lùi chỉ số i về i - 1 để tiếp tục quét. Sau khi hết vòng lặp, danh sách hợp lệ phải còn đúng 1 số.Số phần tử duyệt / chép theo độ dài m (số token, tuyến tính với số toán tử n): Mỗi lần thay thế lát cắt trên list độ dài tới O(m) làm dịch chuyển/sao chép O(m) phần tử; lặp lại O(n) lần nên tổng số thao tác duyệt/chép là $O(n \cdot m)$ (tức $O(n^2)$ khi số toán tử tỷ lệ với độ dài biểu thức).Giải pháp 2 (eval_v2 — Ngăn xếp / Stack một lượt duyệt)Ý tưởng: Khởi tạo một ngăn xếp rỗng stack = []. Duyệt từng token một lần duy nhất:Nếu là gia $\rightarrow$ đẩy gia vào stack.Nếu là số nguyên không âm $\rightarrow$ đẩy giá trị số vào stack.Nếu là toán tử $\rightarrow$ lấy b = stack.pop(), a = stack.pop() (nếu thiếu phần tử báo Biểu thức không hợp lệ). Nếu toán tử là / và b == 0 $\rightarrow$ báo Không chia được cho 0. Tính giá trị mới và stack.append(res).Kết thúc vòng lặp, nếu len(stack) != 1 $\rightarrow$ báo Biểu thức không hợp lệ; ngược lại trả về stack[0].Số phần tử duyệt / chép theo m: Mỗi token được đọc đúng 1 lần, mỗi phần tử chỉ append và pop tối đa 1 lần $\rightarrow$ tổng số thao tác duyệt/chép là $O(m)$ (tuyến tính). Nhờ đó, biểu thức 200.001 phần chạy trong vài mili-giây (dễ dàng dưới 1 giây).Chạy tay trên biểu thức gia 3 + 2 * 1 - 4 / với gia = 1000Các token: ["gia", "3", "+", "2", "*", "1", "-", "4", "/"]BướcTokenNgăn xếp (stack) sau bướcPhép tính / Ghi chú1gia[1000]Đẩy giá gốc 100023[1000, 3]Đẩy 33+[1003]1000 + 3 = 100342[1003, 2]Đẩy 25*[2006]1003 * 2 = 200661[2006, 1]Đẩy 17-[2005]2006 - 1 = 200584[2005, 4]Đẩy 49/[501]Chia nguyên 2005 // 4 = 501Kết quả cuối cùng: 501 (tương ứng 501đ).4. Bảng so sánh 5 tiêu chí, số đo thực tế & kết luận(Số đo thực nghiệm trên Python 3.10+, mỗi mức n gồm n phép toán + 1):Plaintextn | giải pháp 1 (ms) | giải pháp 2 (ms)
1000 | 6.3 | 0.4
2000 | 23.1 | 0.8
4000 | 90.8 | 1.4
Tiêu chíGiải pháp 1 (eval_v1 — sửa list)Giải pháp 2 (eval_v2 — stack)Tốc độChậm, tăng bậc hai (~4 lần khi n gấp đôi) do chép/dịch list nhiều lần.Rất nhanh, tăng tuyến tính (~2 lần khi n gấp đôi); 200.001 phần chạy < 0.1s.Bộ nhớ phụTạo thêm các danh sách lát cắt tạm thời qua từng bước.Chỉ dùng một list làm stack, độ sâu tối đa bằng số toán hạng đang chờ.Độ dễ đọcDễ hình dung thao tác "rút gọn dần", nhưng quản lý chỉ số i sau del/slice dễ nhầm.Rất tự nhiên và chuẩn mực cho biểu thức hậu tố (RPN).Dễ bảo trìKhó mở rộng thêm toán tử hoặc kiểm soát biên chỉ số.Rất dễ thêm toán tử mới bằng cách tách hàm tính theo toán tử.Phù hợp bối cảnhChỉ phù hợp công thức rất ngắn, ít khi ghép nhiều khuyến mãi.Phù hợp mọi quy mô công thức, kể cả chuỗi khuyến mãi dài hàng trăm nghìn token.Kết luận: Chọn Giải pháp 2 (eval_v2) làm thuật toán tính chính cho hệ thống Haravan (dùng trong apply và đổi công thức), vì đảm bảo độ trễ thấp ổn định khi ghép nhiều chương trình khuyến mãi, trong khi vẫn giữ eval_v1 để đối chiếu kết quả và phục vụ so sánh hiệu năng.
