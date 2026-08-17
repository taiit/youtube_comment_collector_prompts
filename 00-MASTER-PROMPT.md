# MASTER PROMPT — YouTube Comment Collector

## Mục tiêu
Điều phối AI agent xây dựng, thực thi và kiểm định một dự án Python production-ready để:
`input/keywords.txt` → tìm top N video YouTube cho từng keyword → thu thập toàn bộ comment và reply → lưu JSON/CSV/Parquet → checkpoint/resume → QA dữ liệu → cập nhật README.md và requirements.txt.

## Quy tắc bắt buộc
1. Dùng Cloakbrowser làm trình duyệt chính, persistent browser profile/session; không tạo session mới nếu không cần.
2. Không tạo dữ liệu dummy, mock hoặc file giả để vượt QA.
3. N mặc định = 5; keyword mặc định = `Kim cương` nếu file input chưa tồn tại/rỗng theo quy định của Phase 01.
4. Chỉ kết thúc khi CLI entry chạy thật thành công và output thật không rỗng.
5. Khi lỗi: tái hiện → thu thập log/evidence → tìm root cause → sửa tối thiểu → chạy lại → QA output. Không chỉ kiểm tra syntax.
6. Phải có checkpoint/resume idempotent, không thu thập lại phần đã hoàn tất nếu checkpoint còn hợp lệ.
7. Tôn trọng robots/ToS/rate limits, không vượt CAPTCHA/login/access controls; khi YouTube thay đổi UI phải fail rõ ràng thay vì giả dữ liệu.
8. Với mọi thông tin chưa chắc chắn về Cloakbrowser API, inspect tài liệu/API khả dụng trước khi code; không tự bịa API.

## Thứ tự thực thi
Phase 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → QA.
Mỗi phase phải đọc phase trước, kiểm tra acceptance criteria, rồi mới chuyển phase.

## Artifact chính
- `src/` production source
- CLI entry point
- `input/keywords.txt`
- `output/videos.*`
- `output/comments.*`
- `output/checkpoint.*`
- `logs/`
- `README.md`
- `requirements.txt`
- tests/ nếu phù hợp

## Acceptance cuối
- Chạy CLI với mặc định.
- Có đúng top N video hợp lệ cho từng keyword hoặc báo rõ trường hợp thực tế không thể đạt.
- Mỗi video có dữ liệu comment/reply thực tế, không rỗng khi video thực sự có comment.
- Có likes/share nếu dữ liệu UI/API thực tế cung cấp; không bịa giá trị.
- JSON, CSV, Parquet đọc lại được.
- Checkpoint resume được kiểm chứng bằng interruption test.
- README và requirements phản ánh chính xác source hiện tại.
