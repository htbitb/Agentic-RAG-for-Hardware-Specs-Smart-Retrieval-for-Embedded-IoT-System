The CMSIS register configuration for a 20 kHz, 25 % duty-cycle PWM output on **PA8 (`TIM1_CH1`)** at 170 MHz has been verified and saved to `workspace_out/pwm_pa8.c`.

### Design Summary

- **Pin Multiplexing**: `PA8` maps `TIM1_CH1` to **AF6** [STM32G474_Datasheet p.73]. `GPIOA_MODER` bits `[17:16]` (`MODER8`) are set to `0b10` (Alternate Function) [STM32G474_RM0440 p.355], and `GPIOA_AFRH` bits `[3:0]` (`AFRH8`) are set to `6` [STM32G474_RM0440 p.360].
- **Peripheral Clocks**: `RCC_AHB2ENR.GPIOAEN` (bit 0) enables `GPIOA` [STM32G474_RM0440 p.306], and `RCC_APB2ENR.TIM1EN` (bit 11) enables `TIM1` [STM32G474_RM0440 p.312]. With `PCLK2 = 170 MHz` and `APB2` prescaler = 1, `TIM1CLK = 170 MHz`.
- **Timer Parameters** (edge-aligned, up-counting PWM mode 1):
  - `TIM1_PSC = 0` (divide by `PSC + 1 = 1`, counter clock = 170 MHz) [STM32G474_RM0440 p.1262].
  - `TIM1_ARR = 8499` (`170,000,000 / (8499 + 1) = 20,000 Hz` exact) [STM32G474_RM0440 p.1263].
  - `TIM1_CCR1 = 2125` (`2125 / 8500 = 25.0 %` exact) [STM32G474_RM0440 p.1264].
- **Output & Counter Enable**:
  - `TIM1_CCMR1_Output`: `CC1S = 0b00` (output), `OC1M = 0b110` (PWM mode 1), `OC1PE = 1` (preload enable) [STM32G474_RM0440 p.1251].
  - `TIM1_CCER`: `CC1E = 1` (enable CH1 output) [STM32G474_RM0440 p.1258].
  - `TIM1_BDTR`: `MOE = 1` (required on advanced-control timer `TIM1` to enable main outputs) [STM32G474_RM0440 p.1267].
  - `TIM1_CR1`: `ARPE = 1` (auto-reload preload) and `CEN = 1` (counter enable) [STM32G474_RM0440 p.1235], preceded by `TIM1_EGR.UG = 1` to load preloaded registers [STM32G474_RM0440 p.1248].

### Verification
- **`compile_check`**: Passed with 0 errors and 0 warnings.
- **`simulate_register_writes`** (from `sysclk_170mhz_pll_hsi16_apb_div1`): Confirmed `PA8` outputs `TIM1_CH1` in `PWM1` mode at `20000 Hz` and `25 %` duty cycle (`active: true`).
- **`run_drc`**: Passed with 0 errors and 0 warnings.

### Code (`pwm_pa8.c`)

```c
#include "stm32g4xx.h"

void tim1_pa8_pwm_init(void) {
    /* 1. Enable GPIOA and TIM1 peripheral clocks */
    RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;

    /* 2. Configure PA8 as Alternate Function (AF6 = TIM1_CH1) */
    GPIOA->MODER &= ~GPIO_MODER_MODE8_Msk;
    GPIOA->MODER |= GPIO_MODER_MODE8_1;
    GPIOA->AFR[1] &= ~GPIO_AFRH_AFSEL8_Msk;
    GPIOA->AFR[1] |= (6U << GPIO_AFRH_AFSEL8_Pos);

    /* 3. Configure TIM1 time base for 20 kHz at 170 MHz TIM1CLK */
    TIM1->PSC = 0U;
    TIM1->ARR = 8499U;
    TIM1->CCR1 = 2125U;

    /* 4. Configure CH1 in PWM Mode 1 with preload enabled */
    TIM1->CCMR1 &= ~(TIM_CCMR1_CC1S_Msk | TIM_CCMR1_OC1M_Msk);
    TIM1->CCMR1 |= (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;

    /* 5. Enable CH1 output (active high) and Main Output Enable (MOE) */
    TIM1->CCER |= TIM_CCER_CC1E;
    TIM1->BDTR |= TIM_BDTR_MOE;

    /* 6. Enable auto-reload preload, generate update event, and start counter */
    TIM1->CR1 |= TIM_CR1_ARPE;
    TIM1->EGR = TIM_EGR_UG;
    TIM1->CR1 |= TIM_CR1_CEN;
}
```