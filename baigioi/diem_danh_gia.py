def normalize(code):
    return code.strip().upper()


def is_valid_stars(stars):
    return isinstance(stars, int) and 1 <= stars <= 5


def averages_v1(ratings, drivers):
    result = {}
    for driver in drivers:
        target = normalize(driver)
        if target in result:
            continue
        total = 0
        count = 0
        for code, stars in ratings:
            if is_valid_stars(stars) and normalize(code) == target:
                total += stars
                count += 1
        result[target] = (round(total / count, 2), count) if count > 0 else (None, 0)
    return result


def averages_v2(ratings, drivers):
    stats = {}
    for driver in drivers:
        target = normalize(driver)
        if target not in stats:
            stats[target] = [0, 0]
    for code, stars in ratings:
        if is_valid_stars(stars):
            key = normalize(code)
            if key in stats:
                stats[key][0] += stars
                stats[key][1] += 1
    return {
        key: (round(total / count, 2), count) if count > 0 else (None, 0)
        for key, (total, count) in stats.items()
    }


def warning_lines(ratings, drivers, threshold):
    stats = averages_v2(ratings, drivers)
    lines = [
        f"{code}: {avg} sao ({count} đánh giá) - cần nhắc nhở"
        for code, (avg, count) in stats.items()
        if count >= 3 and avg is not None and avg < threshold
    ]
    return lines if lines else ["Không có tài xế cần nhắc nhở"]


if __name__ == "__main__":
    ratings = [("TX1001", 5), ("TX1002", 3), ("tx1001 ", 4), ("TX1003", 4), ("TX1002", 4), ("TX1002", 3),
               ("TX1003", 6), ("TX1003", 3), ("TX1002", 0), ("TX1009", 5), ("TX1003", 4), ("TX1001", 5)]
    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
    print(averages_v2(ratings, drivers))
    for line in warning_lines(ratings, drivers, 3.8):
        print(line)
    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))
