"""Nghiệp vụ công thức giá khuyến mãi dạng hậu tố trên Haravan.

Công thức viết dạng hậu tố (toán tử đứng sau hai toán hạng, không cần ngoặc), các phần cách nhau bằng khoảng trắng:
số nguyên không âm, biến gia (giá gốc), toán tử + - * / (/ là chia lấy phần nguyên //).
Ví dụ "gia 90 * 100 /" là giảm 10%; "gia 20000 -" là giảm 20.000đ.
"""
import timeit

OPS = ("+", "-", "*", "/")
INVALID = "Biểu thức không hợp lệ"
DIV_ZERO = "Không chia được cho 0"


def to_tokens(text, price):
    """Có sẵn. Tách công thức thành list: số (int) hoặc toán tử (str); gia thay bằng price. Phần lạ hoặc công thức trống báo
    ValueError(INVALID)."""
    parts = text.split()
    if not parts:
        raise ValueError(INVALID)
    tokens = []
    for part in parts:
        if part == "gia":
            tokens.append(price)
        elif part.isdigit():
            tokens.append(int(part))
        elif part in OPS:
            tokens.append(part)
        else:
            raise ValueError(INVALID)
    return tokens


def apply(op, a, b):
    """Có sẵn. a op b; chia cho 0 báo ValueError(DIV_ZERO)."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if b == 0:
        raise ValueError(DIV_ZERO)
    return a // b


def eval_v1(text, price):
    """Giải pháp 1. Giá trị công thức với gia = price. Lỗi: ValueError(INVALID) khi phần lạ, thiếu toán hạng, thừa toán hạng;
    ValueError(DIV_ZERO) khi chia cho 0 (xét theo thứ tự tính từ trái sang phải). Không làm đổi gì ngoài biến cục bộ."""
    if not isinstance(text, str):
        raise ValueError(INVALID)

    # Tách token trước để bắt lỗi phần lạ hoặc biểu thức rỗng
    items = to_tokens(text, price)
    idx = 0

    while idx < len(items):
        token = items[idx]
        if isinstance(token, str) and token in OPS:
            # Cần đúng hai giá trị số đứng ngay trước toán tử
            if idx < 2 or isinstance(items[idx - 2], str) or isinstance(items[idx - 1], str):
                raise ValueError(INVALID)

            left_val = items[idx - 2]
            right_val = items[idx - 1]
            result = apply(token, left_val, right_val)

            # Thay thế lát cắt [idx-2 : idx+1] bằng kết quả mới và lùi chỉ số về vị trí mới
            items[idx - 2 : idx + 1] = [result]
            idx -= 1
        else:
            idx += 1

    # Biểu thức hợp lệ phải rút gọn còn duy nhất 1 giá trị số
    if len(items) != 1 or isinstance(items[0], str):
        raise ValueError(INVALID)

    return items[0]


def eval_v2(text, price):
    """Giải pháp 2: cùng kết quả, cùng lỗi, cách làm khác, nhanh hơn rõ rệt; công thức 200.001 phần trong 1 giây."""
    if not isinstance(text, str):
        raise ValueError(INVALID)

    tokens = to_tokens(text, price)
    stack = []

    for token in tokens:
        if isinstance(token, str) and token in OPS:
            if len(stack) < 2:
                raise ValueError(INVALID)
            right_val = stack.pop()
            left_val = stack.pop()
            stack.append(apply(token, left_val, right_val))
        else:
            stack.append(token)

    if len(stack) != 1:
        raise ValueError(INVALID)

    return stack[0]


class Shop:
    """Có sẵn. Sản phẩm (mã, tên, giá gốc) và công thức đang áp dụng."""

    def __init__(self):
        self.products = [("SP01", "Áo thun", 250000), ("SP02", "Quần jean", 480000), ("SP03", "Mũ lưỡi trai", 120000)]
        self.formula = "gia"


def money(value):
    """Có sẵn. 225000 -> "225.000đ"."""
    return ("-" if value < 0 else "") + f"{abs(value):,}".replace(",", ".") + "đ"


def set_formula(shop, text):
    """Đổi công thức (bỏ khoảng trắng thừa): phải tính được (eval_v2) cho mọi sản phẩm và không ra giá âm, không thì báo lỗi của
    eval_v2 hoặc ValueError("Giá sau khuyến mãi của <mã> bị âm") (sản phẩm đầu tiên bị âm) và giữ công thức cũ. Trả về công thức."""
    if not isinstance(text, str):
        raise ValueError(INVALID)

    parts = text.split()
    if not parts:
        raise ValueError(INVALID)
    normalized = " ".join(parts)

    # Kiểm tra trước trên toàn bộ sản phẩm; nếu có lỗi thì giữ nguyên shop.formula
    for code, _, base_price in shop.products:
        promo_val = eval_v2(normalized, base_price)
        if promo_val < 0:
            raise ValueError(f"Giá sau khuyến mãi của {code} bị âm")

    shop.formula = normalized
    return shop.formula


def promo_prices(shop):
    """List (mã, tên, giá gốc, giá khuyến mãi) theo công thức hiện tại."""
    result = []
    for code, name, base_price in shop.products:
        promo_val = eval_v2(shop.formula, base_price)
        result.append((code, name, base_price, promo_val))
    return result


def benchmark(sizes):
    """Với từng n: công thức "gia" + n lần " 1 +"; đo (ms) eval_v1 và eval_v2 với giá 100. Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    test_price = 100

    for n in sizes:
        formula = "gia" + (" 1 +" * n)

        t0 = timeit.default_timer()
        eval_v1(formula, test_price)
        ms_v1 = (timeit.default_timer() - t0) * 1000.0

        t0 = timeit.default_timer()
        eval_v2(formula, test_price)
        ms_v2 = (timeit.default_timer() - t0) * 1000.0

        rows.append((n, ms_v1, ms_v2))

    return rows
