import pytest

from server.main import (
    load_trainings,
    get_training_catalog,
    get_training_details,
    get_training,
    search_trainings,
)

from mcp.server.mcpserver.exceptions import (
    ResourceNotFoundError,
    ToolError,
)


def test_load_trainings():
    trainings = load_trainings()

    assert len(trainings) == 3
    assert isinstance(trainings, list)


def test_get_training_catalog():
    catalog = get_training_catalog()

    assert len(catalog) == 3


def test_get_training_details():
    training = get_training_details("101")

    assert training["name"] == "Python for AI"


def test_invalid_training_resource():
    with pytest.raises(ResourceNotFoundError):
        get_training_details("999")


def test_get_existing_training():
    result = get_training(102)

    assert result["success"] is True
    assert result["training"]["name"] == "Machine Learning"


def test_get_nonexistent_training():
    with pytest.raises(ToolError):
        get_training(999)


def test_search_trainings():
    result = search_trainings("AI")

    assert result["count"] == 2


def test_search_short_keyword():
    with pytest.raises(ToolError):
        search_trainings("A")
