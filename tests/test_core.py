import os
os.environ["DATABASE_URL"] = "sqlite:///test.db"
import pytest
from app.main import check_public, diff, extract


def test_diff_finds_new_date():
    assert diff("Exam form\nLast date 1 Jan", "Exam form\nLast date 9 Jan") == [("Last date 1 Jan", "Last date 9 Jan")]


def test_extract_drops_scripts():
    assert extract("<nav>x</nav><script>y</script><p>Fee  100</p>") == "Fee 100"


@pytest.mark.parametrize("u", ["http://127.0.0.1", "file:///etc/passwd", "http://169.254.169.254"])
def test_blocks_internal(u):
    with pytest.raises(ValueError):
        check_public(u)
