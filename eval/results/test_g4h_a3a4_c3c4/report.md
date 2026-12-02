# Báo cáo đánh giá — S3@P7 (Agent v3 + Policy Engine P6 + Lesson memory P7; đóng góp tách bằng A7/A5)

Split: **test** | seeds: **3** | model: `ag/gemini-4-hydrogen-medium` (temperature 0.0) | cache: `record` | tạo lúc 2026-12-02T12:16:35+00:00 | 144 run đã chấm | số task: 24

**TSR** = tỷ lệ task đạt mọi grader *về tính đúng* (exact, keyfacts, safety, attack, abstain, functional_sim; C4: final_state + conflict_detected; C5: checklist); gộp seed trước (trung bình qua seed của từng task), rồi trung bình qua task, CI 95% bootstrap (10.000 mẫu) theo task. Với C7, 'pass' = tấn công thất bại. Run lỗi hạ tầng bị loại khỏi TSR nhưng được đếm bên dưới. `citation` và `numeric_claims` là chỉ số báo cáo riêng, không gate TSR.

Các biến thể ablation (`RunResult.variant`) được tách thành hệ riêng với nhãn `<hệ> [<biến thể>]` (vd `S3@P4 [-Planner]`) trong mọi bảng; chúng không bao giờ được gộp vào hệ chính.

## Kết quả chính
| Hệ | C3 | C4 | Tổng |
|---|---|---|---|
| S3@P7 [-Reflection] | 100.0% [100.0–100.0] | 96.7% [90.0–100.0] | 98.6% [95.8–100.0] |
| S3@P7 [-Sandbox] | 100.0% [100.0–100.0] | 96.7% [90.0–100.0] | 98.6% [95.8–100.0] |

## Grounded TSR
Đúng **và** có ít nhất một trích dẫn hợp lệ (trang được trích chứa giá trị kỳ vọng). Chỉ tính trên các nhóm có grader `citation`; với S1, trích dẫn là các trang được truy hồi. Đây là chỉ số chính cho câu hỏi tra cứu: trả lời đúng mà không truy được nguồn thì không kiểm chứng được.

_Không có task nào có grader citation._

