import pytest
import asyncio
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from scrapers.reddit      import search_reddit
from scrapers.whois_check import check_domain_age


@pytest.mark.asyncio
async def test_reddit_returns_dict():
    result = await search_reddit("XYZ fake company")
    assert "posts" in result
    assert isinstance(result["posts"], list)


def test_whois_returns_none_for_invalid():
    result = check_domain_age("this-domain-should-not-exist-xyz123.com")
    # Either None (not found) or a dict — never raises
    assert result is None or isinstance(result, dict)
