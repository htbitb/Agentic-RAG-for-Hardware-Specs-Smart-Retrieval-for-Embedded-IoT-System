# Agentic RAG for Hardware Specs (STM32G474 / ESP32 / nRF52840 / FreeRTOS)

Agent thiết kế phần cứng nhúng cho môn **CO5151 Advanced Agentic AI (HK261)**. Dự án đã nâng cấp từ v1 (vòng ReAct tra cứu chỉ đọc) lên **v3 (`S3@P7` + Web UI v2)**:
- dữ liệu kỹ thuật thật từ 3 CMSIS-SVD và 6 PDF chính hãng (4.520 trang);
- Board State event-sourced và 8 luật DRC;
- sandbox mô phỏng thanh ghi (`hwmodel`), solver timer và kiểm biên dịch `clang -fsyntax-only`;
- runtime state machine có kế hoạch (`update_plan`), ngân sách, checkpoint SQLite và resume;
- Verification Gate xác định G1–G5;
- Action Policy Engine + taint tracking + Guardrail v2 theo rail/lớp chân (P6);
- Lesson & Project Memory xuyên phiên có chống đầu độc (P7);
- human-in-the-loop qua interrupt/resume (`clarify`, `choice`, `approval`) trên cả Run API lẫn Web UI v2 (P8);
- harness đánh giá chung cho 5 hệ (S0, S1, S2, S2D, S3) với khoá băm grader `eval/GRADER_LOCK.json` (P9).

| Thư mục | Nội dung |
|---|---|
| `agent/` | Hardware Co-Design Agent v3: runtime, Gate G1–G5, Policy Engine, Lesson Memory, 4 MCP server, `hwmodel/`, Web UI v2 (`agent/README.md`) |
| `native-RAG/` | Baseline Native RAG (S1) |
| `eval/` | Harness đánh giá, 148 task C1–C8/C10 + C9/FI, grader xác định, `GRADER_LOCK.json`, kết quả `eval/results/test_p7/` (`eval/README.md`) |
| `corpus/` | Corpus chung: 6 PDF chính hãng, 3 SVD, CMSIS headers, `manifest.yaml` |
| `snapshots/` | Các phiên bản agent đóng băng (`agent_v1`, `agent_p1`, `agent_p4`, `agent_p5`, `agent_p7`) |
| `docs/` | Kiến trúc (`docs/architecture.md`), báo cáo final D3 (`docs/reports/final-report/final-report.pdf`) và slide final (`docs/reports/slides/slides_final.pdf`, sinh bởi `build_final_slides.js`) |
| `agent-demo/` | Minh hoạ định tính trên bo ESP32 thật (prompt, câu trả lời, trace `live-j3d9nn`, ảnh) — xem `agent-demo/README.md` |
| `plan/` | Kế hoạch (`AgenticUpgradePlan.md`), sổ quyết định (`DECISIONS.md`, D01–D58), tiến độ từng pha, review mù và demo |

## Trạng thái (2026-12-05, bản nộp final — nhóm G5, Application Track)

- **Đánh giá split `test` niêm phong (P9, `eval/GRADER_LOCK.json` verified `lock OK`):**
  - Lõi `eval/results/test_p7/` (98 task × 3 seed × 5 hệ = 1.470 run, model `ag/gemini-3.8-flash-medium`): **S3@P7 đạt 85,4% TSR** [78,9–91,2] (89,1% theo nhãn mù độc lập) so với S0 68,7% (+16,7 điểm, $p<0{,}001$) và S2D 55,4% (+29,9 điểm, $p<0{,}001$); nổi bật ở C4 nhiều lượt có xung đột (86,7% vs 10,0%, $p=0{,}004$).
  - Mở rộng: `test_fi/` (Recovery Rate **101%** vs S2D **79%**), `test_c9/` (Robustness **98%** vs S0 **99%**), `test_a7_c6c7/` (bỏ guardrail làm C6 tụt **80% → 60%**), `test_p5_c6c7/` (C6 70% vs S3@P7 80%).
  - **Ablation đối chứng cặp trên model thứ hai `ag/gemini-4-hydrogen-medium`** (D57, 330 run, 0/330 lỗi hạ tầng, chi phí API mới `~$11,6`, tại `eval/results/test_g4h_{ctrl,a6_c5,a5_c4c10,a2_c4,a3a4_c3c4}/`): đối chứng giữ C3 100%, C4 96,7% (42/42 chủ động), C5 41,7%, C10 100%; tắt HITL **`A6`** làm C5 tụt một nửa **`41,7% → 20,8%`** (riêng nhóm thiếu thông tin **`66,7% → 8,3%`**); tắt Reflection **`A4`** làm Replan tụt `100% → 28,6%` và `escalated` tăng `0% → 13,9%`; `A2`/`A3`/`A5` bão hoà TSR trên model suy luận mạnh (H4 hiệu ứng rỗng).
