from dsa.searching import binary_search, linear_search


def test_linear_search():
    data = [10, 40, 20, 50, 30]
    idx, steps = linear_search(data, 50, record_steps=True)
    assert idx == 3
    assert len(steps) > 0

    missing_idx, _ = linear_search(data, 99)
    assert missing_idx == -1


def test_binary_search():
    sorted_data = [5, 12, 18, 25, 33, 47, 60]
    idx, steps = binary_search(sorted_data, 33, record_steps=True)
    assert idx == 4
    assert len(steps) > 0

    missing_idx, _ = binary_search(sorted_data, 20)
    assert missing_idx == -1
