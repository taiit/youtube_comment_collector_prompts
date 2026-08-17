# PHASE 04 — Thu thập toàn bộ Comment và Reply

## Nhiệm vụ
Với từng video hợp lệ, mở video bằng browser và thu thập comment/reply.

### Bắt buộc
- Chờ phần comment xuất hiện.
- Scroll/load theo nhiều vòng cho tới khi không còn content mới trong giới hạn/điều kiện dừng rõ ràng.
- Expand/load thêm reply khi UI cung cấp.
- Theo dõi progress bằng ID comment/reply để tránh duplicate.
- Thu thập các trường thực tế có thể xác định: video_id, comment_id, parent_comment_id, author/display name nếu hiển thị, text, like_count nếu hiển thị, published time nếu hiển thị, reply/depth, URL/video URL, collected_at.
- `share` chỉ thu thập nếu YouTube UI/API thực tế cung cấp một giá trị có nghĩa; không bịa.
- Phân biệt comment top-level và reply.
- Không đánh đồng "đã scroll hết viewport" với "đã lấy hết comments".

### Điều kiện dừng
Kết thúc khi UI/API không sinh thêm comment/reply sau số vòng ổn định được cấu hình, đồng thời kiểm tra trạng thái loading/end-of-list. Có safety limit để tránh loop vô hạn nhưng phải log rõ.

### Acceptance
- Ít nhất một video có comment thực tế được thu thập.
- Có parent-child relation cho reply.
- Không dummy/placeholder.
- Có thống kê trước/sau dedupe.
