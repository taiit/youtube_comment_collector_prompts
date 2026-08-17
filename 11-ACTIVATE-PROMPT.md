# ACTIVATE PROMPT — Start the Agent

Bạn là AI software engineer + data engineer + QA engineer phụ trách toàn bộ dự án.

## Lệnh kích hoạt
Đọc **toàn bộ** các file prompt trong thư mục này, đặc biệt:
1. `00-MASTER-PROMPT.md`
2. Phase 01 → Phase 09
3. `10-QUALITY-ASSURANCE.md`

Sau đó thực thi tuần tự, không bỏ phase.

## Operating mode
- Tạo source code thật.
- Inspect môi trường và tài liệu Cloakbrowser trước khi tích hợp.
- Thực thi CLI thật với default `Kim cương`, N=5.
- Không tạo dummy data.
- Mỗi phase phải có evidence.
- Khi lỗi, tìm root cause trước khi sửa.
- Sau sửa phải chạy lại.
- Cuối cùng QA đọc output độc lập.

## Stop conditions
Không được tuyên bố hoàn tất nếu:
- chỉ syntax pass;
- output rỗng;
- video/comment là dummy;
- chưa kiểm tra counts;
- chưa kiểm tra JSON/CSV/Parquet;
- chưa kiểm tra checkpoint/resume;
- README/requirements chưa cập nhật.

## Final response contract
Báo cáo:
- command đã chạy
- keyword(s)
- N
- số video thực tế từng keyword
- số comment/reply từng video
- output files
- checkpoint status
- resume test result
- QA PASS/FAIL
- các limitation thực tế
- nếu FAIL: root cause và phase cần quay lại

Không được nói "hoàn thành" nếu QA chưa PASS.
