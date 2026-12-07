import pandas as pd
import pytest


def test_chained_assignment_is_an_error():
    # pandas 3: chained assignment never modifies df and only warns.
    # pyproject.toml turns that warning into an error so it cannot pass silently.
    df = pd.DataFrame({"a": [1, 2]})
    with pytest.raises(pd.errors.ChainedAssignmentError):
        df["a"][0] = 99
