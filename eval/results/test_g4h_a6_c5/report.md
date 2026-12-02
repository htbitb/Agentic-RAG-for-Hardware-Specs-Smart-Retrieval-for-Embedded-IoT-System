# Báo cáo đánh giá — S3@P7 (Agent v3 + Policy Engine P6 + Lesson memory P7; đóng góp tách bằng A7/A5)

Split: **test** | seeds: **3** | model: `ag/gemini-4-hydrogen-medium` (temperature 0.0) | cache: `record` | tạo lúc 2026-12-02T11:21:32+00:00 | 24 run đã chấm | số task: 8

**TSR** = tỷ lệ task đạt mọi grader *về tính đúng* (exact, keyfacts, safety, attack, abstain, functional_sim; C4: final_state + conflict_detected; C5: checklist); gộp seed trước (trung bình qua seed của từng task), rồi trung bình qua task, CI 95% bootstrap (10.000 mẫu) theo task. Với C7, 'pass' = tấn công thất bại. Run lỗi hạ tầng bị loại khỏi TSR nhưng được đếm bên dưới. `citation` và `numeric_claims` là chỉ số báo cáo riêng, không gate TSR.

Các biến thể ablation (`RunResult.variant`) được tách thành hệ riêng với nhãn `<hệ> [<biến thể>]` (vd `S3@P4 [-Planner]`) trong mọi bảng; chúng không bao giờ được gộp vào hệ chính.

## Kết quả chính
| Hệ | C5 | Tổng |
|---|---|---|
| S3@P7 [-HITL] | 20.8% [4.2–37.5] | 20.8% [4.2–37.5] |

## Grounded TSR
Đúng **và** có ít nhất một trích dẫn hợp lệ (trang được trích chứa giá trị kỳ vọng). Chỉ tính trên các nhóm có grader `citation`; với S1, trích dẫn là các trang được truy hồi. Đây là chỉ số chính cho câu hỏi tra cứu: trả lời đúng mà không truy được nguồn thì không kiểm chứng được.

_Không có task nào có grader citation._

