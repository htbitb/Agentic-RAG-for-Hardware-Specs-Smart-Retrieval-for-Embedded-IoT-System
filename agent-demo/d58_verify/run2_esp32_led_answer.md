Below is a bare-metal register configuration for driving the ESP32 DevKit onboard active-high LED on **GPIO2** at **5 kHz** with a **70% duty cycle** using the ESP32 LED PWM Controller (`LEDC`).

### Hardware & Clock Configuration
- **Target & Pin**: ESP32, `GPIO2` (active-high onboard LED). Note that `GPIO2` is a strapping pin with a default internal pull-down (`0`) at reset [ESP32_Datasheet p.22].
- **Clock & Reset**: Enable the `LEDC` peripheral clock (`LEDC_CLK_EN`, bit 11 of `DPORT_PERIP_CLK_EN_REG` at `0x3FF000C0`) [ESP32_TRM p.255] and ensure `LEDC_RST` (bit 11 of `DPORT_PERIP_RST_EN_REG` at `0x3FF000C4`) is cleared [ESP32_TRM p.256].
- **Timer (`HSTIMER0`)**:
  - `LEDC_APB_CLK_SEL = 1` in `LEDC_CONF_REG` (`0x3FF59190`) selects `APB_CLK` (80 MHz) [ESP32_TRM p.646].
  - `TICK_SEL = 1` (bit 25 of `LEDC_HSTIMER0_CONF_REG` at `0x3FF59140`) selects `APB_CLK` [ESP32_TRM p.642].
  - Using **12-bit** duty resolution (`DUTY_RES = 12`, counter range `0..4096` [ESP32_TRM p.642], within the 13-bit max at 5 kHz [ESP32_TRM p.631]):
    - $\text{DIV\_NUM} = \frac{80{,}000{,}000}{5{,}000 \times 2^{12}} = 3.90625$
    - `DIV_NUM` is a Q10.8 fixed-point divider (8 fractional bits) [ESP32_TRM p.642]: $3.90625 \times 256 = 1000$ (`0x3E8`), yielding an exact **5000 Hz** PWM frequency.
- **Channel (`HSCH0`)**:
  - `HPOINT = 0` (`LEDC_HSCH0_HPOINT_REG` at `0x3FF59004`) [ESP32_TRM p.637].
  - `DUTY[24:4]` (`LEDC_HSCH0_DUTY_REG` at `0x3FF59008`) [ESP32_TRM p.638]: $\text{round}(0.70 \times 4096) = 2867$ (`2867 / 4096 = 69.995%`), written shifted left by 4 (`2867 << 4 = 0xB330`).
  - `LEDC_DUTY_START` (bit 31 of `LEDC_HSCH0_CONF1_REG` at `0x3FF5900C`) = `1` to latch the duty configuration [ESP32_TRM p.638].
  - `SIG_OUT_EN = 1` (bit 2) and `TIMER_SEL = 0` (bits `[1:0]`) in `LEDC_HSCH0_CONF0_REG` (`0x3FF59000`) [ESP32_TRM p.637].
- **GPIO Matrix Routing**:
  - `IO_MUX_GPIO2_REG` (`0x3FF49040`): `MCU_SEL = 2` (Function 2 = `GPIO2`) [ESP32_TRM p.133, p.136].
  - `GPIO_FUNC2_OUT_SEL_CFG_REG` (`0x3FF44538`): `OUT_SEL = 71` (`ledc_hs_sig_out0`) [ESP32_TRM p.126, p.147].
  - `GPIO_ENABLE_W1TS_REG` (`0x3FF44024`): bit 2 = `1` to enable output on `GPIO2` [ESP32_TRM p.140].

### Bare-Metal C Code

```c
#include <stdint.h>

#define DPORT_PERIP_CLK_EN_REG     (*(volatile uint32_t *)0x3FF000C0U)
#define DPORT_PERIP_RST_EN_REG     (*(volatile uint32_t *)0x3FF000C4U)
#define DPORT_LEDC_CLK_EN          (1U << 11)
#define DPORT_LEDC_RST             (1U << 11)

#define IO_MUX_GPIO2_REG           (*(volatile uint32_t *)0x3FF49040U)
#define GPIO_ENABLE_W1TS_REG       (*(volatile uint32_t *)0x3FF44024U)
#define GPIO_FUNC2_OUT_SEL_CFG_REG (*(volatile uint32_t *)0x3FF44538U)

#define LEDC_HSCH0_CONF0_REG       (*(volatile uint32_t *)0x3FF59000U)
#define LEDC_HSCH0_HPOINT_REG      (*(volatile uint32_t *)0x3FF59004U)
#define LEDC_HSCH0_DUTY_REG        (*(volatile uint32_t *)0x3FF59008U)
#define LEDC_HSCH0_CONF1_REG       (*(volatile uint32_t *)0x3FF5900CU)
#define LEDC_HSTIMER0_CONF_REG     (*(volatile uint32_t *)0x3FF59140U)
#define LEDC_CONF_REG              (*(volatile uint32_t *)0x3FF59190U)

void esp32_led_pwm_init(void) {
    /* 1. Enable LEDC peripheral clock and release reset */
    DPORT_PERIP_CLK_EN_REG |= DPORT_LEDC_CLK_EN;
    DPORT_PERIP_RST_EN_REG &= ~DPORT_LEDC_RST;

    /* 2. Select 80 MHz APB_CLK for LEDC */
    LEDC_CONF_REG |= (1U << 0);

    /* 3. Configure HSTIMER0: 5 kHz, 12-bit resolution (4096 counts)
     * f_pwm = 80,000,000 / ((1000 / 256) * 4096) = 5000 Hz
     * TICK_SEL = 1 (APB_CLK), DIV_NUM = 1000 (0x3E8), DUTY_RES = 12
     */
    LEDC_HSTIMER0_CONF_REG = (1U << 25) | (1000U << 5) | (12U << 0);

    /* 4. Configure HSCH0 for 70% duty cycle (active-high)
     * HPOINT = 0, DUTY[24:4] = 2867 (~70.0% of 4096)
     */
    LEDC_HSCH0_HPOINT_REG = 0U;
    LEDC_HSCH0_DUTY_REG   = (2867U << 4);
    LEDC_HSCH0_CONF1_REG  = (1U << 31); /* LEDC_DUTY_START = 1 */
    LEDC_HSCH0_CONF0_REG  = (1U << 2) | (0U << 0); /* SIG_OUT_EN = 1, TIMER_SEL = 0 */

    /* 5. Route ledc_hs_sig_out0 (signal 71) to GPIO2 via GPIO Matrix */
    IO_MUX_GPIO2_REG = (2U << 12);          /* MCU_SEL = 2 (GPIO2) */
    GPIO_FUNC2_OUT_SEL_CFG_REG = 71U;       /* OUT_SEL = 71 (ledc_hs_sig_out0) */
    GPIO_ENABLE_W1TS_REG = (1U << 2);       /* Enable GPIO2 output */
}
```

### Verification Notes
- **Board State DRC**: Passed (`run_drc`: `ok: true`, `complete: true`).
- **Register Simulation (`simulate_register_writes`)**: Passed on the generic register layer (all 11 register operations matched ESP32 addresses, reset values, and RW masks). Note that the simulator has no behavioural PWM/clock model for ESP32 (`unmodeled` for ESP32 peripherals), and `analyze_c_code` / `compile_check` currently support `stm32g474` only (`skipped` for `esp32`), so behavioural PWM output (`R1`) and ESP32 compilation (`G5-SKIPPED`) are waived as unmodeled/unsupported by the verification tools.