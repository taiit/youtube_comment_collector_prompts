# PHASE 02 — Cloakbrowser và Persistent Session

## Nhiệm vụ
Tích hợp Cloakbrowser thành browser abstraction production-ready.

### Bắt buộc
- Inspect tài liệu/API thực tế của Cloakbrowser trước khi implement.
- Persistent browser profile/session.
- Browser lifecycle có startup, health check, graceful close/recovery.
- Không new session mỗi keyword/video nếu session hiện tại còn hợp lệ.
- Có timeout, retry có backoff, page-load guard và logging.
- Không tự động vượt CAPTCHA, authentication wall hoặc access control.
- Browser layer không chứa business logic collector.

### Acceptance
- CLI có thể mở YouTube bằng Cloakbrowser thật.
- Session/profile được tái sử dụng.
- Có log browser lifecycle.
- Nếu Cloakbrowser không khả dụng, lỗi phải rõ nguyên nhân và không sinh dummy output.
