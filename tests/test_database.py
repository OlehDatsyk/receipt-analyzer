"""Unit tests for the ReceiptRepository (SQLite persistence layer)."""

from __future__ import annotations

import os
import tempfile

import pytest

from database import ReceiptRepository
from models import ReceiptExtraction


@pytest.fixture()
def repo():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    repository = ReceiptRepository(db_path=path)
    yield repository
    os.remove(path)


def test_save_and_get(repo: ReceiptRepository) -> None:
    extraction = ReceiptExtraction(merchant_name="Test Cafe", total_amount=5.5)
    record = repo.save("receipt.jpg", extraction)

    fetched = repo.get(record.id)
    assert fetched is not None
    assert fetched.extraction.merchant_name == "Test Cafe"


def test_get_missing_returns_none(repo: ReceiptRepository) -> None:
    assert repo.get(9999) is None


def test_list_all_orders_newest_first(repo: ReceiptRepository) -> None:
    repo.save("a.jpg", ReceiptExtraction(merchant_name="A"))
    repo.save("b.jpg", ReceiptExtraction(merchant_name="B"))

    items = repo.list_all()
    assert items[0].merchant_name == "B"
    assert items[1].merchant_name == "A"


def test_delete(repo: ReceiptRepository) -> None:
    record = repo.save("c.jpg", ReceiptExtraction(merchant_name="C"))
    assert repo.delete(record.id) is True
    assert repo.get(record.id) is None
    assert repo.delete(record.id) is False


def test_count(repo: ReceiptRepository) -> None:
    assert repo.count() == 0
    repo.save("a.jpg", ReceiptExtraction(merchant_name="A"))
    assert repo.count() == 1
