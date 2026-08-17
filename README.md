# YouTube Comment Collector

Collector Python dùng Cloakbrowser persistent profile để tìm top N video YouTube theo từng keyword, tải comment/reply từ UI thật, checkpoint theo từng mốc an toàn và xuất đồng thời JSON, CSV, Parquet.

## Kiến trúc

- `config.py`: contract input và cấu hình duy nhất.
- `browser.py`: lifecycle, health check, retry và persistent Cloakbrowser context.
- `youtube.py`: adapter selector YouTube, search, continuation, reply và dedupe bằng ID thật.
- `storage.py`: atomic JSON/CSV/Parquet và checkpoint.
- `validation.py`: data-quality gate; trả exit code khác 0 nếu output lỗi.
- `cli.py`: điều phối pipeline và resume.

## Yêu cầu và cài đặt

- Windows và Python 3.12+
- Network có thể truy cập YouTube

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m cloakbrowser install
.\.venv\Scripts\python.exe -m pip install --no-build-isolation -e .
```

Cloakbrowser 0.5.1 được dùng qua `launch_persistent_context`; binary được cài bằng CLI chính thức. Profile mặc định là `.browser-profile` và được tái sử dụng giữa các lần chạy. Có thể thêm `--headed` để quan sát browser.

## Input và CLI

`input/keywords.txt` chứa một keyword mỗi dòng. Dòng trống và duplicate bị loại. Nếu file thiếu/rỗng, chương trình tạo file UTF-8 với `Kim cương`.

Chạy mặc định (keyword từ file, N=5, headless, output vào `output/`):

```powershell
.\.venv\Scripts\python.exe -m youtube_collector
```

Các tùy chọn:

```powershell
.\.venv\Scripts\python.exe -m youtube_collector --help
.\.venv\Scripts\python.exe -m youtube_collector --top-n 5 --resume
.\.venv\Scripts\python.exe -m youtube_collector --output-dir output --validate-only
```

`--keywords-file`, `--output-dir`, `--profile-dir`, `--log-level`, `--resume`, `--headed` đều có thể cấu hình. `--top-n` bắt buộc là số nguyên dương.

## Desktop GUI

Khởi động giao diện bằng một trong hai lệnh:

```powershell
.\.venv\Scripts\python.exe -m youtube_collector.gui
youtube-comment-collector-gui
```

GUI dùng nguyên pipeline CLI và cung cấp:

- chọn keywords file, output directory và persistent profile;
- cấu hình Top N, log level và headed/headless browser;
- `Start new run`, `Resume`, `Validate output` và `Stop`;
- log realtime, exit status và tổng video/comment/reply từ checkpoint;
- live log được truyền và hiển thị bằng UTF-8, hỗ trợ đầy đủ tiếng Việt trên Windows;
- mở nhanh output directory.

Nút `Stop` kết thúc process đang chạy nhưng giữ mọi checkpoint đã persist. Dùng `Resume` để tiếp tục. Không chạy đồng thời nhiều GUI/process với cùng một profile directory.

example:
```powershell
python.exe -m youtube_collector --keywords-file .\input\.\input\keywords_anime.txt --output-dir out_anime --top-n 5 --resume
```
## Output schema

Mỗi dataset có ba format `.json`, `.csv`, `.parquet`:

- `videos`: `keyword`, `rank`, `video_id`, `title`, `url`, `channel`, `published_text`, `view_count_text`.
- `comments`: `video_id`, `comment_id`, `parent_comment_id`, `author`, `text`, `like_count`, `published_text`, `is_reply`, `depth`, `video_url`, `permalink`, `collected_at`.
- `checkpoint.json`: schema version, keyword status, per-video status/count/error reason, timestamps và aggregate counts.

`share` không được xuất vì YouTube comment UI không cung cấp share count có nghĩa. Giá trị like/time giữ nguyên text UI để không bịa phép chuyển đổi locale.

## Checkpoint/resume

Output được ghi atomic sau search, khi có batch comment mới và khi kết thúc video. `--resume` nạp dữ liệu đã persist, bỏ qua video có trạng thái hoàn tất, tiếp tục video `in_progress`, dedupe bằng `comment_id`, và reconcile reply không có parent. Không dùng `--resume` sẽ tạo một run mới tại output directory được chọn.

## QA và test

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m youtube_collector --output-dir output --validate-only
.\.venv\Scripts\python.exe tools\qa_output.py output 5
```

## Troubleshooting và giới hạn

- `ERR_NETWORK_ACCESS_DENIED`: network sandbox đang chặn browser; cần cho phép process truy cập YouTube.
- Profile launch exit code 21: một Chromium process khác còn giữ profile; đóng đúng process của profile đó rồi resume.
- Selector/UI change: collector fail rõ và log URL/phase thay vì sinh output giả.
- Video có 0 comment hoặc comment bị tắt được ghi trạng thái/lý do trong checkpoint.
- Dataset có thể hợp lệ với `replies=0` khi UI không cung cấp reply; nếu reply tồn tại, validator vẫn bắt buộc parent ID hợp lệ.
- Collector dừng sau số vòng ổn định hoặc safety limit cấu hình; trạng thái `safety_limit` được ghi rõ.
- Không vượt CAPTCHA, login/access wall; không cam kết tránh rate limit. Người vận hành chịu trách nhiệm tuân thủ YouTube Terms of Service, robots policy và quy định dữ liệu cá nhân áp dụng.
