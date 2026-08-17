# PHASE 08 — Production Refactor và Documentation

## Nhiệm vụ
Sau khi pipeline thật chạy được, refactor.

### Kiểm tra
- Separation of concerns.
- Typed interfaces/dataclasses hoặc tương đương.
- Config centralization.
- Logging structured.
- Retry/backoff hợp lý.
- Resource cleanup.
- Idempotency.
- Stable schema.
- Cross-platform path handling.
- Secrets/config không hard-code.
- Tests cho parser, dedupe, checkpoint, validator; browser integration test nếu môi trường cho phép.

### README.md
Phải mô tả chính xác:
- mục tiêu
- architecture
- requirements
- cài đặt
- Cloakbrowser configuration
- input
- CLI
- output schema
- checkpoint/resume
- troubleshooting
- limitations/ToS
- ví dụ chạy mặc định
- QA command

### requirements.txt
Generate từ dependency thực tế source đang import; không thêm dependency không dùng.
