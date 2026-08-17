# PHASE 03 — Search YouTube và Top N Videos

## Nhiệm vụ
Với từng keyword, dùng browser tìm YouTube và lấy top N video.

### Quy trình
1. Mở YouTube/search bằng keyword.
2. Chờ DOM/UI ổn định.
3. Trích xuất URL video, video ID, title và metadata hữu ích.
4. Chuẩn hóa URL và loại duplicate.
5. Chọn đúng N video đầu tiên theo thứ tự kết quả thực tế.
6. Lưu ngay kết quả theo keyword để có khả năng resume.

### Bắt buộc
- Không giả lập video.
- Không dùng danh sách video hard-code.
- Selector/locator phải tập trung trong adapter để dễ bảo trì.
- Có validation video ID/URL.
- Nếu ít hơn N video thực tế, ghi trạng thái và lý do; không tạo record giả.

### Acceptance
- Với mặc định `Kim cương`, N=5, output video chứa dữ liệu thật.
- Kiểm tra số lượng theo từng keyword.
- Có trace/log URL và trạng thái search.
