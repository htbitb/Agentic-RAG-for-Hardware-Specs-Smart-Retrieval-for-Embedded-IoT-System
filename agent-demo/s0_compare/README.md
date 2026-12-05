# So sánh S0 (LLM trực tiếp) với S3@P7 (agent) trên prompt demo ESP32

Prompt (giữ nguyên, `../prompt.txt`): `config pwm for internal led of esp32 with 70% duty cycle`

- **S0**: chạy ngày 05/12/2026. Dùng đúng cấu hình S0 khi đánh giá (`eval/adapters/direct_llm.py`): cùng model `ag/gemini-4-hydrogen-medium`, temperature 0, system prompt `eval/system_prompts.py::S0_PROMPT`; không công cụ, không truy hồi. Chạy 3 seed, không ghi cache. Câu trả lời: `s0_seed{0,1,2}.md`; số liệu: `runs.jsonl`.
- **S3@P7**: lần chạy Live `live-j3d9nn` (03/12/2026), mã đã được nạp lên bo (`../bot_rsp.md`, `../trace_live-j3d9nn.jsonl`). Lần chạy lại sau bản vá D58 nằm ở `../d58_verify/run2_esp32_led*`.

| | S0 (3 seed) | S3@P7 `live-j3d9nn` |
|---|---|---|
| Cách làm | Driver ESP-IDF `ledc_timer_config` / `ledc_channel_config` (+ phương án Arduino `ledcAttach`/`ledcWrite`) | Ghi thanh ghi trực tiếp: DPORT clock/reset, `LEDC_HSTIMER0_CONF`, `LEDC_HSCH0_*`, định tuyến GPIO Matrix → GPIO2 |
| Thông số chọn | GPIO2, 5 kHz, low-speed mode. Độ phân giải **thay đổi theo seed**: 8 bit / duty 179 (seed 0), 10 bit / 717 (seed 1), 10 bit / 716 (seed 2) | GPIO2, 5 kHz, high-speed timer 13 bit, chia 500, duty 5734/8192 ≈ 70 % |
| Nguồn trích | Không có trích dẫn tài liệu/trang nào | Trích ESP32 TRM / Datasheet có số trang (vd. TRM p.119, 245, 253–256, 630–631) |
| Kiểm chứng trước khi trả lời | Không | 66 lượt tra tài liệu/thanh ghi; simulator (ghi nhận LEDC ESP32 là *unmodeled*); Gate G1/G3 pass, G2/G4/G5 skipped (xem giới hạn ở `../README.md`) |
| Chân LED chưa rõ | Mặc định GPIO2, dặn "kiểm tra sơ đồ bo"; seed 1–2 nhắc trường hợp active-low | 03/12: tự chọn GPIO2. Chạy lại 05/12: **hỏi lại** người dùng chân và mức tích cực trước khi làm |
| Độ trễ | 8,3–12,9 s | 196,6 s |
| Chi phí | ≈ 0,0004 USD / run | ≈ 0,0996 USD (28 lời gọi LLM, 79 lời gọi công cụ) |
| Nạp lên bo | **Chưa thử** | Đã nạp, LED GPIO2 sáng; chưa đo duty |

## Nhận xét (trung thực)

- Với prompt đơn giản và quen thuộc này, mã S0 đọc qua thì **hợp lý**: API ESP-IDF/Arduino dùng đúng, duty ≈ 70 %. Nhiều khả năng nó cũng làm LED sáng. Ca demo này **không** cho thấy "LLM thường sai, agent đúng", và nhóm không nên trình bày như vậy.
- Khác biệt quan sát được nằm ở **khả năng kiểm chứng** chứ không ở việc LED sáng hay không:
  - S0 không dẫn nguồn nào, và thông số đổi theo từng seed.
  - S3@P7 tra TRM, ghi trang trích dẫn, ghi lại trace và Gate; ở lần chạy sau, agent hỏi lại khi thông tin chân LED còn mơ hồ.
  - Cái giá là chậm hơn khoảng 15–20 lần và đắt hơn khoảng 250 lần.
- Khoảng cách đo được giữa hai hệ nằm ở bộ đánh giá, không ở ca demo này: TSR test 68,7 % (S0) so với 85,4 % (S3@P7). Ở nhóm gần với ca demo nhất (C3, sinh mã chức năng một lượt), S0 cũng đạt 100 %. Chênh lệch nằm ở C4 (thiết kế nhiều lượt có xung đột chân/mức áp: 10,0 → 86,7 %, McNemar p = 0,004), C5 (thiếu thông tin, cần hỏi lại: 16,7 → 41,7 %) và C1 (tra cứu số liệu: 70,6 → 94,1 %); xem báo cáo mục 5. Muốn demo trực quan cho thấy khác biệt, nên chọn một ca kiểu C4 (vd. C4-009: nối mô-đun 1,8 V vào chân 3,3 V) thay vì ca LED.
- Muốn có so sánh trực quan công bằng: nạp mã S0 seed 0 lên cùng bo, rồi đo duty của cả hai bằng logic analyzer.
