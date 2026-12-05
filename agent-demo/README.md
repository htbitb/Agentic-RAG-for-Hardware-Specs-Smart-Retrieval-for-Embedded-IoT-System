# Minh hoạ trên bo thật: ESP32 PWM 70 % (định tính)

> Đây là **một lần chạy minh hoạ**, không phải số liệu đánh giá. Số liệu đánh giá nằm ở `eval/results/`.

| Mục | Nội dung |
|---|---|
| Ngày, chế độ | 03/12/2026, Web UI v2 Live (`agent/ui/server.py`, Run API) |
| Model | `ag/gemini-4-hydrogen-medium` (temperature 0) |
| Session / qid | `live-j3d9nn` / `ebda3037694e` |
| Câu lệnh | `prompt.txt`: *config pwm for internal led of esp32 with 70% duty cycle* |
| Câu trả lời của agent | `bot_rsp.md` (LEDC HSTIMER0 13 bit, chia 500 = 1 + 244/256 → 5 kHz, duty 5734/8192 ≈ 70 %, `ledc_hs_sig_out0` → GPIO2) |
| Trace | `trace_live-j3d9nn.jsonl` (101 sự kiện, trích từ `agent/logs/audit.jsonl`): ~100 lời gọi công cụ trong 197 s |
| Kiểm chứng trên bo | Nhóm nạp mã lên bo ESP32 DevKit (30 chân); LED GPIO2 sáng (`demo.jpg`). **Chưa đo** tần số/duty bằng oscilloscope hay logic analyzer |

**Giới hạn.** Simulator `hwmodel` không có mô hình hành vi LEDC/GPIO của ESP32 (agent tự ghi miễn trừ requirement); `analyze_c_code`/`compile_check` chỉ hỗ trợ STM32G474. Một ảnh LED sáng không chứng minh duty 70 %.

**Lỗi phát hiện qua lần chạy này (D58).** Cả 17 lời gọi `hw-knowledge` lỗi `sqlite3.ProgrammingError` (kết nối SQLite chỉ-đọc gắn với thread tạo ra nó, trong khi Run API gọi công cụ từ worker thread). Agent vẫn trả lời nhờ chuyển sang `search_manual`/`get_chunk_context`. Đã vá trong `agent/ingestion/hwdb.py` kèm test hồi quy; lỗi không xuất hiện trong raw results test.

**`kqua_kiemchung_sosanh.md`** là bài viết so sánh định tính giữa cách tiếp cận agentic và LLM thông thường. Các nhận định về "generic LLM" trong đó **không** dựa trên lần chạy đo được nào và không được dùng làm bằng chứng trong báo cáo. So sánh đã đo với LLM trần (S0) nằm ở báo cáo, mục 5 (ví dụ Grounded TSR C1/C2: S3@P7 72,0 % so với S0 1,1 %; C3 cả hai đạt 100 %).

**Kiểm chứng sau bản vá (05/12/2026).** Hai run Live liên tiếp trên cùng một tiến trình Web UI, cùng model: `d58_verify/run1_stm32_pa8_approval.jsonl` (PA8 PWM, interrupt phê duyệt ghi file, Gate G1–G5 pass) và `d58_verify/run2_esp32_led.jsonl` (lại prompt ESP32; agent hỏi lại chân LED, được trả lời GPIO2/active-high/5 kHz; G1/G3/G4 pass, G2/G5 skipped). Không lời gọi nào lỗi thread. Mã của run 2 chưa được nạp lên bo.
