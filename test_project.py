
import pytest
import config
from main import 읽기, 정제

설정 = config.DOMAINS["수면기록"]


def 행(시간):
    return {
        "날짜": "2026-03-03",
        "구분": "밤잠",
        "시간": 시간
    }


def test_정상_행은_남는다():
    남김, 버림 = 정제([행("8")], 설정)
    assert 남김 == [("2026-03-03", "밤잠", 8)]
    assert sum(버림.values()) == 0


def test_빈_칸과_문자는_버린다():
    남김, 버림 = 정제([행(""), 행("abc")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1
    assert 버림["숫자가 아님"] == 1


def test_없는_파일은_오류를_낸다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(tmp_path / "없는파일.csv")


@pytest.mark.parametrize("값, 남는가", [
    ("-1", False),
    ("0", True),
    ("23", True),
    ("24", True),
    ("25", False),
])
def test_수면시간_경계값(값, 남는가):
    남김, 버림 = 정제([행(값)], 설정)
    assert (len(남김) == 1) == 남는가
    assert 버림["범위 밖"] == int(not 남는가)


@pytest.mark.parametrize("구간, 예상", [
    ("23:30~05:30", 6),
    ("01:30~06:30", 5),
    ("22:30~01:30", 3),
    ("23:30~06:00", 6.5),
])
def test_수면시간_구간_변환(구간, 예상):
    남김, 버림 = 정제([행(구간)], 설정)
    assert 남김 == [("2026-03-03", "밤잠", 예상)]
    assert sum(버림.values()) == 0
