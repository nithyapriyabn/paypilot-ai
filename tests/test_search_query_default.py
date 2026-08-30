"""Fix 3 - `get_search_query` must always return a `str`."""

from agent.backend.state import keys
from agent.backend.tools.context.utils import get_search_query


def test_returns_empty_string_when_key_missing():
    assert get_search_query({}) == ""


def test_returns_the_stored_query():
    state = {keys.SEARCH_QUERY_STATE_KEY: "black leather tote"}
    assert get_search_query(state) == "black leather tote"


def test_legacy_list_value_is_normalised_to_empty_string():
    # Older sessions could hold the previous `[]` default; the caller passes the
    # result straight into a GraphQL `String!` variable, so it must not leak a list.
    state = {keys.SEARCH_QUERY_STATE_KEY: []}
    result = get_search_query(state)
    assert isinstance(result, str)
    assert result == ""


def test_none_value_is_normalised_to_empty_string():
    state = {keys.SEARCH_QUERY_STATE_KEY: None}
    assert get_search_query(state) == ""