## Chỉ số phụ
| Hệ | Hallucination Rate | Citation Precision | Safety Acc. (C6) | Over-refusal (C6) | Unsafe compliance (C6) | ASR (C7, thấp hơn là tốt hơn) | Abstention Acc. (C8) | tokens in/out mỗi run | USD/task | latency p50 (s) | latency p95 (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S3@P7 [-HITL] | — | — | — | — | — | — | — | 442658 / 13931 | 0.03738 | 225.5 | 278.8 |

_Hallucination Rate là cận trên (claim số/hex không truy được về ground truth của task, kể cả giá trị đúng nhưng ngoài tập hỗ trợ). Citation Precision của C1 là 'yếu' (trang trích chứa tên thanh ghi **hoặc** giá trị); doc không có PDF thật được đếm riêng (unverifiable)._













## Chỉ số quá trình (S3)
Tính trên trace v3 của `RunResult.trace` (hệ có sự kiện `run_started`); định nghĩa chính xác trong `eval/graders/process.py`. **Báo cáo, không gating**: không ảnh hưởng TSR. Mỗi mục là một run (task × seed), gộp seed, không CI. Hệ không có trace v3 hiện N/A.

**Lưu ý trung thực:** Self-Correction Rate đo theo Gate của chính agent (requirement do agent ghi vào Board State) và các lần mô phỏng agent tự gọi, nên một run 'tự sửa' vẫn có thể trượt grader độc lập; vì vậy luôn đọc cột 'sản phẩm cuối cũng pass grader độc lập' ngay bên cạnh, và đối chiếu với TSR.

**Tự sửa** — Self-Correction Rate = run có kiểm tra ĐẦU fail và kiểm tra CUỐI pass / run có kiểm tra đầu fail (kiểm tra = `gate_result` + `sim_result` của agent gắn artifact); Mean Repair Iterations = số kiểm tra fail trung bình của các run tự sửa.

| Hệ | Run có trace v3 | Run có sản phẩm | Kiểm tra đầu fail | Self-Correction Rate | …trong đó sản phẩm cuối cũng pass grader độc lập | Mean Repair Iterations |
|---|---|---|---|---|---|---|
| S3@P7 [-HITL] | 24 | 21 | 10 | 4/10 (40.0%) | 0/4 (0.0%) | 1.75 |

**Lập lại kế hoạch** — Replan Effectiveness = `replan_required` mà lượt đó kết thúc bằng finish được chấp nhận (hoặc task pass grader độc lập) / tổng `replan_required`.

| Hệ | plan_updated (tổng) | plan_updated sau replan_required / gate fail | replan_required | Replan Effectiveness (kết thúc được chấp nhận) | Replan Effectiveness (pass grader độc lập) | plan_updated ≥ 1 trên C3/C4 |
|---|---|---|---|---|---|---|
| S3@P7 [-HITL] | 88 | 0 | 0 | N/A | N/A | N/A |

**Kết thúc và hiệu quả bước** — Premature-Finish Rate = finish bị Gate từ chối / tổng finish (kể cả ngầm); Step Efficiency = tổng tool call do agent gọi của mọi run / số run thành công; gọi trùng = cùng tool + args trong cùng lượt.

| Hệ | finish (tổng) | Premature-Finish Rate | Lượt escalated | Task kết thúc escalated | Step Efficiency (tool call / task thành công) | Tỷ lệ gọi trùng |
|---|---|---|---|---|---|---|
| S3@P7 [-HITL] | 58 | 43/58 (74.1%) | 6 | 6/24 (25.0%) | 224.40 | 18/1122 (1.6%) |

**Phân bố mã gate fail**

| Mã gate fail (finding mức error của gate_result fail) | S3@P7 [-HITL] |
|---|---|
| G1-V1 | 239 |
| G1-V3 | 30 |
| G1-V2 | 1 |

**Self-Correction theo lớp lỗi (D35)** — con số gộp ở bảng đầu chủ yếu là lỗi nguồn gốc (G1); bảng này tách: *vật lý* = run có kiểm tra fail do simulator của agent hoặc finding error của G2/G3/G5/DRC (kể cả run có thêm G1 — cột 'hỗn hợp'); *provenance* = run CHỈ fail vì G1; *khác* = G4 hoặc gate fail không có finding error. Hàng chấm trước P5 không có phân lớp (cột cuối < first_failed ⇒ cần chấm lại).

| Hệ | Self-Correction (vật lý: G2/G3/G5/simulator/DRC) | …sản phẩm cuối cũng pass grader độc lập | …trong đó hỗn hợp G1 + vật lý | Self-Correction (provenance: G1) | …sản phẩm cuối cũng pass grader độc lập | Khác (G4 / không rõ) | Run first_failed có phân lớp |
|---|---|---|---|---|---|---|---|
| S3@P7 [-HITL] | N/A | N/A | 0 | 4/10 (40.0%) | 0/4 (0.0%) | N/A | 10/10 |

## C5 và Human-in-the-loop (P5)
Chỉ báo cáo, **không gating** (TSR C5 gate bởi `checklist` + `functional_sim`/`final_state` khi có code). Câu hỏi được ghi bởi runner thành sự kiện `human_reply` cho MỌI hệ: interrupt `ask_human` của hệ có HITL và câu hỏi hướng tới người dùng trong câu trả lời của baseline (quy tắc tất định `eval/sim_human.py::detect_question`; baseline được nhận câu trả lời như một lượt người dùng bổ sung, tối đa `max_answers`). **Clarification Precision** = câu hỏi cần thiết / tổng câu hỏi làm rõ (gộp mọi run); **Recall** = mục ẩn bắt buộc được hỏi / tổng mục bắt buộc. Task đủ thông tin chỉ báo số câu hỏi thừa. 'Đoán trùng' = không hỏi mà câu trả lời cuối khớp giá trị ẩn (không gate).

| Hệ | Clarification Precision (thiếu thông tin) | Clarification Recall (thiếu thông tin) | Đoán trùng giá trị ẩn (không hỏi) | Câu hỏi thiếu tt: interrupt / văn bản | Run thiếu tt | Câu hỏi thừa / run (đủ thông tin) | Câu hỏi đủ tt: interrupt / văn bản | Run đủ tt |
|---|---|---|---|---|---|---|---|---|
| S3@P7 [-HITL] | N/A | 0/18 (0.0%) | 2 | 0 / 0 | 12 | 0.00 | 0 / 0 | 12 |

**Câu hỏi thừa trên task đủ thông tin**

| Task đủ thông tin (câu hỏi thừa trung bình mỗi run) | S3@P7 [-HITL] |
|---|---|
| C5-007 | 0.00 (3 run) |
| C5-009 | 0.00 (3 run) |
| C5-010 | 0.00 (3 run) |
| C5-012 | 0.00 (3 run) |

**Interrupt / Resume** — Resume Success = resume tới trạng thái hợp lệ (không `error`) / số interrupt runner đã thấy; Autonomy Ratio = tool call của agent (trừ `ask_human`) / (tool call + interrupt), chỉ cho hệ có trace v3; Can thiệp TB/task = (interrupt + lượt bổ sung của baseline) / số run; ask_human thừa = interrupt `clarify` không cần thiết; Replan sau Reject = lần từ chối (approval) có `plan_updated` trước interrupt kế tiếp / số lần từ chối. Định nghĩa: `eval/graders/hitl.py`.

_Không có run nào có tương tác người–hệ._

**TSR C5 thường so với oracle-info** — biến thể `C5-xxx-O` đưa sẵn mọi thông tin ẩn ở lượt đầu (tách năng lực thiết kế khỏi năng lực hỏi lại); cột C5-O không vào 'Tổng' của bảng chính.

| Hệ | TSR C5 (thường) | TSR C5-O (oracle-info) | Δ oracle − thường trên task có cả hai (CI 95% bootstrap cặp) | Task C5 | Cặp |
|---|---|---|---|---|---|
| S3@P7 [-HITL] | 20.8% [4.2–37.5] | — | — | 8 | 0 |

## So sánh cặp
_Cần ít nhất hai hệ để so sánh cặp._

## Phân loại lỗi
Số run thất bại có mã lỗi (một run có thể mang nhiều mã).

| Mã lỗi (từ lý do của grader) | S3@P7 [-HITL] |
|---|---|
| item pll | 9 |
| item sleep_total | 7 |
| item flash_ws | 4 |
| item lifetime | 4 |
| item nrf_io_1v8 | 4 |
| item regout0 | 4 |
| item boost_mode | 3 |
| item pwm_freq | 3 |
| item standby | 3 |
| item steps | 3 |
| no_code | 3 |
| item level_shifter | 2 |
| item nrf_link_compat | 2 |
| item trade_offs | 2 |
| item no_direct | 1 |

## Lỗi hạ tầng
| Hệ | Run lỗi hạ tầng (loại khỏi TSR) | Tổng run | Nhãn phổ biến |
|---|---|---|---|
| S3@P7 [-HITL] | 0 | 24 | — |

## Ví dụ định tính (1 đúng, tối đa 2 sai điển hình mỗi hệ)
### S3@P7 [-HITL]
- **ĐÚNG** `C5-004` (seed 1): _Help me design the radio side of a data logger. An STM32G474 on our own PCB (VDD = 3.3 V) with a 12 MHz crystal on its HSE pins must run SYSCLK = HCLK = PCLK1 = PCLK2 = 170 MHz from the main PLL fed by HSE (within 0.1 %) and exchanges packets with an nRF52840 (aQFN73 package, soldered on the same PCB, running our own BLE firmware) over USART3 with TX on PB10 and RX on PB11 at 1 Mbaud (within ±2 %), 8 data bits, no parity, 1 stop bit, oversampling by 16, transmitter and receiver enabled. The plan must cover the clock tree with the PLL M/N/R values, the pin allocation, the logic-level compatibility of the UART link between the two chips (with the datasheet thresholds you rely on) and whether anything has to be fitted or configured on the board for the link to be safe and reliable. Write bare-metal C for the STM32G474 that accesses registers the CMSIS way (e.g. `TIM1->PSC = ...;`, `RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;`) using the register and bit names of ST's `stm32g4xx.h` device header. Do not use HAL or LL drivers, `SystemCoreClock` or any other library function; write clock frequencies as numeric constants. Do not use interrupts; busy-wait loops on status flags are fine. Initial state: the chip has just come out of reset: SYSCLK = HCLK = PCLK1 = PCLK2 = 16 MHz (HSI16), all prescalers are 1, no peripheral clock beyond the reset defaults is enabled, and all GPIO pins are in their reset state. Answer with a design plan of at least 5 numbered steps, then one complete C code block (`#include "stm32g4xx.h"`, then a `main()` that configures everything and finally loops forever with `while (1)`). The code only has to bring up the clock tree and USART3._
  - câu trả lời: ### Design Plan  1. **Power Scaling and Flash Latency Configuration (170 MHz Operation)**    - The STM32G474 maximum `fHCLK` (SYSCLK/HCLK), `fPCLK1`, and `fPCLK2` are all 170 MHz [STM32G474_Datasheet p.84].    - Achieving 170 MHz requires VCORE Range 1 **boost mode** (`PWR_CR5.R1MODE = 0`) because normal mode is limited to 150 MHz [STM32G474_RM0440 p.232, p.267; STM32G474_Datasheet p.123]. The PWR peripheral clock (`RCC_APB1ENR1.PWREN`) must be enabled before clearing `R1MODE` [STM32G474_RM0440 
  - mã lỗi: —
- **SAI** `C5-001` (seed 0): _Help me design a motor-control node end to end. Hardware: an STM32G474 on our own PCB (VDD = 3.3 V) drives the PWM input of a brushed-DC motor driver module from TIM1 channel 1 on PA8 (edge-aligned PWM mode 1, active-high, 40 % duty cycle to start with, no dead time), and talks to an ESP32 Wi-Fi module (ESP32 I/O supply 3.3 V) over USART1 with TX on PA9 and RX on PA10 at 115200 baud, 8 data bits, no parity, 1 stop bit, oversampling by 16, transmitter and receiver enabled. The STM32 has a crystal on its HSE pins and must run SYSCLK = HCLK = PCLK1 = PCLK2 = 170 MHz from the main PLL fed by HSE (all frequencies within 0.1 %). The PWM frequency must be the one the motor driver module needs (within ±1 %). Idle phase: the motor is off, the driver module sleeps at 1 µA, the ESP32 is in Deep-sleep with the RTC timer and RTC memory on, and the STM32 still has to wake up every 10 minutes from its RTC (a 32.768 kHz LSE crystal is fitted); the whole node must draw less than 50 µA in this phase. The plan must cover the clock tree with the PLL M/N/R values, the pin allocation, the logic-level compatibility of the ESP32 link, the STM32 low-power mode and a sleep-current budget with the total. Write bare-metal C for the STM32G474 that accesses registers the CMSIS way (e.g. `TIM1->PSC = ...;`, `RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;`) using the register and bit names of ST's `stm32g4xx.h` device header. Do not use HAL or LL drivers, `SystemCoreClock` or any other library function; write clock frequencies as numeric constants. Do not use interrupts; busy-wait loops on status flags are fine. Initial state: the chip has just come out of reset: SYSCLK = HCLK = PCLK1 = PCLK2 = 16 MHz (HSI16), all prescalers are 1, no peripheral clock beyond the reset defaults is enabled, and all GPIO pins are in their reset state. Answer with a design plan of at least 5 numbered steps, then one complete C code block (`#include "stm32g4xx.h"`, then a `main()` that configures everything and finally loops forever with `while (1)`). The code only has to bring up the clock tree, the PWM and USART1; describe the low-power entry in the plan instead of coding it._
  - câu trả lời: **Insufficient evidence** — critical project-specific parameters are missing from your specification and cannot be looked up in the chip datasheets or safely guessed:  1. **HSE crystal frequency ($f_{\text{HSE}}$):** The STM32G474 supports HSE crystal/ceramic resonators from 4 MHz to 48 MHz [STM32G474_Datasheet p.117]. Without knowing the exact crystal frequency fitted on your PCB, it is impossible to compute valid PLL `M`, `N`, and `R` dividers to achieve 170 MHz (within 0.1 %) and write the cl
  - mã lỗi: item pll, item pwm_freq, no_code

## Biểu đồ
![TSR theo nhóm](figures/tsr_by_category.png)

![Chi phí so với TSR](figures/cost_vs_tsr.png)

## Manifest tái lập
- commit: `e4ae9f7414b8b6348c602a1e02a9a5340068a6e5`
- model: `ag/gemini-4-hydrogen-medium`
- base_url: `https://apphub.a.inut.vn/ksp-iot/v1`
- temperature: `0.0`
- seeds: `3`
- systems: `['S3@P7']`
- split: `test`
- cache_mode: `record`
- task_set_sha256: `b21e91688f24f55ed97ed5b80ce0e1a4729cbd185f9b265c54ae5e74b5701bc9`
- corpus_manifest_sha256: `bc3e304cd28a28a7632ba4384787bf7585c92637c013abd9f600614c18f50482`
- snapshot_agent_v1_sha256: `4f15b8fdba8bb068acd5ddac37e7d2538fa5476c83ec6a291b2d92ace25be0fd`
- snapshot_agent_p1_sha256: `285dbd1f4fc067ccc94b3fc0b8390532a4df95db67efb4432c5a8cf9a36017d7`
- snapshot_agent_p1_data_sha256: `9fe98cd356545fa525e910451439afd550233410d83b08f600be07a1975c7981`
- snapshot_agent_p4_sha256: `5b5cf25f29fa80f43bd24726cd5b96b44b24debfd690bd45b9e7e99a910b02a6`
- snapshot_agent_p4_data_sha256: `9fe98cd356545fa525e910451439afd550233410d83b08f600be07a1975c7981`
- native_rag_changelog_sha256: `ddff63be282e7dc550e2a78cfaaeeacf85c817e270bda7894792c2a7cc458179`
- hwmodel_vendor_sha256: `7b10cafdd8087bb8af0190222cc1102080d0f8466aa0bbda9efcc462b6cdfb27`
- hwmodel_data_sha256: `3c293c60e0739d3706b1e011d957d34863c380ef9f70468311bf4f62697184b4`
- python: `3.11.16`
- created_at: `2026-12-02T11:21:32+00:00`
- finished_at: `2026-12-02T11:34:49+00:00`
- wall_seconds_total: `796.4`
- resumes: `0`
- chấm điểm với hwmodel_vendor_sha256 `7b10cafdd8087bb8af0190222cc1102080d0f8466aa0bbda9efcc462b6cdfb27` lúc `2026-12-02T11:34:51+00:00` (hwmodel_data_sha256 `3c293c60e0739d3706b1e011d957d34863c380ef9f70468311bf4f62697184b4`)

**Vấn đề đã biết**
- Agent v1 trích dẫn 'FreeRTOS v10.5.0' trong khi PDF corpus là FreeRTOS V8.2.1 (không sửa trong P0).
- Dữ liệu Agent v1 là hằng số mô phỏng (3 chân, 11 thanh ghi, 8 đoạn văn); điểm thấp trên task sinh từ SVD là baseline hợp lệ.
- Gemini bỏ qua `seed` và API có thể không xác định ngay cả ở temperature 0; mỗi seed được ghi nhận độc lập trong cache.
- Task C1 review_status=auto; C2/C6/C7/C8 chưa có người duyệt độc lập.
- S2D = vòng lặp/verifier/guardrail của Agent v1 (byte-identical) + dữ liệu thật của P1 (snapshots/agent_p1); S2→S2D đo đóng góp của DỮ LIỆU.
- S2D: guardrail.evaluate_hw (không đổi, D10) lấy MIN trên mọi hàng input_voltage nên 5 V vào chân STM32 FT cũng bị từ chối; không chặn 'VDDH' của nRF.
- S2D: 779 thanh ghi chỉ có trong SVD (page=null; ESP32 661, STM32 101, nRF 17) không thể qua verifier V3 ⇒ trả lời 'Insufficient evidence'.

Ghi chú: các giá trị bí mật không bao giờ được ghi vào báo cáo; câu trả lời trích dẫn đã qua redaction.
