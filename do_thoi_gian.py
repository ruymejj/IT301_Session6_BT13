"""Đo thời gian (timeit) và đếm số phép cộng/trừ của hai giải pháp.

Chạy: python do_thoi_gian.py
"""

import platform
import timeit

from gio_cao_diem import busiest_window_v1, busiest_window_v2


def count_ops_v1(trips, k):
    """Bản sao của giải pháp 1 có biến đếm: cộng k số cần k - 1 phép cộng."""
    op_count = 0
    best_start, best_total = 0, None
    for start in range(len(trips) - k + 1):
        window_total = trips[start]
        for hour in range(start + 1, start + k):
            window_total += trips[hour]
            op_count += 1
        if best_total is None or window_total > best_total:
            best_start, best_total = start, window_total
    return (best_start, best_total), op_count


def count_ops_v2(trips, k):
    """Bản sao của giải pháp 2 có biến đếm: mỗi lần trượt 1 phép cộng + 1 phép trừ."""
    op_count = 0
    window_total = trips[0]
    for hour in range(1, k):
        window_total += trips[hour]
        op_count += 1
    best_start, best_total = 0, window_total
    for new_hour in range(k, len(trips)):
        window_total += trips[new_hour] - trips[new_hour - k]
        op_count += 2
        if window_total > best_total:
            best_start, best_total = new_hour - k + 1, window_total
    return (best_start, best_total), op_count


def make_data(hour_count):
    return [(h * 37) % 101 for h in range(hour_count)]


def main():
    print(f"Python {platform.python_version()} — {platform.platform()} — {platform.machine()}")
    print("| n | k | GP1 (giây) | GP2 (giây) | Số phép cộng/trừ GP1 | Số phép cộng/trừ GP2 |")
    print("|---|---|---|---|---|---|")
    for k in (100, 1000):
        for hour_count in (20_000, 40_000, 80_000):
            trips = make_data(hour_count)
            # Lấy thời gian nhỏ nhất trong 5 lần đo (mỗi lần gọi hàm 1 lần) để giảm nhiễu.
            time_v1 = min(timeit.repeat(lambda: busiest_window_v1(trips, k), number=1, repeat=5))
            time_v2 = min(timeit.repeat(lambda: busiest_window_v2(trips, k), number=1, repeat=5))
            result_v1, ops_v1 = count_ops_v1(trips, k)
            result_v2, ops_v2 = count_ops_v2(trips, k)
            assert result_v1 == result_v2 == busiest_window_v1(trips, k) == busiest_window_v2(trips, k)
            print(f"| {hour_count:,} | {k:,} | {time_v1:.4f} | {time_v2:.4f} | {ops_v1:,} | {ops_v2:,} |")

    year = make_data(24 * 365 * 20)
    time_v1 = min(timeit.repeat(lambda: busiest_window_v1(year, 1000), number=1, repeat=3))
    time_v2 = min(timeit.repeat(lambda: busiest_window_v2(year, 1000), number=1, repeat=3))
    print(f"| 175,200 | 1,000 | {time_v1:.4f} | {time_v2:.4f} | {(175_200 - 999) * 999:,} | {999 + 2 * 174_200:,} |")

    hand = [3, 1, 4, 1, 5, 9]
    print("Chạy tay [3, 1, 4, 1, 5, 9], k = 3:", count_ops_v1(hand, 3), count_ops_v2(hand, 3))


if __name__ == "__main__":
    main()
