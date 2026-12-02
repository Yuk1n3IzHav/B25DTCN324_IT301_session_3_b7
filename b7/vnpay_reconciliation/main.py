"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""
from doi_soat import make_books, money, add_tx, summary, reconcile_v1, reconcile_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát; nhóm rỗng in '(không có)'."""
    only_system, only_bank, different = result
    system_text = ", ".join(only_system) if only_system else "(không có)"
    bank_text = ", ".join(only_bank) if only_bank else "(không có)"
    different_text = ", ".join(
        f"{code} hệ thống {money(system_amount)}, ngân hàng {money(bank_amount)}"
        for code, system_amount, bank_amount in different
    ) if different else "(không có)"
    print(f"Chỉ có ở hệ thống: {system_text}")
    print(f"Chỉ có ở ngân hàng: {bank_text}")
    print(f"Lệch số tiền: {different_text}")


def add_menu(system, bank):
    """Menu phụ thêm giao dịch vào một trong hai sổ."""
    print("1. Sổ hệ thống  2. Sao kê ngân hàng")
    choice = input("Chọn sổ: ").strip()
    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code = input("Nhập mã giao dịch: ")
    amount = input("Nhập số tiền: ")
    try:
        transaction = add_tx(book, code, amount)
        print(f"Đã thêm {transaction[0]} {money(transaction[1])}. Sổ có {len(book)} giao dịch.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def reconcile_menu(system, bank):
    """Menu phụ chọn một trong hai giải pháp đối soát."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice == "1":
        result = reconcile_v1(system, bank)
    elif choice == "2":
        result = reconcile_v2(system, bank)
    else:
        print("Lựa chọn không hợp lệ.")
        return
    print_result(result)


def benchmark_menu():
    """In bảng so sánh thời gian và tỉ lệ tăng khi kích thước tăng."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    previous_v1 = None
    previous_v2 = None
    for n, time_v1, time_v2 in rows:
        first = f"{time_v1:.1f}"
        second = f"{time_v2:.1f}"
        if previous_v1 is not None:
            first += f" (x{time_v1 / previous_v1:.1f})"
            second += f" (x{time_v2 / previous_v2:.1f})"
        print(f"{n} | {first} | {second}")
        previous_v1 = time_v1
        previous_v2 = time_v2


def main():
    """Vòng lặp menu chính; lỗi nhập liệu không làm dừng chương trình."""
    system, bank = make_books()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if choice == "1":
            system_count, system_total = summary(system)
            bank_count, bank_total = summary(bank)
            print(f"Hệ thống: {system_count} giao dịch, tổng {money(system_total)}")
            print(f"Ngân hàng: {bank_count} giao dịch, tổng {money(bank_total)}")
        elif choice == "2":
            try:
                add_menu(system, bank)
            except EOFError:
                break
        elif choice == "3":
            try:
                reconcile_menu(system, bank)
            except EOFError:
                break
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
