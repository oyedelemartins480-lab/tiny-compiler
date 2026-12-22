import pytest
from tiny import SAMPLE, run


def test_language():
    assert run("print 2 + 3 * 4; print (2 + 3) * 4;") == [14, 20]
    assert run(SAMPLE) == [0, 1, 1, 2, 3, 5, 8, 13]
    with pytest.raises(SyntaxError):
        run("print 1 +;")
