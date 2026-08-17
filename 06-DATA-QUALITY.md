# PHASE 06 — Data Validation và QA nội bộ

## Nhiệm vụ
Xây validator đọc chính output thật.

### Kiểm tra
1. File tồn tại.
2. JSON/CSV/Parquet mở được.
3. Không rỗng ngoài trường hợp có lý do được ghi nhận.
4. Video count theo keyword.
5. Unique video IDs.
6. Comment count theo video.
7. Unique comment IDs.
8. Reply có parent_comment_id hợp lệ khi quan hệ parent tồn tại.
9. Required fields không null bất thường.
10. Không có dummy markers, placeholder hoặc synthetic IDs.
11. Counts trong checkpoint khớp dữ liệu thực.
12. CSV/Parquet/JSON không mâu thuẫn ở các field cốt lõi.

### Quan trọng
Không đặt ngưỡng "phải có comment" một cách máy móc nếu video thực tế không có comment hoặc comments bị YouTube hạn chế; thay vào đó phải kiểm chứng bằng browser evidence và ghi trạng thái.

### Acceptance
Validator exit code non-zero khi phát hiện lỗi chất lượng.
