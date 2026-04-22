from request_processor import (
    AccountConfirmationRecord,
    build_record_from_item,
    normalize_account_number,
    process_additional_data,
)


def test_normalize_account_number_pads_to_nine_digits():
    assert normalize_account_number("123") == "000000123"


def test_normalize_account_number_removes_dot_zero():
    assert normalize_account_number("123456789.0") == "123456789"


def test_build_record_from_item_returns_record():
    item = {
        "id": "1",
        "consultant_name": "Jane Doe",
        "consultant_email": "jane@example.com",
        "account_number": "12345",
        "reference_number": "REF001",
        "application_id": "APP001",
        "customer_email": "customer@example.com",
    }

    record = build_record_from_item(item)

    assert record is not None
    assert record.consultant_name == "Jane Doe"
    assert record.consultant_email == "jane@example.com"
    assert record.account_number == "000012345"
    assert record.reference_number == "REF001"


def test_build_record_from_item_returns_none_when_account_missing():
    item = {
        "id": "1",
        "consultant_name": "Jane Doe",
    }

    record = build_record_from_item(item)

    assert record is None


def test_process_additional_data_populates_record():
    record = AccountConfirmationRecord(account_number="123456789")

    initial_result = {
        "product": {
            "productName": "Business Account",
            "productNumber": "001",
        },
        "branchCode": "250655",
        "branchName": "Main Branch",
        "accountName": "Jane Doe Holdings",
    }

    def fake_opened_date_lookup(account_number: str) -> str:
        return "2024-01-15"

    success = process_additional_data(
        record=record,
        initial_result=initial_result,
        opened_date_lookup_func=fake_opened_date_lookup,
    )

    assert success is True
    assert record.account_type == "Business Account"
    assert record.branch_code == "250655"
    assert record.branch_name == "Main Branch"
    assert record.customer_name == "Jane Doe Holdings"
    assert record.product_number == "001"
    assert record.opened_date == "2024-01-15"


def test_process_additional_data_returns_false_when_date_missing():
    record = AccountConfirmationRecord(account_number="123456789")

    initial_result = {
        "product": {
            "productName": "Business Account",
            "productNumber": "001",
        },
        "branchCode": "250655",
        "branchName": "Main Branch",
        "accountName": "Jane Doe Holdings",
    }

    def fake_opened_date_lookup(account_number: str):
        return None

    success = process_additional_data(
        record=record,
        initial_result=initial_result,
        opened_date_lookup_func=fake_opened_date_lookup,
    )

    assert success is False
    assert record.error_message == "Unable to retrieve opened date"