# request_processor.py

import logging
import time
import uuid
from dataclasses import dataclass
from datetime import datetime

import requests


@dataclass
class AccountConfirmationRecord:
    request_id: str | None = None
    customer_name: str | None = None
    account_number: str | None = None
    account_type: str | None = None
    branch_name: str | None = None
    branch_code: str | None = None
    opened_date: str | None = None
    consultant_name: str | None = None
    consultant_email: str | None = None
    customer_email: str | None = None
    reference_number: str | None = None
    document_response: str | None = None
    error_message: str | None = None
    document_emailed: bool = False
    application_id: str | None = None
    start_time: str | None = None
    end_time: str | None = None
    run_status: str | None = None
    product_number: str | None = None


def normalize_account_number(account_number: str | int | float) -> str:
    account_str = str(account_number).replace(".0", "").strip()
    return account_str.zfill(9)


def get_request_with_retries(
    url: str,
    headers: dict[str, str],
    max_retries: int = 5,
    timeout_seconds: int = 30,
) -> requests.Response:
    retries = 0
    start_time = time.time()

    while retries < max_retries and (time.time() - start_time) < timeout_seconds:
        try:
            response = requests.get(url, headers=headers, verify=False, timeout=timeout_seconds)
            if response.status_code == 200:
                return response
        except requests.exceptions.RequestException as exc:
            logging.warning("Attempt %s failed: %s", retries + 1, exc)

        retries += 1
        time.sleep(2)

    raise ConnectionError(f"Failed to get a successful response after {retries} attempts.")


def run_initial_request(
    record: AccountConfirmationRecord,
    access_token: str,
    account_api_url: str,
    client_id: str,
    client_secret: str,
) -> tuple[dict, str] | tuple[None, str]:
    logging.info("Calling account details API")

    request_id = str(uuid.uuid4())
    url = f"{account_api_url}{record.account_number}"
    headers = {
        "X-Client-Id": client_id,
        "X-Client-Secret": client_secret,
        "Authorization": access_token,
        "X-Request-Id": request_id,
        "Accept": "application/json",
    }

    response = get_request_with_retries(url, headers)

    if "openedDate" not in response.text:
        record.error_message = "Account details not found"
        return None, request_id

    return response.json(), request_id


def process_additional_data(
    record: AccountConfirmationRecord,
    initial_result: dict,
    opened_date_lookup_func,
) -> bool:
    logging.info("Processing additional account data")

    product = initial_result.get("product", {})
    record.account_type = product.get("productName")
    record.branch_code = initial_result.get("branchCode")
    record.branch_name = initial_result.get("branchName")
    record.customer_name = initial_result.get("accountName")
    record.product_number = product.get("productNumber")

    opened_date = opened_date_lookup_func(record.account_number)
    if not opened_date:
        record.error_message = "Unable to retrieve opened date"
        return False

    record.opened_date = opened_date
    return True


def build_record_from_item(item: dict) -> AccountConfirmationRecord | None:
    account_number = item.get("account_number")
    if not account_number:
        return None

    return AccountConfirmationRecord(
        request_id=item.get("id"),
        consultant_name=item.get("consultant_name"),
        consultant_email=item.get("consultant_email"),
        account_number=normalize_account_number(account_number),
        reference_number=item.get("reference_number"),
        application_id=item.get("application_id"),
        customer_email=item.get("customer_email"),
        start_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )


def process_initial_data(
    item: dict,
    access_token: str,
    account_api_url: str,
    client_id: str,
    client_secret: str,
    opened_date_lookup_func,
) -> AccountConfirmationRecord | None:
    record = build_record_from_item(item)
    if not record:
        return None

    try:
        initial_result, _ = run_initial_request(
            record=record,
            access_token=access_token,
            account_api_url=account_api_url,
            client_id=client_id,
            client_secret=client_secret,
        )
        if not initial_result:
            return None

        success = process_additional_data(
            record=record,
            initial_result=initial_result,
            opened_date_lookup_func=opened_date_lookup_func,
        )
        if not success:
            return None

        record.run_status = "Successful"
        return record

    except Exception as exc:
        logging.exception("Error while processing request: %s", exc)
        record.error_message = str(exc)
        record.run_status = "Failed"
        return None