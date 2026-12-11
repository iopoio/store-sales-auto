"""train.csv.gz(원본, 수정 안 함)에서 하루치를 꺼내 data/daily.csv에 덧붙인다.

꺼낼 날짜 = daily.csv 마지막 날짜 다음으로 원본에 있는 날짜 (오늘 달력과 무관).
daily.csv가 없으면 원본 첫 날짜부터 시작. 그 날짜가 이미 있으면 넘어간다.
"""
import csv
import gzip
from pathlib import Path

SRC = Path(__file__).parent / "data" / "train.csv.gz"
OUT = Path(__file__).parent / "data" / "daily.csv"


def done_dates():
    if not OUT.exists():
        return set()
    with OUT.open(newline="") as f:
        return {row["date"] for row in csv.DictReader(f)}


def main():
    have = done_dates()
    last = max(have, default="")  # ISO 날짜라 문자열 비교 = 날짜 비교
    with gzip.open(SRC, "rt", newline="") as f:
        reader = csv.DictReader(f)
        target, rows = None, []
        for row in reader:
            d = row["date"]
            if d <= last:
                continue
            if target is None:
                target = d  # 마지막 날짜 다음 날 (원본에 없는 날, 예: 12/25는 건너뜀)
            if d != target:
                break  # 원본이 날짜순이라 여기서 멈춘다
            rows.append(row)

    if target is None:
        print("원본 끝까지 다 꺼냈습니다.")
        return
    if target in have:
        print(f"{target} 이미 있음, 넘어갑니다.")
        return

    new = not OUT.exists()
    with OUT.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=reader.fieldnames)
        if new:
            w.writeheader()
        w.writerows(rows)
    print(f"{target}: {len(rows)}행 추가")


if __name__ == "__main__":
    main()