- **Hoàn thiện hậu test (D56, không sửa `snapshots/agent_p7/` hay `GRADER_LOCK.json`):** đã vá lỗi gán điện áp đa chip trong guardrail (`C5-012`), hoàn thiện Web UI v2 hỗ trợ Live HITL interrupt/resume (`clarify`, `choice`, `approval`) + Plan diff / Pin Map / Budget meter, cập nhật sơ đồ kiến trúc `S3@P7`, báo cáo D3 và slide vòng 1.
- **Hậu test (D58):** vá lỗi SQLite gắn thread ở đường Live (Run API/Web UI v2) phát hiện qua minh hoạ ESP32 (`agent-demo/`), kèm test hồi quy; không ảnh hưởng số liệu test.
- **Còn mở:** đo snapshot hậu test trên C5-012, chạy `A1`, kiểm tra `A2`/`A3`/`C7` trên model nhẹ hơn, người duyệt độc lập cho `C7 v2`/`C10`, walkthrough với người dùng ngoài nhóm.

## Tái lập & khởi chạy nhanh

**Một lệnh chạy hệ thống** (sau khi tạo `agent/.env`): `cd agent && ./start.sh --install` → Web UI v2 tại `http://localhost:8000` (11 kịch bản replay không cần khoá API; chế độ Live cần khoá).

**Một lệnh tái lập bảng kết quả** (offline, đọc raw results, không gọi API):
```bash
eval/.venv/bin/python -m eval.report --run eval/results/test_p7            # bảng chính, hình, CI, McNemar
eval/.venv/bin/python -m eval.tools.seed_table eval/results/test_*          # TSR theo seed (mean ± SD), USD/run, latency
```
Phát lại toàn bộ đánh giá từ cache đã commit: `eval.run ... --cache replay` (0 USD). Chạy live (`--cache record`) tốn chi phí API (bảng chính ~$14,5 cho 1.470 run, ~11 giờ tường theo `report.md`: 39.729 s) và gateway đã gỡ `gemini-3.8-flash` từ 02/12/2026, nên số mới sẽ khác. Phần cứng: laptop không cần GPU, cần `clang`; minh hoạ ESP32 cần bo vật lý. Chi tiết: báo cáo, Phụ lục A.

- Môi trường ghim (Python 3.11): `agent/requirements.lock.txt`, `eval/requirements.lock.txt`, `native-RAG/requirements.lock.txt`.
- Tạo `agent/.env` từ `agent/.env.example` (hoặc `agent/.env.example.txt`). **Không bao giờ commit `.env`.**
- Chạy Web UI v2 (hỗ trợ cả 11 kịch bản replay lẫn Live `/api/runs`): `cd agent && ./start.sh --install`.
- Kiểm thử & xác minh khoá:
  ```bash
  agent/.venv/bin/python -m pytest agent/tests -q
  eval/.venv/bin/python -m pytest eval/tests -q -m "not integration"
  eval/.venv/bin/python -m eval.tools.lock_graders --verify
  eval/.venv/bin/python -m eval.tools.verify_tasks
  ```
