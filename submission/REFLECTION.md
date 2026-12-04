# Phản tư kỹ thuật

| Nội dung | Ghi nhận |
|---|---|
| Một quyết định kỹ thuật đã đổi sau phép kiểm. Ghi tên phép kiểm và thay đổi. | Sau khi baseline ghi O-1042 thành 480.000 VND, luồng công bố dùng ứng viên từ Silver đã loại replay. `test_hold_keeps_previous_pointer` xác nhận ứng viên cộng lặp giữ `gold-prev`, và `test_good_candidate_publishes` xác nhận ứng viên hợp lệ chuyển con trỏ. |
| Một giới hạn còn lại và tình huống ảnh hưởng đến kết quả. | Detector dựa trên mẫu chuỗi và bộ mã tỉnh. Ghi chú tự do có tên người hoặc số bị viết bằng chữ có thể đi qua bước thay span. Projection vẫn hạn chế các cột định danh riêng, còn ghi chú cần thêm biện pháp kiểm soát khi triển khai với dữ liệu thật. |
| Mức dùng AI theo RULES, công cụ và phần đã dùng nếu có, cùng cách tự kiểm. | Sử dụng Claude Code để hỗ trợ phân tích đề, hướng dẫn chạy, giải thích để hiểu kết quả hơn. Kiểm tra xem có bị xót yêu cầu bài gì không. |
