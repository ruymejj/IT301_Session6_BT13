"""Tìm khung giờ cao điểm của một quận cho đội tài xế GrabBike."""


def busiest_window_v1(trips, k):
    """Bộ (giờ bắt đầu, tổng số chuyến) của k giờ liên tiếp có nhiều chuyến nhất; bằng nhau lấy khung sớm nhất; k <= 0 hoặc k > len(trips) trả None.

    Giải pháp 1 — vét cạn: với mỗi giờ bắt đầu, cộng lại k giờ của khung đó.
    Thời gian O((n - k + 1) * k), bộ nhớ phụ O(k) cho lát cắt tạm.
    """
    hour_count = len(trips)
    if k <= 0 or k > hour_count:
        return None

    best_start, best_total = 0, None
    for start in range(hour_count - k + 1):
        window_total = sum(trips[start:start + k])
        # Dấu > (không phải >=) giữ khung sớm hơn khi hai khung bằng nhau.
        if best_total is None or window_total > best_total:
            best_start, best_total = start, window_total
    return best_start, best_total


def busiest_window_v2(trips, k):
    """Cùng kết quả với busiest_window_v1, cài theo giải pháp thứ hai.

    Giải pháp 2 — cửa sổ trượt: tính tổng khung đầu tiên một lần, rồi mỗi lần
    trượt sang phải một giờ thì cộng giờ mới vào và trừ giờ vừa rời khỏi khung.
    Thời gian O(n), bộ nhớ phụ O(1).
    """
    hour_count = len(trips)
    if k <= 0 or k > hour_count:
        return None

    window_total = 0
    for hour in range(k):
        window_total += trips[hour]

    best_start, best_total = 0, window_total
    for new_hour in range(k, hour_count):
        window_total += trips[new_hour] - trips[new_hour - k]
        # Dấu > (không phải >=) giữ khung sớm hơn khi hai khung bằng nhau.
        if window_total > best_total:
            best_start, best_total = new_hour - k + 1, window_total
    return best_start, best_total


def window_message(trips, k):
    """Thông báo cho đội tài xế, dùng giải pháp đã chọn.

    Dùng busiest_window_v2 (cửa sổ trượt): O(n) thời gian, O(1) bộ nhớ phụ,
    đủ nhanh cho dữ liệu 20 năm. Kiểm tra k trước để chọn đúng thông báo lỗi.
    """
    if k <= 0:
        return "Độ dài khung giờ phải lớn hơn 0."
    if k > len(trips):
        return f"Chưa đủ dữ liệu: cần ít nhất {k} giờ."

    start, total = busiest_window_v2(trips, k)
    end = start + k - 1
    return f"Cao điểm {k} giờ: từ giờ thứ {start} đến giờ thứ {end}, {total} chuyến."


if __name__ == "__main__":
    day = [12, 8, 5, 4, 6, 20, 45, 60, 38, 25, 30, 41, 50, 33, 28, 31, 47, 66, 58, 40, 27, 22, 18, 15]
    print(window_message(day, 3))
    print(window_message(day, 1))
    print(window_message([5, 9, 9, 5], 2))
    print(window_message(day[:2], 3))
    print(window_message(day, 0))
    year = [(h * 37) % 101 for h in range(24 * 365 * 20)]
    print(window_message(year, 1000))
