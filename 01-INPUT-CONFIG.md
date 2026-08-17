# PHASE 01 — Input, CLI và Configuration

## Nhiệm vụ
Thiết kế contract đầu vào và CLI.

### Bắt buộc
- Đọc `input/keywords.txt`, mỗi dòng là một keyword, trim whitespace, bỏ dòng trống.
- Nếu file không tồn tại hoặc không có keyword hợp lệ, tạo/khởi tạo với keyword mặc định `Kim cương`.
- N mặc định `5`, cho phép truyền qua CLI, ví dụ `--top-n 5`.
- Có tùy chọn output directory, profile directory, log level và resume nếu cần.
- Validate N là integer > 0.
- Không hard-code N trong collector.
- Config phải có một nguồn sự thật duy nhất.

### Acceptance
- `python -m ... --help` hoạt động.
- CLI mặc định chạy với keyword `Kim cương`, N=5.
- Có test cho input thiếu, input rỗng, duplicate keyword và N không hợp lệ.
