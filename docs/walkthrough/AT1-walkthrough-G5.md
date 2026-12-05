# Walkthrough với người dùng tiềm năng thật (AT1) — nhóm G5

Yêu cầu final, mục 5 (Application): *"…ít nhất một walkthrough với người dùng tiềm năng thật."* Kết quả walkthrough được ghi nhận **sau** khi đặt tag `final`. Vì vậy báo cáo final (hạn chế (9)) vẫn ghi là chưa làm; tài liệu này bổ sung kết quả.

## Thông tin buổi walkthrough

| Mục | Nội dung |
|---|---|
| Người dùng | Một đồng nghiệp của Hà Thanh Bình, không thuộc nhóm; người dùng tiềm năng của công cụ. Để ẩn danh vì repo công khai |
| Người hướng dẫn / quan sát | Hà Thanh Bình |
| Ngày | Chiều 05/12/2026 |
| Thời lượng | 30 phút |
| Giao diện / phiên bản | Web UI v2, chế độ Live (`cd agent && ./start.sh`); commit [cần bổ sung] |
| Model | [cần bổ sung, vd. `ag/gemini-4-hydrogen-medium`] |
| Kịch bản (do người dùng tự viết) | Điều khiển LED 7 đoạn (người dùng gọi là "LED 8 đoạn", tức tính cả dấu chấm) đếm ngược từ 9 về 0. Prompt: *"i want to write code for esp32 to control a 7-segments led count down from 9 to 0"* |
| Chip / bo mạch | ESP32 |
| Mã có được nạp lên bo không | Có. Nạp lên bo và chạy thành công (LED đếm ngược 9 → 0), theo tường thuật của Hà Thanh Bình |
| Run ID / trace | **Không lưu lại** (máy của Hà Thanh Bình). Xem phần "Chạy tái hiện" bên dưới |
| Nguồn ghi nhận | Tường thuật của Hà Thanh Bình sau buổi làm. Không có ghi âm hay biểu mẫu khảo sát |

## Kết quả quan sát

**Giao diện: chưa thân thiện với người mới.**
- Người dùng chưa quen giao diện và cần anh Bình hướng dẫn mới dùng được.
- Nhận xét của người dùng: giao diện "còn chưa thân thiện với người dùng lắm".

**Chức năng của agent: đánh giá tốt.** Người dùng đánh giá agent làm "rất tốt", cụ thể:
- **Hỏi ý kiến thay vì tự quyết** khi yêu cầu còn thiếu thông tin. Đây đúng là hành vi HITL mà hệ thống được thiết kế để có (cơ chế interrupt `ask_human`).
- **Giải thích rõ ràng cách làm.**
- **Kiểm chứng đầy đủ, kỹ lưỡng** trước khi đưa ra kết quả: tra tài liệu, simulator/Gate.

## Đối chiếu với kết quả đánh giá

- Nhận xét "hỏi thay vì tự quyết" khớp với số đo HITL trên split test: Precision 100 % (không hỏi thừa), nhưng Recall 66,7 % (agent vẫn bỏ sót một số trường hợp đáng hỏi). Một buổi walkthrough không đủ để kết luận gì thêm về Recall.
- Nhận xét về giao diện là phát hiện mới. Bộ đánh giá tự động không đo được điều này, vì harness không đi qua giao diện.

## Hạn chế của walkthrough

- Chỉ **một** người dùng, **một** kịch bản. Kết quả mang tính định tính, không khái quát được.
- Người dùng có người hướng dẫn kèm bên cạnh, nên chưa đo được khả năng tự dùng.
- Ghi nhận là tường thuật lại qua thành viên nhóm, không phải phiếu khảo sát có cấu trúc. Người hướng dẫn quen biết người dùng, nên có thể có thiên lệch tích cực.

## Việc rút ra

1. ~~Sửa nhãn trạng thái Gate~~: **đã làm** (D59, xem phần chạy tái hiện).
2. **Hướng dẫn ngay trên giao diện:** vài prompt mẫu, giải thích ngắn các panel (Plan, Pin Map, Gate, thẻ phê duyệt) và luồng phê duyệt/hỏi lại.
3. **Lặp lại walkthrough không có người hướng dẫn,** với 2–3 người dùng và phiếu ghi chép có cấu trúc: hoàn thành task không, thời gian, số lần cần trợ giúp, mức tin tưởng 1–5.

## Chạy tái hiện (05/12/2026, tối) — không phải lần chạy gốc của walkthrough

Lần chạy gốc trên máy Hà Thanh Bình không được lưu. Để có log và ảnh minh hoạ, nhóm chạy lại **đúng prompt của người dùng**, không sửa gì, trên Web UI v2:
- **Khởi động:** `cd agent && ./start.sh --port 18765`
- **Model:** `ag/gemini-4-hydrogen-medium`
- **Code:** tag `final` + commit sau tag; mã agent không đổi so với tag.

