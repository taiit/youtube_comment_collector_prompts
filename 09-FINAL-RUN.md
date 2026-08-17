# PHASE 09 — Final Real Execution

## Nhiệm vụ
Thực thi end-to-end bằng CLI entry point thật.

### Default run
- Input: `input/keywords.txt`
- Default keyword nếu cần: `Kim cương`
- N=5
- Browser: Cloakbrowser persistent profile/session

### Bắt buộc
- Không bypass bước thu thập.
- Không tạo dummy.
- Chờ hoàn thành.
- Đọc toàn bộ output sau run.
- Đối chiếu từng keyword với N.
- Đối chiếu từng video với comment data.
- Kiểm tra JSON/CSV/Parquet.
- Kiểm tra checkpoint.
- Nếu có lỗi, quay lại Phase 07.
- Chỉ khi tất cả pass mới sang QA.
