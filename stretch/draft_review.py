from lib.contracts import contract_columns, contract_primary_key, enum
from lib.io import canonical
from lib.types import Contract


def review(document: dict, orders: Contract, customers: Contract) -> list[str]:
    """Nhận document ODCS dự thảo (dict đọc từ YAML) và hai đối tượng Contract chuẩn
    (lib.contracts.load_contract), không phải dict.
    Trả danh sách mã sai lệch, mỗi mã tối đa một lần: PHONE_CLASSIFICATION (nhãn phone khác
    customers), AMOUNT_REQUIRED (required của amount_vnd khác orders), STATUS_ENUM (miền status
    khác orders), PRIMARY_KEY (khóa chính khác orders). Bản nháp không đọc được thành hợp đồng
    được ghi nhận ở run() bằng mã INVALID_DRAFT.
    So cả thuộc tính thiếu và miền enum thiếu giá trị.
    Bản nháp mock có 4 sai lệch, trong đó enum status thiếu 1 giá trị.

    Khi bị kẹt, xem docs/PSEUDOCODE.md và B-M1 s97.
    """
    candidate = Contract(document, "")
    columns = contract_columns(candidate)
    orders_columns, customers_columns = contract_columns(orders), contract_columns(customers)
    issues = []
    if columns.get("phone", {}).get("classification") != customers_columns["phone"].get("classification"):
        issues.append("PHONE_CLASSIFICATION")
    if columns.get("amount_vnd", {}).get("required", False) != orders_columns["amount_vnd"].get("required", False):
        issues.append("AMOUNT_REQUIRED")
    proposed_status = enum(columns.get("status", {}))
    required_status = enum(orders_columns["status"])
    if proposed_status is None or {canonical(value) for value in proposed_status} != {
        canonical(value) for value in required_status
    }:
        issues.append("STATUS_ENUM")
    if contract_primary_key(candidate) != contract_primary_key(orders):
        issues.append("PRIMARY_KEY")
    return issues
