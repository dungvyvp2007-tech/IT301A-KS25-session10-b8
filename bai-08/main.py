"""Chương trình menu dòng lệnh công thức khuyến mãi Haravan. Chạy: python main.py"""
from cong_thuc import Shop, money, eval_v1, eval_v2, set_formula, promo_prices, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HARAVAN - CÔNG THỨC KHUYẾN MÃI =====")
    print("1. Xem giá khuyến mãi")
    print("2. Đổi công thức")
    print("3. Thử công thức với một giá")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def _handle_view(shop):
    """Chức năng 1: In công thức hiện tại và bảng giá khuyến mãi từng sản phẩm."""
    print(f"Công thức: {shop.formula}")
    for code, name, base_price, promo_price in promo_prices(shop):
        print(f"{code} | {name} | {money(base_price)} -> {money(promo_price)}")


def _handle_set_formula(shop):
    """Chức năng 2: Đọc công thức mới và áp dụng nếu hợp lệ và không âm."""
    raw_formula = input("Công thức: ")
    applied = set_formula(shop, raw_formula)
    print(f"Đã áp dụng: {applied}")


def _handle_try_price(shop):
    """Chức năng 3: Thử công thức hiện tại với một mức giá qua menu phụ chọn giải pháp."""
    raw_price = input("Giá gốc: ").strip()
    if not raw_price.isdigit():
        raise ValueError("Biểu thức không hợp lệ")
    price = int(raw_price)

    print("1. Giải pháp 1")
    print("2. Giải pháp 2")
    solver_choice = input("Chọn giải pháp (1-2): ").strip()

    if solver_choice == "1":
        result = eval_v1(shop.formula, price)
    elif solver_choice == "2":
        result = eval_v2(shop.formula, price)
    else:
        raise ValueError("Biểu thức không hợp lệ")

    print(f"Giá khuyến mãi: {money(result)}")


def _handle_benchmark():
    """Chức năng 4: Đo và in bảng so sánh hai giải pháp."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms_1, ms_2 in rows:
        print(f"{n} | {ms_1:.1f} | {ms_2:.1f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shop = Shop()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        try:
            if choice == "1":
                _handle_view(shop)
            elif choice == "2":
                _handle_set_formula(shop)
            elif choice == "3":
                _handle_try_price(shop)
            elif choice == "4":
                _handle_benchmark()
            elif choice == "5":
                break
            else:
                raise ValueError("Biểu thức không hợp lệ")
        except ValueError as exc:
            print(f"Lỗi: {exc}")


if __name__ == "__main__":
    main()
