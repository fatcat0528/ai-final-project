# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py            ← config.py 에 적힌 도메인으로 실행
    python3 main.py 배달주문   ← 도메인 이름을 직접 넘겨서 실행

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0, "중복": 0}
    본_것 = set()     # 이미 남긴 (날짜, 분류, 수치) — 똑같은 행이 또 나오면 버린다

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", "").strip())
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        한_줄 = (행[설정["날짜열"]], 분류, 값)
        if 한_줄 in 본_것:
            버림["중복"] += 1
            continue
        본_것.add(한_줄)

        남김.append(한_줄)

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]      # [합계, 건수, 최댓값]
        결과[분류][0] = 결과[분류][0] + 값
        결과[분류][1] = 결과[분류][1] + 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 표_찍기(제목, 표, 단위=""):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 내보내기(묶음, 경로="결과.csv"):
    """분류별 합계 · 건수 · 최댓값을 새 CSV 파일로 저장한다 (합계가 큰 순서)."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])
        for 분류 in sorted(묶음, key=lambda k: -묶음[k][0]):
            합계, 건수, 최댓값 = 묶음[분류]
            쓰기.writerow([분류, 합계, 건수, 최댓값])


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)
    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    # sys.argv 는 명령에 적은 단어들의 목록입니다 ([0] 은 파일 이름 자신)
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]               # 두 번째 단어
    else:
        이름 = config.사용할_도메인       # 안 적었으면 설정값을 씁니다

    if 이름 not in config.DOMAINS:
        print("모르는 도메인입니다: %s" % 이름)
        print("쓸 수 있는 이름: %s" % ", ".join(config.DOMAINS))
        return
    설정 = config.DOMAINS[이름]
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    sprint("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    내보내기(묶기(남김))
    print()
    print("결과를 결과.csv 에 저장했습니다")


if __name__ == "__main__":
    main()