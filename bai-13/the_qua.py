"""Đếm số cách ghép thẻ quà tặng để thanh toán trên ví MoMo."""

from functools import lru_cache


def clean_values(values):
    """Lọc trùng và giá trị không dương; O(n^2) thời gian, O(n) bộ nhớ."""
    result = []
    for value in values:
        if value > 0 and value not in result:
            result.append(value)
    result.sort()
    return result


def count_pay_ways_v1(amount, values):
    """Đệ quy có nhớ; O(n * amount^2) thời gian, O(n * amount) bộ nhớ."""
    # Đệ quy có nhớ, lần lượt chọn số thẻ của từng mệnh giá.
    # Thời gian O(n * amount^2), bộ nhớ O(n * amount), call stack O(n).
    if amount < 0:
        return 0
    if amount == 0:
        return 1

    denominations = clean_values(values)

    @lru_cache(maxsize=None)
    def ways(index, remaining):
        if remaining == 0:
            return 1
        if index == len(denominations):
            return 0

        coin = denominations[index]
        total = 0
        for used in range(remaining // coin + 1):
            total += ways(index + 1, remaining - used * coin)
        return total

    return ways(0, amount)


def count_pay_ways_v2(amount, values):
    """Quy hoạch động một chiều; O(n * amount) thời gian, O(amount) bộ nhớ."""
    # Quy hoạch động một chiều: mỗi mệnh giá được xét lần lượt.
    # Thời gian O(n * amount), bộ nhớ O(amount).
    if amount < 0:
        return 0
    if amount == 0:
        return 1

    denominations = clean_values(values)
    ways = [0] * (amount + 1)
    ways[0] = 1

    for coin in denominations:
        for subtotal in range(coin, amount + 1):
            ways[subtotal] += ways[subtotal - coin]

    return ways[amount]


def pay_ways_message(amount, values):
    """Tạo thông báo dùng quy hoạch động; O(n^2 + n * amount) thời gian."""
    if amount <= 0:
        return "Số tiền không hợp lệ."

    denominations = clean_values(values)
    ways = count_pay_ways_v2(amount, denominations)
    if ways == 0:
        return f"Không ghép được {amount} nghìn đồng từ các thẻ hiện có."

    values_text = ", ".join(str(value) for value in denominations)
    return f"Có {ways} cách ghép {amount} nghìn đồng từ các thẻ {values_text}."


if __name__ == "__main__":
    print(pay_ways_message(100, [10, 20, 50]))
    print(pay_ways_message(100, [50, 20, 10, 20]))
    print(pay_ways_message(35, [10, 20]))
    print(pay_ways_message(60, [0, -10, 20, 30]))
    print(pay_ways_message(0, [10, 20]))
    print(pay_ways_message(1000, [1, 2, 5, 10, 20, 50]))
