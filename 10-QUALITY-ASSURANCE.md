# QUALITY ASSURANCE — Global Project Gate

## Vai trò
Bạn là QA gate cuối cùng, độc lập với collector.

## Checklist bắt buộc
- [ ] Source code tồn tại và là code thật.
- [ ] CLI entry point chạy được.
- [ ] Cloakbrowser thực sự được sử dụng.
- [ ] Persistent profile/session hoạt động.
- [ ] `Kim cương` được xử lý khi dùng default input.
- [ ] N mặc định = 5.
- [ ] Top N video là dữ liệu thật.
- [ ] Không duplicate video ID.
- [ ] Comment/reply là dữ liệu thật.
- [ ] Có relation parent/reply.
- [ ] Không dummy/synthetic records.
- [ ] JSON đọc được.
- [ ] CSV đọc được.
- [ ] Parquet đọc được.
- [ ] Counts giữa các format nhất quán.
- [ ] Checkpoint có dữ liệu thật.
- [ ] Resume test đã được thực thi.
- [ ] Output không chỉ pass syntax.
- [ ] README phản ánh code hiện tại.
- [ ] requirements.txt phản ánh dependency hiện tại.
- [ ] Logs có evidence của execution.

## QA procedure
1. Xóa/đổi tên output test nếu cần theo cách an toàn.
2. Chạy CLI từ source.
3. Đọc output bằng code độc lập với collector.
4. Tính lại counts.
5. So sánh checkpoint.
6. Kiểm tra sample records và quan hệ parent.
7. Kiểm tra tất cả file formats.
8. Ghi QA report.
9. Nếu fail, trả về phase tương ứng; không đánh dấu completed.

## Definition of Done
Chỉ báo PASS khi tất cả acceptance criteria đã có evidence.
