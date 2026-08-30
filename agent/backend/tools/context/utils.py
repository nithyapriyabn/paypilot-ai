import logging
import sys

from google.adk.sessions.state import State

from agent.backend.state import keys
from agent.backend.types.types import SearchCategory


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def get_search_query(state: State) -> str:
    """Return the current search query from session state.

    Always returns a ``str``. The state value is written by
    ``set_search_query`` as a string, but the key may be missing (no
    clarification turn has happened yet) or hold a legacy non-string value
    from an older session, so both cases are normalised here.
    """
    query = state.get(keys.SEARCH_QUERY_STATE_KEY, "")
    if not isinstance(query, str):
        logger.warning(
            f"Search query in state is {type(query).__name__}, expected str; "
            "falling back to an empty query"
        )
        query = ""
    logger.info(f"Retrieved query from state: '{query}'")
    return query

def get_search_categories(state: State) -> list[SearchCategory]:
    categories = state.get(keys.SEARCH_CATEGORIES_STATE_KEY, [])
    logger.info(f"Retrieved categories from state: {categories}")
    return categories
