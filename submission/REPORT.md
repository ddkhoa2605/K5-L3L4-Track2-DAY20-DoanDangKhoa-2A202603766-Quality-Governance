# Báo cáo công bố orders

Trả lời năm câu R7 bằng kết quả của chính lần chạy đã nộp. Mỗi câu 3–6 câu văn, toàn báo cáo tối đa 2 trang. Nêu số đo hoặc ID, đường dẫn và cơ chế tạo kết quả.

Giữ các tiêu đề và viết câu trả lời ngay dưới dòng nguồn số liệu.

## R1 · Chất lượng và đối soát

Trên dữ liệu tích hợp, từng chiều có bao nhiêu đơn vị lỗi và action nào được áp dụng? Rule nào dùng `WARN` thay cho `HOLD`, và điều gì xảy ra nếu đổi mức? Vì sao Gold so theo nhóm? Dẫn chênh lệch O-1042.

Nguồn số liệu: `results/quality.json` (khóa `integration`), `results/integration.json`, `results/gate.json` (`hold.order_diffs`).

Số đơn vị lỗi và action trên dữ liệu tích hợp lần lượt là Q01 32/4.054 `HOLD`, Q02 8/2.000 `HOLD`, Q03 9/4.252 `QUARANTINE`, Q04 27/4.252 `QUARANTINE`, Q05 162/4.090 `WARN` và Q06 60/4.252 `PASS`.
Q05 cảnh báo khóa lặp để Silver có thể loại replay và đối soát lại. Nâng Q05 lên `HOLD` sẽ chặn cả những lô có replay xử lý được.
Q06 đạt ngưỡng 95% và `integration.json` ghi riêng cảnh báo đến muộn.
Gold đối soát theo ngày UTC, vùng và tiền tệ vì các khoản lệch trái dấu có thể triệt tiêu trong tổng lô.
Ở ca hold, O-1042 có 240.000 VND ở Silver và 480.000 VND ở ứng viên, lệch **240.000 VND** theo `gate.json`, nên con trỏ giữ `gold-prev`.

## R2 · Nguồn đối chứng

Chỉ ra một đơn cụ thể bị Q01 bắt nhưng qua Q04. Vì sao validity chưa đủ để bảo đảm accuracy và hệ thật cần nguồn đối chứng gì?

Nguồn số liệu: `results/quarantine.jsonl` (dòng `rule_id` = `Q01`), `data/integration/order_events.jsonl` (đọc dòng theo `raw_ref`), `data/integration/payments_ledger.csv`.

Q01 cách ly lần nhận `orders:0:816` của đơn `O-00141` tại `order_events.jsonl#L817`.
Sự kiện qua Q04 vì có trạng thái `paid` và số tiền nguyên dương 261.500 VND.
Sổ thanh toán ghi 261.000 VND ở cùng khóa `(O-00141, 2)`.
Q04 không so với sổ thanh toán nên không thấy lệch 500 VND.
Trong hệ thống thật, Q01 cần sổ thanh toán đã đối soát, có khóa và phiên bản để khớp với sự kiện.

## R3 · Hợp đồng và RACI

Giải thích ba kết quả bằng reason trong JUnit. Đề xuất version, thời gian giữ song song hai cột và người duyệt khi đổi `status` sang `order_status`. Ghi một dòng RACI từ ownership, có đúng một A. Nếu làm S2, đối chiếu với datacontract-cli.

Nguồn số liệu: `results/ci/results.xml`, `results/ci/summary.json`, `contracts/ownership.yaml`.

JUnit ghi `BREAKING_REQUIRES_MAJOR` cho `minor_rename` vì xóa `status` và thêm `order_status` bắt buộc làm hỏng giao diện đọc hiện hành.
Ca `major_unapproved` nhận `MISSING_CONSUMER_APPROVAL`. Ca `major_approved` nhận `MIGRATION_VERIFIED` khi có đủ phê duyệt gắn với SHA-256 của candidate và fixture migration đạt.
Đề xuất thêm alias tùy chọn ở 1.5.0, giữ song song hai cột trong hai chu kỳ phát hành và gỡ `status` ở 2.0.0 khi cả ba consumer xác nhận đã chuyển đổi.
Theo `ownership.yaml`, cần phê duyệt của `revenue_dashboard`, `cancel_training_set` và `orders_agent` cho bản major.
RACI cho đổi hợp đồng gồm `orders_owner` (A), `orders_steward` và `platform_custodian` (R), `privacy_officer` (C).

## R4 · Lineage và độ phủ

Nêu run ID thật của `normalize_orders` và đường tới `serving.orders_agent/order_status`. Coverage 2/3 cho phép kết luận gì về view và cần sự kiện nào để xác nhận?

Nguồn số liệu: `results/lineage/deck/events.jsonl`, `results/lineage/deck/impact.json`, `results/lineage/full/impact.json`.

Trong ca deck, sự kiện `COMPLETE` của `normalize_orders` có run ID `7924f02e-8cad-5692-bb04-7b3993fccb16`.
Đường cấp cột đi từ `source.orders/status` qua `bronze.order_events/after.status` và `silver.orders/status`, rồi tới `serving.orders_agent/order_status`.
Ca deck ghi coverage 2/3 và `POSSIBLE_IMPACT` từ nguồn tới view, với đường từ Bronze tới view đã được xác nhận.
Ca full bổ sung `START` và `COMPLETE` hợp lệ của `ingest_orders`. Facet đầu ra ghi cạnh từ nguồn tới Bronze.
Coverage lên 3/3 và kết luận từ nguồn là `CONFIRMED_IMPACT`.

## R5 · Quyền đọc và lưu giữ

Đối chiếu một allow và một deny theo request ID. Nêu một ca detector báo nhầm hoặc bỏ sót, hoặc ghi rõ kết quả quan sát nếu không có lỗi. Nhãn hợp đồng bảo vệ gì khi detector bỏ sót? Dựa trên Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP, trường nào cần bảo vệ, view đáp ứng đến đâu và đề xuất giữ quarantine bao lâu? Dẫn điều khoản theo [LEGAL_NOTES](../docs/LEGAL_NOTES.md).

Nguồn số liệu: `results/audit.jsonl`, `results/access.json`, `results/pii.json` (`errors`), `docs/LEGAL_NOTES.md`.

Audit ghi `req-01` được đọc một hàng NORTH qua một truy vấn (`ALLOW_REGION`) và `req-03` của cùng principal bị từ chối khi yêu cầu SOUTH (`REGION_DENIED`, 0 truy vấn).
`pii.json` ghi precision và recall đều 1,0 trên tập công khai, với `errors` rỗng.
Nhãn `restricted` cùng projection hạn chế đọc các cột định danh ngay cả khi detector bỏ sót.
View lọc theo vùng và trả email đã che cùng mã đơn, hai trường vẫn có thể nối với dữ liệu khác.
Cần bảo vệ họ tên, điện thoại, số định danh, email và cả `customer_id` nếu mã này nối được với hồ sơ cá nhân.

[Luật 91/2025/QH15, Điều 2 khoản 1 và 11](https://congbao.cdnchinhphu.vn/CongBaoCP/VanBan/2025/6/45578/57730-1-2025971-97291-2025-qh15.pdf) · [Nghị định 356/2025/NĐ-CP, Điều 3 khoản 1, 7 và 11](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/01/356-nd.signed.pdf)

Theo đề xuất của lab, giữ quarantine tối đa **30 ngày** để đối soát và phát lại, rồi xóa sớm khi xong việc.

[Điều 3 khoản 2–4 và Điều 14 khoản 1, 3 của Luật](../docs/LEGAL_NOTES.md)
