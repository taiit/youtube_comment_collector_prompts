# PHASE 05 — Storage, Schema và Checkpoint/Resume

## Nhiệm vụ
Thiết kế persistence và resume.

### Output
- Video dataset theo keyword.
- Comment dataset theo video.
- Hỗ trợ JSON, CSV, Parquet.
- Có schema ổn định và version nếu cần.

### Checkpoint
Checkpoint phải lưu trạng thái tối thiểu:
- keyword status
- discovered videos
- video status
- comment collection status
- counts
- timestamps
- error state
- schema/version nếu cần

### Resume
- Nếu process chết giữa video, chạy lại không làm mất dữ liệu đã persist.
- Nếu video đã hoàn thành và checkpoint hợp lệ, không thu thập lại.
- Nếu một phần comment đã persist, tiếp tục theo ID và dedupe.
- Writes phải atomic càng thực tế càng tốt.
- Checkpoint update phải được thực hiện sau các mốc an toàn.

### Acceptance
Thực hiện interruption test thật: dừng process giữa chừng, chạy `--resume`, chứng minh dữ liệu trước đó được giữ và công việc tiếp tục.
