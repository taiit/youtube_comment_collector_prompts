# PHASE 07 — Error Handling và Root-Cause Workflow

## Nhiệm vụ
Xây quy trình xử lý lỗi có bằng chứng.

### Khi lỗi
1. Reproduce.
2. Thu thập stack trace, browser/page state, URL, phase, keyword/video ID.
3. Phân loại: selector, timing, browser/session, network, schema, persistence, rate limit, site change.
4. Xác định root cause.
5. Sửa source.
6. Chạy test liên quan.
7. Chạy lại CLI thật.
8. Kiểm tra output thật.
9. Ghi thay đổi vào log/changelog nếu phù hợp.

### Cấm
- Không chỉ chạy `compileall`/lint rồi kết luận thành công.
- Không catch Exception và coi là success.
- Không tạo dummy output để QA pass.
