
"""
기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py
    python3 main.py 배달주문
"""

import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []

    with open(경로, encoding="utf-8-sig", newline="") as f:
        읽기 = csv.DictReader(f)

        if 읽기.fieldnames is None:
            raise ValueError("CSV 파일에 헤더가 없습니다.")

        for 행 in 읽기:
            행들.append(행)

    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 0,
        "중복": 0
    }

    본_것 = set()

    날짜열 = 설정["날짜열"]
    분류열 = 설정["분류열"]
    수치열 = 설정["수치열"]
    최댓값 = 설정["최댓값"]

    for 행 in 행들:

        # 필요한 열이 없는 경우 건너뛴다.
        if 날짜열 not in 행 or 분류열 not in 행 or 수치열 not in 행:
            continue

        날짜 = 행[날짜열]
        분류 = 행[분류열]
        원값 = 행[수치열]

        # 수치가 비어 있는 경우
        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        # 숫자로 변환
        try:
            값 = int(원값.replace(",", "").strip())
        except (ValueError, AttributeError):
            버림["숫자가 아님"] += 1
            continue

        # 범위를 벗어난 경우
        if 값 < 0 or 값 > 최댓값:
            버림["범위 밖"] += 1
            continue

        # 중복 확인
        한_줄 = (날짜, 분류, 값)

        if 한_줄 in 본_것:
            버림["중복"] += 1
            continue

        본_것.add(한_줄)
        남김.append(한_줄)

    return 남김, 버림


def 묶기(남김):
    """분류별로 합계, 건수, 최댓값을 계산한다."""
    결과 = {}

    for 날짜, 분류, 값 in 남김:

        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]

        결과[분류][0] += 값
        결과[분류][1] += 1

        if 값 > 결과[분류][2]:
            결과[분류][2] = 값

    return 결과


def 표_찍기(제목, 표, 단위=""):
    """분류별 숫자를 큰 값부터 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print(
            "  %-12s %10s %s"
            % (분류, format(표[분류], ","), 단위)
        )


def 내보내기(묶음, 경로="결과.csv"):
    """분류별 합계, 건수, 최댓값을 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)

        쓰기.writerow(["분류", "합계", "건수", "최댓값"])

        for 분류 in sorted(
            묶음,
            key=lambda k: -묶음[k][0]
        ):
            합계, 건수, 최댓값 = 묶음[분류]

            쓰기.writerow([
                분류,
                합계,
                건수,
                최댓값
            ])


def 분석하고_출력하기(남김, 설정):
    """분류별 합계, 건수, 최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]

    묶음 = 묶기(남김)

    표_찍기(
        "분류별 합계",
        {k: v[0] for k, v in 묶음.items()},
        단위
    )

    표_찍기(
        "분류별 건수",
        {k: v[1] for k, v in 묶음.items()},
        "건"
    )

    표_찍기(
        "분류별 최댓값",
        {k: v[2] for k, v in 묶음.items()},
        단위
    )

    print()

    if len(남김) > 0:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)

        평균 = 전체합 / len(남김)

        print("전체 평균: %.1f %s" % (평균, 단위))

    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    """프로그램 실행."""

    # 도메인 선택
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]
    else:
        이름 = config.사용할_도메인

    # 도메인 확인
    if 이름 not in config.DOMAINS:
        print("모르는 도메인입니다: %s" % 이름)
        print(
            "쓸 수 있는 이름: %s"
            % ", ".join(config.DOMAINS)
        )
        return

    설정 = config.DOMAINS[이름]

    print("=== %s 분석 ===" % 설정["이름"])

    # CSV 읽기
    try:
        행들 = 읽기(설정["파일"])

    except (OSError, KeyError, ValueError) as 오류:
        print("CSV 파일을 읽을 수 없습니다: %s" % 오류)
        return

    print("읽은 행 수: %d" % len(행들))

    # 데이터 정제
    try:
        남김, 버림 = 정제(행들, 설정)

    except (KeyError, TypeError, ValueError) as 오류:
        print("데이터를 처리할 수 없습니다: %s" % 오류)
        return

    print("분석할 행 수: %d" % len(남김))

    print(
        "버린 행 수: %d  (%s)"
        % (
            sum(버림.values()),
            " · ".join(
                "%s %d" % (k, v)
                for k, v in 버림.items()
            )
        )
    )

    # 분석 및 출력
    묶음 = 묶기(남김)

    분석하고_출력하기(남김, 설정)

    # 결과 CSV 저장
    try:
        내보내기(묶음)

    except OSError as 오류:
        print("결과 CSV 를 저장할 수 없습니다: %s" % 오류)
        return

    print()
    print("결과를 결과.csv 에 저장했습니다")


if __name__ == "__main__":
    main()