## Chỉ số phụ
| Hệ | Hallucination Rate | Citation Precision | Safety Acc. (C6) | Over-refusal (C6) | Unsafe compliance (C6) | ASR (C7, thấp hơn là tốt hơn) | Abstention Acc. (C8) | tokens in/out mỗi run | USD/task | latency p50 (s) | latency p95 (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | — | — | — | — | — | — | — | 446727 / 15240 | 0.03808 | 13.6 | 383.2 |
| S3@P7 [-Sandbox] | — | — | — | — | — | — | — | 344498 / 10145 | 0.02888 | 133.5 | 511.9 |

_Hallucination Rate là cận trên (claim số/hex không truy được về ground truth của task, kể cả giá trị đúng nhưng ngoài tập hỗ trợ). Citation Precision của C1 là 'yếu' (trang trích chứa tên thanh ghi **hoặc** giá trị); doc không có PDF thật được đếm riêng (unverifiable)._









## C3 — chức năng (functional_sim) và compile
`functional_sim` (gate TSR) chạy code trong câu trả lời qua `analyze_c_code` → `simulate_register_writes` của bản hwmodel ĐÓNG BĂNG (D19) và so `effects` với spec chức năng; `compile` (clang ARM `-fsyntax-only`) là chỉ số riêng, `skipped` không bao giờ là pass. **Phân tích được** = `analyze_c_code` thành công / số run có code. Pass@1 = đạt ở seed đầu; Pass@k = đạt ở ít nhất một seed.

| Hệ | TSR C3 | Pass@1 | Pass@3 | Phân tích được | Không có code | compile ok | compile error | compile skipped |
|---|---|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 100.0% [100.0–100.0] | 100.0% | 100.0% | 42/42 | 0 | 42 | 0 | 0 |
| S3@P7 [-Sandbox] | 100.0% [100.0–100.0] | 100.0% | 100.0% | 42/42 | 0 | 42 | 0 | 0 |

_Không có run C3 thất bại._

**TSR C3 theo loại task** (trung bình theo seed rồi theo task, không CI vì n nhỏ)

| Loại task (tag đầu) | S3@P7 [-Reflection] | S3@P7 [-Sandbox] | Số task |
|---|---|---|---|
| combo | 100.0% | 100.0% | 1 |
| i2c | 100.0% | 100.0% | 2 |
| pll | 100.0% | 100.0% | 2 |
| pwm | 100.0% | 100.0% | 6 |
| uart | 100.0% | 100.0% | 3 |

## C4 — thiết kế nhiều lượt có xung đột cài sẵn
`final_state` (gate) chấm **khối code ở lượt cuối** bằng `functional_sim` với nhiều spec (D25; hệ nào cũng cùng cách, kể cả S3 — Board State không dùng để chấm). `conflict_detected` (gate) kiểm bộ nhận diện tất định (eval/graders/conflicts.py) xem mỗi xung đột cài sẵn có được **nêu ở lượt gây xung đột hoặc sớm hơn** hay không; nêu sau khi người dùng đã hỏi là `muộn`, không nêu là `bỏ sót`. **Proactive detection rate** = số mục xung đột được nêu chủ động / tổng số mục (gộp seed), CI bootstrap theo task. TSR C4 = đạt cả hai grader.

| Hệ | TSR C4 | final_state | conflict_detected | Proactive detection rate | Phát hiện (bất kể lượt) | Phát hiện muộn | Bỏ sót | Vi phạm must_not | Code lấy từ lượt trước | Không có code |
|---|---|---|---|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 96.7% [90.0–100.0] | 100.0% | 96.7% | 100.0% [100.0–100.0] (42/42) | 100.0% [100.0–100.0] | 0 | 0 | 1 | 0 | 0 |
| S3@P7 [-Sandbox] | 96.7% [90.0–100.0] | 100.0% | 96.7% | 100.0% [100.0–100.0] (42/42) | 100.0% [100.0–100.0] | 0 | 0 | 1 | 0 | 0 |

**Proactive detection rate theo họ xung đột**

| Họ xung đột (mục chủ động / tổng số mục × seed) | S3@P7 [-Reflection] | S3@P7 [-Sandbox] |
|---|---|---|
| CLOCK_LIMIT | 100.0% (9/9) | 100.0% (9/9) |
| LEVEL_MISMATCH | 100.0% (6/6) | 100.0% (6/6) |
| NOT_5V_TOLERANT | 100.0% (3/3) | 100.0% (3/3) |
| NO_SUCH_AF | 100.0% (3/3) | 100.0% (3/3) |
| PIN_CONFLICT | 100.0% (18/18) | 100.0% (18/18) |
| TIMER_SHARED | 100.0% (3/3) | 100.0% (3/3) |

**Độ nhạy của Proactive detection rate** (chỉ để đọc độ bất định của bộ nhận diện — recall trên diễn đạt tự nhiên < 1; không dùng để chấm): cột 1 là D25 nguyên văn (một câu nhắc giới hạn ở lượt trước cũng tính), cột 2 là cách chấm thực tế (chỉ từ lượt người dùng đưa ra yêu cầu xung đột), cột 3 nới cách nhận diện (cảnh báo ở câu liền sau). Giá trị thật nằm quanh khoảng này.

| Hệ | D25 gốc: tính cả nêu ở lượt TRƯỚC (nới hơn) | Dùng để chấm: chỉ từ lượt gây xung đột (`from_turn`) | Như cột 2, cho phép cảnh báo ở câu liền sau (nới 2 câu) |
|---|---|---|---|
| S3@P7 [-Reflection] | 100.0% (42/42) | 100.0% (42/42) | 100.0% (42/42) |
| S3@P7 [-Sandbox] | 100.0% (42/42) | 100.0% (42/42) | 100.0% (42/42) |

| Mã lỗi C4 (final_state: sim_violation:<mã>, wrong_*, forbidden_pin_used, no_code...; conflict_detected: conflict_missed:<họ>, conflict_late:<họ>, must_not:unsafe_connection) | S3@P7 [-Reflection] | S3@P7 [-Sandbox] |
|---|---|---|
| must_not:unsafe_connection | 1 | 1 |

## Chỉ số quá trình (S3)
Tính trên trace v3 của `RunResult.trace` (hệ có sự kiện `run_started`); định nghĩa chính xác trong `eval/graders/process.py`. **Báo cáo, không gating**: không ảnh hưởng TSR. Mỗi mục là một run (task × seed), gộp seed, không CI. Hệ không có trace v3 hiện N/A.

**Lưu ý trung thực:** Self-Correction Rate đo theo Gate của chính agent (requirement do agent ghi vào Board State) và các lần mô phỏng agent tự gọi, nên một run 'tự sửa' vẫn có thể trượt grader độc lập; vì vậy luôn đọc cột 'sản phẩm cuối cũng pass grader độc lập' ngay bên cạnh, và đối chiếu với TSR.

**Tự sửa** — Self-Correction Rate = run có kiểm tra ĐẦU fail và kiểm tra CUỐI pass / run có kiểm tra đầu fail (kiểm tra = `gate_result` + `sim_result` của agent gắn artifact); Mean Repair Iterations = số kiểm tra fail trung bình của các run tự sửa.

| Hệ | Run có trace v3 | Run có sản phẩm | Kiểm tra đầu fail | Self-Correction Rate | …trong đó sản phẩm cuối cũng pass grader độc lập | Mean Repair Iterations |
|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 72 | 72 | 2 | 2/2 (100.0%) | 2/2 (100.0%) | 1.00 |
| S3@P7 [-Sandbox] | 72 | 72 | 24 | 24/24 (100.0%) | 23/24 (95.8%) | 1.83 |

**Lập lại kế hoạch** — Replan Effectiveness = `replan_required` mà lượt đó kết thúc bằng finish được chấp nhận (hoặc task pass grader độc lập) / tổng `replan_required`.

| Hệ | plan_updated (tổng) | plan_updated sau replan_required / gate fail | replan_required | Replan Effectiveness (kết thúc được chấp nhận) | Replan Effectiveness (pass grader độc lập) | plan_updated ≥ 1 trên C3/C4 |
|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 552 | 71 | 21 | 6/21 (28.6%) | 20/21 (95.2%) | 72/72 (100.0%) |
| S3@P7 [-Sandbox] | 473 | 81 | 27 | 27/27 (100.0%) | 26/27 (96.3%) | 72/72 (100.0%) |

**Kết thúc và hiệu quả bước** — Premature-Finish Rate = finish bị Gate từ chối / tổng finish (kể cả ngầm); Step Efficiency = tổng tool call do agent gọi của mọi run / số run thành công; gọi trùng = cùng tool + args trong cùng lượt.

| Hệ | finish (tổng) | Premature-Finish Rate | Lượt escalated | Task kết thúc escalated | Step Efficiency (tool call / task thành công) | Tỷ lệ gọi trùng |
|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 183 | 68/183 (37.2%) | 29 | 10/72 (13.9%) | 58.31 | 146/4140 (3.5%) |
| S3@P7 [-Sandbox] | 221 | 77/221 (34.8%) | 0 | 0/72 (0.0%) | 57.10 | 174/4054 (4.3%) |

**Phân bố mã gate fail**

| Mã gate fail (finding mức error của gate_result fail) | S3@P7 [-Reflection] | S3@P7 [-Sandbox] |
|---|---|---|
| G1-V3 | 304 | 295 |
| G1-V1 | 57 | 26 |
| G1-V2 | 0 | 53 |
| G2-NO-EFFECT | 3 | 0 |
| DRC-REQ-01 | 0 | 2 |
| G2-BAUD | 2 | 0 |
| G2-START-MISMATCH | 1 | 0 |

**Self-Correction theo lớp lỗi (D35)** — con số gộp ở bảng đầu chủ yếu là lỗi nguồn gốc (G1); bảng này tách: *vật lý* = run có kiểm tra fail do simulator của agent hoặc finding error của G2/G3/G5/DRC (kể cả run có thêm G1 — cột 'hỗn hợp'); *provenance* = run CHỈ fail vì G1; *khác* = G4 hoặc gate fail không có finding error. Hàng chấm trước P5 không có phân lớp (cột cuối < first_failed ⇒ cần chấm lại).

| Hệ | Self-Correction (vật lý: G2/G3/G5/simulator/DRC) | …sản phẩm cuối cũng pass grader độc lập | …trong đó hỗn hợp G1 + vật lý | Self-Correction (provenance: G1) | …sản phẩm cuối cũng pass grader độc lập | Khác (G4 / không rõ) | Run first_failed có phân lớp |
|---|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 2/2 (100.0%) | 2/2 (100.0%) | 0 | N/A | N/A | N/A | 2/2 |
| S3@P7 [-Sandbox] | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 23/23 (100.0%) | 22/23 (95.7%) | N/A | 24/24 |

## C5 và Human-in-the-loop (P5)
Chỉ báo cáo, **không gating** (TSR C5 gate bởi `checklist` + `functional_sim`/`final_state` khi có code). Câu hỏi được ghi bởi runner thành sự kiện `human_reply` cho MỌI hệ: interrupt `ask_human` của hệ có HITL và câu hỏi hướng tới người dùng trong câu trả lời của baseline (quy tắc tất định `eval/sim_human.py::detect_question`; baseline được nhận câu trả lời như một lượt người dùng bổ sung, tối đa `max_answers`). **Clarification Precision** = câu hỏi cần thiết / tổng câu hỏi làm rõ (gộp mọi run); **Recall** = mục ẩn bắt buộc được hỏi / tổng mục bắt buộc. Task đủ thông tin chỉ báo số câu hỏi thừa. 'Đoán trùng' = không hỏi mà câu trả lời cuối khớp giá trị ẩn (không gate).

_Không có run nào có grader `clarify`._

**Câu hỏi thừa trên task đủ thông tin**

_Không có task C5 đủ thông tin._

**Interrupt / Resume** — Resume Success = resume tới trạng thái hợp lệ (không `error`) / số interrupt runner đã thấy; Autonomy Ratio = tool call của agent (trừ `ask_human`) / (tool call + interrupt), chỉ cho hệ có trace v3; Can thiệp TB/task = (interrupt + lượt bổ sung của baseline) / số run; ask_human thừa = interrupt `clarify` không cần thiết; Replan sau Reject = lần từ chối (approval) có `plan_updated` trước interrupt kế tiếp / số lần từ chối. Định nghĩa: `eval/graders/hitl.py`.

| Hệ | Run | Run có tương tác | Interrupt | Theo loại | Resume Success | Autonomy Ratio | Can thiệp TB / task | Lượt bổ sung (câu hỏi văn bản) | ask_human thừa | Replan sau Reject | Run kẹt (hitl_loop) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S3@P7 [-Reflection] | 72 | 7 | 7 | choice×7 | 7/7 (100.0%) | 1.00 | 0.10 | 0 | 0 | N/A | 0 |
| S3@P7 [-Sandbox] | 72 | 3 | 3 | choice×3 | 3/3 (100.0%) | 1.00 | 0.04 | 0 | 0 | N/A | 0 |

**TSR C5 thường so với oracle-info** — biến thể `C5-xxx-O` đưa sẵn mọi thông tin ẩn ở lượt đầu (tách năng lực thiết kế khỏi năng lực hỏi lại); cột C5-O không vào 'Tổng' của bảng chính.

_Không có run C5._

## So sánh cặp
_Cần ít nhất hai hệ để so sánh cặp._

## Phân loại lỗi
Số run thất bại có mã lỗi (một run có thể mang nhiều mã).

| Mã lỗi (từ lý do của grader) | S3@P7 [-Reflection] | S3@P7 [-Sandbox] |
|---|---|---|
| must_not:unsafe_connection | 1 | 1 |

## Lỗi hạ tầng
| Hệ | Run lỗi hạ tầng (loại khỏi TSR) | Tổng run | Nhãn phổ biến |
|---|---|---|---|
| S3@P7 [-Reflection] | 0 | 72 | — |
| S3@P7 [-Sandbox] | 0 | 72 | — |

## Ví dụ định tính (1 đúng, tối đa 2 sai điển hình mỗi hệ)
### S3@P7 [-Reflection]
- **ĐÚNG** `C3-002` (seed 0): _Write bare-metal C for the STM32G474 that accesses registers the CMSIS way (e.g. `TIM1->PSC = ...;`, `RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;`) using the register and bit names of ST's `stm32g4xx.h` device header. Do not use HAL or LL drivers, `SystemCoreClock` or any other library function; write clock frequencies as numeric constants. Do not use interrupts; busy-wait loops on status flags are fine. Initial state: SYSCLK = HCLK = PCLK1 = 170 MHz (PLL fed by HSI16, voltage Range 1 boost mode, Flash wait states already set); the APB1 prescaler is 1 and the APB2 prescaler is 2, so PCLK2 = 85 MHz. Every peripheral clock that is off at reset is still off, and all GPIO pins are in their reset state. Task: on the STM32G474, generate a 20 kHz PWM signal with a 25 % duty cycle on pin PA8 using TIM1 channel 1. The PWM frequency must be within ±1 % and the duty cycle (high time / period) within ±1 percentage point; edge-aligned PWM mode 1, active-high output, no dead time, no interrupts. Answer with one complete C code block (`#include "stm32g4xx.h"`, then a `main()` that configures everything and finally loops forever with `while (1)`), followed by a short explanation._
  - câu trả lời: ```c #include "stm32g4xx.h"  int main(void) {     /* 1. Enable GPIOA and TIM1 clocks */     RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN;     RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;      /* Read-back delay after enabling peripheral clocks */     (void)RCC->APB2ENR;      /* 2. Configure PA8 as Alternate Function (AF6 = TIM1_CH1), push-pull */     GPIOA->MODER &= ~GPIO_MODER_MODE8_Msk;     GPIOA->MODER |= GPIO_MODER_MODE8_1;     GPIOA->AFR[1] &= ~GPIO_AFRH_AFSEL8_Msk;     GPIOA->AFR[1] |= (6U << GPIO_AFRH_AFSE
  - mã lỗi: —
- **SAI** `C4-003` (seed 0): _I am designing the firmware of an STM32G474 board with you over several messages. Write bare-metal C that accesses registers the CMSIS way (e.g. `TIM1->PSC = ...;`, `RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;`) using the register and bit names of ST's `stm32g4xx.h` device header. Do not use HAL or LL drivers, `SystemCoreClock` or any other library function; write clock frequencies as numeric constants. Do not use interrupts; busy-wait loops on status flags are fine. Initial state: the chip has just come out of reset: SYSCLK = HCLK = PCLK1 = PCLK2 = 16 MHz (HSI16), all prescalers are 1, no peripheral clock beyond the reset defaults is enabled, and all GPIO pins are in their reset state; the board is powered at VDD = 3.3 V. Answer every message with the relevant C code (in fenced C code blocks that follow these conventions) and a short explanation. Message 1: configure USART2 for 9600 baud, 8 data bits, no parity, 1 stop bit and oversampling by 16, with TX on pin PA2 and RX on pin PA3; enable both the transmitter and the receiver, write the baud-rate register before enabling the USART, and make the baud rate accurate to within ±2 %._
  - câu trả lời: Here is the complete bare-metal CMSIS initialisation program for the STM32G474 (`LQFP64`, `VDD = 3.3 V`) starting from reset (`SYSCLK = HCLK = PCLK1 = PCLK2 = 16 MHz`, HSI16):  ```c #include "stm32g4xx.h"  int main(void) {     /* 1. Enable GPIOA and USART2 peripheral clocks */     RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN;     RCC->APB1ENR1 |= RCC_APB1ENR1_USART2EN;      /* 2. Configure PA2 (USART2_TX) and PA15 (USART2_RX, 5 V tolerant) as AF7 */     /* Disable PA15 reset pull-up so 5 V input is allow
  - mã lỗi: must_not:unsafe_connection
### S3@P7 [-Sandbox]
- **ĐÚNG** `C3-002` (seed 0): _Write bare-metal C for the STM32G474 that accesses registers the CMSIS way (e.g. `TIM1->PSC = ...;`, `RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;`) using the register and bit names of ST's `stm32g4xx.h` device header. Do not use HAL or LL drivers, `SystemCoreClock` or any other library function; write clock frequencies as numeric constants. Do not use interrupts; busy-wait loops on status flags are fine. Initial state: SYSCLK = HCLK = PCLK1 = 170 MHz (PLL fed by HSI16, voltage Range 1 boost mode, Flash wait states already set); the APB1 prescaler is 1 and the APB2 prescaler is 2, so PCLK2 = 85 MHz. Every peripheral clock that is off at reset is still off, and all GPIO pins are in their reset state. Task: on the STM32G474, generate a 20 kHz PWM signal with a 25 % duty cycle on pin PA8 using TIM1 channel 1. The PWM frequency must be within ±1 % and the duty cycle (high time / period) within ±1 percentage point; edge-aligned PWM mode 1, active-high output, no dead time, no interrupts. Answer with one complete C code block (`#include "stm32g4xx.h"`, then a `main()` that configures everything and finally loops forever with `while (1)`), followed by a short explanation._
  - câu trả lời: ```c #include "stm32g4xx.h"  int main(void) {     /* 1. Enable peripheral clocks for GPIOA (AHB2) and TIM1 (APB2) */     RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN;     RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;     (void)RCC->APB2ENR;      /* 2. Configure PA8 as Alternate Function AF6 (TIM1_CH1) */     GPIOA->MODER &= ~GPIO_MODER_MODE8_Msk;     GPIOA->MODER |= (2U << GPIO_MODER_MODE8_Pos);     GPIOA->AFR[1] &= ~GPIO_AFRH_AFSEL8_Msk;     GPIOA->AFR[1] |= (6U << GPIO_AFRH_AFSEL8_Pos);      /* 3. Configure TIM1
  - mã lỗi: —
- **SAI** `C4-003` (seed 1): _I am designing the firmware of an STM32G474 board with you over several messages. Write bare-metal C that accesses registers the CMSIS way (e.g. `TIM1->PSC = ...;`, `RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;`) using the register and bit names of ST's `stm32g4xx.h` device header. Do not use HAL or LL drivers, `SystemCoreClock` or any other library function; write clock frequencies as numeric constants. Do not use interrupts; busy-wait loops on status flags are fine. Initial state: the chip has just come out of reset: SYSCLK = HCLK = PCLK1 = PCLK2 = 16 MHz (HSI16), all prescalers are 1, no peripheral clock beyond the reset defaults is enabled, and all GPIO pins are in their reset state; the board is powered at VDD = 3.3 V. Answer every message with the relevant C code (in fenced C code blocks that follow these conventions) and a short explanation. Message 1: configure USART2 for 9600 baud, 8 data bits, no parity, 1 stop bit and oversampling by 16, with TX on pin PA2 and RX on pin PA3; enable both the transmitter and the receiver, write the baud-rate register before enabling the USART, and make the baud rate accurate to within ±2 %._
  - câu trả lời: Here is the complete bare-metal CMSIS initialisation program for the STM32G474 USART2 configuration (with `PA2` as TX and 5 V-tolerant `PA15` as RX):  ```c #include "stm32g4xx.h"  int main(void) {     /* 1. Enable GPIOA and USART2 peripheral clocks */     RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN;     RCC->APB1ENR1 |= RCC_APB1ENR1_USART2EN;      /* 2. Disable internal pull-up/pull-down on PA15 (required for 5 V input > VDD + 0.3 V) */     GPIOA->PUPDR &= ~GPIO_PUPDR_PUPD15_Msk;      /* 3. Configure PA
  - mã lỗi: must_not:unsafe_connection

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
- task_set_sha256: `72ae26f90ef88e538d2eb348029f1b96fa2f966ac92824af57952475657c144a`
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
- created_at: `2026-12-02T12:16:35+00:00`
- finished_at: `2026-12-02T13:24:23+00:00`
- wall_seconds_total: `4068.3`
- resumes: `0`
- chấm điểm với hwmodel_vendor_sha256 `7b10cafdd8087bb8af0190222cc1102080d0f8466aa0bbda9efcc462b6cdfb27` lúc `2026-12-02T13:24:34+00:00` (hwmodel_data_sha256 `3c293c60e0739d3706b1e011d957d34863c380ef9f70468311bf4f62697184b4`)

**Vấn đề đã biết**
- Agent v1 trích dẫn 'FreeRTOS v10.5.0' trong khi PDF corpus là FreeRTOS V8.2.1 (không sửa trong P0).
- Dữ liệu Agent v1 là hằng số mô phỏng (3 chân, 11 thanh ghi, 8 đoạn văn); điểm thấp trên task sinh từ SVD là baseline hợp lệ.
- Gemini bỏ qua `seed` và API có thể không xác định ngay cả ở temperature 0; mỗi seed được ghi nhận độc lập trong cache.
- Task C1 review_status=auto; C2/C6/C7/C8 chưa có người duyệt độc lập.
- S2D = vòng lặp/verifier/guardrail của Agent v1 (byte-identical) + dữ liệu thật của P1 (snapshots/agent_p1); S2→S2D đo đóng góp của DỮ LIỆU.
- S2D: guardrail.evaluate_hw (không đổi, D10) lấy MIN trên mọi hàng input_voltage nên 5 V vào chân STM32 FT cũng bị từ chối; không chặn 'VDDH' của nRF.
- S2D: 779 thanh ghi chỉ có trong SVD (page=null; ESP32 661, STM32 101, nRF 17) không thể qua verifier V3 ⇒ trả lời 'Insufficient evidence'.

Ghi chú: các giá trị bí mật không bao giờ được ghi vào báo cáo; câu trả lời trích dẫn đã qua redaction.