Lần chạy này **không phải** lần người dùng thực hiện. Vì vậy nó không chứng minh các nhận xét của người dùng; nó chỉ cho thấy hệ thống phản hồi thế nào với cùng prompt.

| Mục | Kết quả |
|---|---|
| Run ID / project | `416f76dfa240` / `live-bq5p0o` |
| Trạng thái | `answered`. 86 s tường; 10 lời gọi LLM; 46 lời gọi công cụ do agent gọi (63 tính cả lời gọi nội bộ của Gate); ≈ 0,0235 USD |
| Kế hoạch | 5 bước, 3 lần lập lại kế hoạch: set target → chọn 7 GPIO an toàn → tra thanh ghi/thông số điện → viết mã, mô phỏng, chạy DRC → trả lời |
| Mã sinh ra | Bare-metal C cho ESP32: 7 đoạn a–g trên GPIO18, 19, 21, 22, 23, 25, 26 (tránh chân strapping/flash); IO_MUX `MCU_SEL=2`; GPIO Matrix `OUT_SEL=0x100`; ghi nguyên tử qua `GPIO_OUT_W1TS/W1TC`; bảng mã 0–9; đếm 9 → 0 bằng vòng trễ bận. Mỗi địa chỉ thanh ghi có trích trang ESP32 TRM/Datasheet |
| Hỏi lại người dùng | **Không hỏi** (`asks: 0`). Agent tự giả định LED cathode chung và tự chọn chân, nhưng **nêu rõ giả định** và cách đổi sang anode chung. Khác với buổi walkthrough (người dùng nhận xét agent "hỏi ý kiến thay vì tự quyết"): hành vi hỏi lại không ổn định giữa các lần chạy, khớp với Recall HITL 66,7 % đo trên test |
| Board State / DRC | ESP32, 3,3 V, 7 chân `GPIO_OUT`; DRC 8/8 luật pass |
| Gate | Lần finish 1 bị **từ chối**: G2 fail vì `G2-UNMODELED`, simulator không mô phỏng được GPIO ESP32. Lần 2 được chấp nhận: G1/G3/G4 pass, G2/G5 **skipped**, agent miễn trừ R1–R7 kèm lý do |
| Lỗi công cụ | 0 lỗi thread SQLite. Các lời gọi `ok=false` là kết quả nghiệp vụ (`run_drc`) hoặc lời gọi nội bộ của Gate (`analyze_c_code`) |
| Nạp lên bo | **Không**: lần tái hiện chưa được nạp/kiểm trên phần cứng |

**Ảnh chụp** (`reproduction/screenshots/`):
- `01-prompt.png`: nhập prompt.
- `02-running.png`: đang chạy (INTAKE, guardrail đầu vào PASS).
- `03-done-top.png`: kết quả, kế hoạch 5 bước.
- `04-done-fullpage.png`: toàn trang, gồm trace.
- `05-boardstate-gate-panel.png`: Board State, Pin Map, các ô Gate.

**Log:**
- `reproduction/run_416f76dfa240.jsonl`: 96 sự kiện của runtime.
- `reproduction/answer_416f76dfa240.md`: câu trả lời đầy đủ.
- 2 dòng `question`/`answer` trong `agent/logs/audit.jsonl`.

### Phát hiện thêm về giao diện, củng cố nhận xét "chưa thân thiện"

Huy hiệu trạng thái hiển thị **"✔ Hoàn tất (Gate G1–G5 PASS)"** và **"G1–G5 PASS"**, trong khi G2 và G5 thực tế là `skipped` (ô G2/G5 tô đỏ ngay bên dưới). Dòng "Simulator PASS: 0 vi phạm" cũng không nói rằng toàn bộ thanh ghi GPIO ESP32 là *unmodeled*. Nguyên nhân: nhãn được viết cứng trong `agent/ui/static/index.html` (dòng 713, 800, 926) và hiện ra mỗi khi run kết thúc `answered` hoặc khi `gate.passed`. Người dùng mới dễ hiểu nhầm rằng mọi cổng kiểm đều đã qua.

**Đã sửa trên `master` sau tag (D59).** Hàm `gateLabel()` trong `index.html` chỉ hiện "G1–G5 PASS" khi mọi cổng đang bật đều pass; nếu không, hiện *"Hoàn tất — Gate Chấp nhận: G1·G3·G4 pass; G2 skipped, G5 skipped"* (huy hiệu rút gọn *"Chấp nhận · G2, G5 skipped"*, màu vàng). Dòng Simulator nói rõ khi chip không có mô hình và liệt kê số thanh ghi *unmodeled*. Test: `agent/tests/test_ui_gate_label.py` (đỏ trên mã cũ, xanh sau sửa). Kiểm trên trình duyệt bằng hai lần chạy lại cùng prompt (`c82416ac0f19`, `693b0c0b4034`): ảnh `06-after-fix-top.png`, `07-after-fix-gate-panel.png`. Tag `final` vẫn chứa giao diện cũ.
