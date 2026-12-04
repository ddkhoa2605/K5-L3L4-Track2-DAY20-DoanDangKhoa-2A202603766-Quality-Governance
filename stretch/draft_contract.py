import argparse
from itertools import islice
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.contracts import load_contract
from lib.io import canonical, read_json, write_json, write_text
from lib.llm import draft
from lib.paths import CONTRACTS, DATA, RESULTS, SCHEMAS
from stretch.draft_review import review

_SAFE_FIELDS = ("status", "amount_vnd", "currency")


def run(out):
    """Nhận thư mục results cần ghi bản nháp, đối chiếu và usage.
    Trả danh sách vấn đề từ bản nháp so với hợp đồng chuẩn.
    Xử lý YAML sai hoặc YAML bọc trong code fence. Mặc định mock.
    Mẫu tối đa 50 lần nhận cho bản nháp mock có 4 sai lệch.

    Khi bị kẹt, xem docs/PSEUDOCODE.md và B-M1 s97.
    """
    out = Path(out)
    with (DATA / "integration/order_events.jsonl").open(encoding="utf-8") as events:
        rows = [json.loads(line) for line in islice(events, 50)]
    sample = [{field: row["after"].get(field) for field in _SAFE_FIELDS}
              for row in rows if isinstance(row, dict) and isinstance(row.get("after"), dict)]
    messages = [
        {"role": "system", "content": (
            "Return a YAML ODCS v3.2.0 draft for orders with apiVersion, kind, id, version and one schema. "
            "Each property needs name and logicalType. Use value entries for enum and specify required, "
            "primaryKey and classification where appropriate. Include order_id, customer_id, amount_vnd, "
            "currency, status and phone as field names. Do not copy sample values into the contract."
        )},
        {"role": "user", "content": canonical(sample)},
    ]
    reply = draft(messages, out).strip()
    fenced = re.fullmatch(r"```(?:ya?ml)?[^\S\n]*\n(.*?)\n```", reply, flags=re.IGNORECASE | re.DOTALL)
    content = fenced[1] if fenced else reply
    write_text(out / "stretch/orders.draft.odcs.yaml", content + "\n")
    try:
        document = yaml.safe_load(content)
    except yaml.YAMLError:
        document = None
    schema = Draft202012Validator(read_json(SCHEMAS / "odcs-subset-3.2.0.json"))
    issues = ["INVALID_DRAFT"]
    if schema.is_valid(document):
        issues = review(document, load_contract(CONTRACTS / "orders.odcs.yaml"),
                        load_contract(CONTRACTS / "customers.odcs.yaml"))
    write_json(out / "stretch/draft_review.json", {"issues": issues})
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="So bản nháp ODCS với hợp đồng chuẩn")
    parser.add_argument("--out", type=Path, default=RESULTS)
    print("\n".join(run(parser.parse_args().out)))
