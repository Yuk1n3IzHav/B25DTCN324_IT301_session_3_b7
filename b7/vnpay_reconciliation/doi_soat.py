"""Nghiệp vụ đối soát giao dịch cuối ngày giữa VNPAY và sao kê ngân hàng.

Mỗi giao dịch có dạng [mã giao dịch, số tiền (đồng)].
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = str(code_text).strip().upper()
    amount_value = str(amount_text).strip()

    # Mã phải bắt đầu bằng VP và theo sau ít nhất bốn chữ số.
    if len(code) < 6 or code[:2] != "VP" or not code[2:].isdigit():
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    for transaction in book:
        if transaction[0].upper() == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    # Chỉ chấp nhận chuỗi chữ số biểu diễn số nguyên dương.
    if not amount_value.isdigit() or int(amount_value) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    transaction = [code, int(amount_value)]
    book.append(transaction)
    return transaction


def summary(book):
    """Trả về (số giao dịch, tổng tiền)."""
    total = 0
    for transaction in book:
        total += transaction[1]
    return len(book), total


def reconcile_v1(system, bank):
    """Đối soát bằng cách tìm kiếm tuần tự từng mã ở sổ còn lại.
    Trả về ba nhóm đã sắp xếp tăng dần; không thay đổi hai sổ đầu vào.
    """
    only_system = []
    only_bank = []
    different = []

    # Với mỗi giao dịch hệ thống, quét sổ ngân hàng để tìm mã tương ứng.
    for system_tx in system:
        found = False
        for bank_tx in bank:
            if system_tx[0] == bank_tx[0]:
                found = True
                if system_tx[1] != bank_tx[1]:
                    different.append((system_tx[0], system_tx[1], bank_tx[1]))
                break
        if not found:
            only_system.append(system_tx[0])

    # Quét ngược chiều để tìm giao dịch chỉ có ở ngân hàng.
    for bank_tx in bank:
        found = False
        for system_tx in system:
            if bank_tx[0] == system_tx[0]:
                found = True
                break
        if not found:
            only_bank.append(bank_tx[0])

    only_system.sort()
    only_bank.sort()
    different.sort(key=lambda item: item[0])
    return only_system, only_bank, different


def reconcile_v2(system, bank):
    """Đối soát bằng hai bản sao đã sắp xếp và kỹ thuật hai con trỏ.
    Độ phức tạp O((n + m) log(n + m)); không thay đổi hai sổ đầu vào.
    """
    # Sao chép từng giao dịch để việc sắp xếp không tác động sổ kiểm toán.
    sorted_system = sorted((tx[0], tx[1]) for tx in system)
    sorted_bank = sorted((tx[0], tx[1]) for tx in bank)

    only_system = []
    only_bank = []
    different = []
    i = 0
    j = 0

    # Mỗi vòng lặp tiến ít nhất một con trỏ, nên mỗi phần tử chỉ được xét một lần.
    while i < len(sorted_system) and j < len(sorted_bank):
        system_code, system_amount = sorted_system[i]
        bank_code, bank_amount = sorted_bank[j]

        if system_code < bank_code:
            only_system.append(system_code)
            i += 1
        elif system_code > bank_code:
            only_bank.append(bank_code)
            j += 1
        else:
            if system_amount != bank_amount:
                different.append((system_code, system_amount, bank_amount))
            i += 1
            j += 1

    # Thu nhận phần còn lại của sổ dài hơn.
    while i < len(sorted_system):
        only_system.append(sorted_system[i][0])
        i += 1
    while j < len(sorted_bank):
        only_bank.append(sorted_bank[j][0])
        j += 1

    return only_system, only_bank, different


def benchmark(sizes, number=1):
    """Đo thời gian (ms) một lần đối soát cho từng kích thước."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        # Dữ liệu được tạo ngoài vùng đo để chỉ đo thuật toán đối soát.
        time_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        time_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, time_v1, time_v2))
    return rows
