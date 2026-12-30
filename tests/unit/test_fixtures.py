"""Unit tests for the Portuguese product-message fixtures."""

from fixtures.messages import MESSAGE_FIXTURES

REQUIRED_CATEGORIES = (
    "ordinary_talk",
    "clear_capture",
    "ambiguous_capture",
    "due_item_question",
    "category_listing",
    "correction",
    "delete_request",
    "delete_confirmation",
)


def test_portuguese_message_fixtures_cover_the_product_categories() -> None:
    assert set(MESSAGE_FIXTURES) == set(REQUIRED_CATEGORIES)
    for category in REQUIRED_CATEGORIES:
        text = MESSAGE_FIXTURES[category]
        assert isinstance(text, str)
        assert text.strip()
        assert text == text.strip()
