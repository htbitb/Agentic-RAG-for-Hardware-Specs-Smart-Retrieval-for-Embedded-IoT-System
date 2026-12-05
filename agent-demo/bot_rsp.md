Here is the bare-metal register-level configuration for generating a **70% duty cycle PWM** on **GPIO2** (the onboard/internal LED) using the ESP32 **LED PWM Controller (LEDC)** High-Speed Channel 0 (`HSCH0`) and High-Speed Timer 0 (`HSTIMER0`).

### Design Assumptions & Notes
- **PWM Frequency:** Since no frequency was specified, **5 kHz** is used (a standard flicker-free frequency for LED dimming), clocked from `APB_CLK` (80 MHz) [ESP32_TRM p.631].
- **LED Polarity:** Assumes the onboard LED on `GPIO2` is **active-high** (70% high time). If your board uses an active-low LED, set `GPIO_FUNC2_OUT_INV_SEL` (bit 10) in `GPIO_FUNC2_OUT_SEL_CFG_REG` or use `30%` duty.
- **Strapping Pin Notice:** `GPIO2` is a strapping pin with a default pull-down at reset [ESP32_Datasheet p.22]. Driving it as an output after boot is safe, provided any external LED circuit does not pull `GPIO2` high during reset/boot.
- **Verification Scope:** Register addresses, reset values, and access masks were verified with `simulate_register_writes` on ESP32; however, the simulator does not include a behavioural/waveform model for ESP32 LEDC/GPIO peripherals, and `analyze_c_code` / `compile_check` support STM32G474 only.

---

### Parameter Derivation (5 kHz, 13-bit, 70% Duty)
1. **Timer Resolution & Frequency:**
   From the LEDC timer frequency equation [ESP32_TRM p.630–631]:
   $$f_{\text{sig\_outn}} = \frac{f_{\text{LEDC\_CLKx}}}{\text{LEDC\_CLK\_DIVx} \cdot 2^{\text{LEDC\_HSTIMERx\_DUTY\_RES}}}$$
   With $f_{\text{LEDC\_CLK0}} = \text{APB\_CLK} = 80\text{ MHz}$ and a 13-bit counter resolution ($\text{LEDC\_HSTIMER0\_DUTY\_RES} = 13$, counter range $2^{13} = 8192$):
   $$\text{LEDC\_CLK\_DIV0} = \frac{80{,}000{,}000}{5{,}000 \times 8192} = \frac{80{,}000{,}000}{40{,}960{,}000} = 1.953125$$
   `LEDC_CLK_DIV_NUM_HSTIMER0` is an 18-bit fixed-point divider (`A + B/256`, where `[17:8]` is integer `A` and `[7:0]` is fractional `B`) [ESP32_TRM p.630]:
   - Integer part $A = 1$, fractional part $B = 0.953125 \times 256 = 244$.
   - Divider register field value: `(1 << 8) | 244 = 500`, giving an exact 5.000 kHz output (written to bits `[22:5]` of `LEDC_HSTIMER0_CONF_REG`, resulting in `0x0207A10D`).

2. **70% Duty Cycle:**
   `LEDC_DUTY_HSCH0` is a 25-bit register (`[24:4]` integer compare value, `[3:0]` fractional dither) [ESP32_TRM p.637]:
   - Integer counts for 70% of $2^{13} = 8192$: $0.70 \times 8192 = 5734.4 \approx 5734$ (actual duty = $5734 / 8192 = 69.995\%$).
   - Shifted left by 4 bits for `LEDC_HSCH0_DUTY_REG`: `5734 << 4 = 91744 = 0x00016660`.
   - `LEDC_HPOINT_HSCH0 = 0` so the output goes high at counter `0` and low at `5734` [ESP32_TRM p.637].

---

### Register Configuration Sequence & Citations
1. **Enable LEDC Clock & Release Reset:**
   - Set `DPORT_LEDC_CLK_EN` (bit 11) in `DPORT_PERIP_CLK_EN_REG` (`0x3FF000C0`) and clear `DPORT_LEDC_RST` (bit 11) in `DPORT_PERIP_RST_EN_REG` (`0x3FF000C4`) [ESP32_TRM p.245, 253–256].
2. **Select Global `APB_CLK` (80 MHz):**
   - Set `LEDC_APB_CLK_SEL = 1` (bit 0) in `LEDC_CONF_REG` (`0x3FF59190`) [ESP32_TRM p.633, 646].
3. **Configure High-Speed Timer 0 (`LEDC_HSTIMER0_CONF_REG`, `0x3FF59140`):**
   - Select `APB_CLK` (`LEDC_TICK_SEL_HSTIMER0`, bit 25 = 1), `LEDC_CLK_DIV_NUM_HSTIMER0` (bits `[22:5] = 500`), `LEDC_HSTIMER0_DUTY_RES` (bits `[4:0] = 13`), and release `LEDC_HSTIMER0_RST` (bit 24 = 0) [ESP32_TRM p.636, 641–642].
4. **Configure High-Speed Channel 0 (`HSCH0`):**
   - `LEDC_HSCH0_HPOINT_REG` (`0x3FF59004`) = `0` [ESP32_TRM p.637].
   - `LEDC_HSCH0_DUTY_REG` (`0x3FF59008`) = `0x00016660` [ESP32_TRM p.637].
   - `LEDC_HSCH0_CONF0_REG` (`0x3FF59000`): `LEDC_TIMER_SEL_HSCH0 = 0` (bits `[1:0]`), `LEDC_SIG_OUT_EN_HSCH0 = 1` (bit 2) [ESP32_TRM p.637].
   - `LEDC_HSCH0_CONF1_REG` (`0x3FF5900C`): set `LEDC_DUTY_START_HSCH0` (bit 31 = 1) to latch the duty cycle [ESP32_TRM p.637–638].
5. **Route `ledc_hs_sig_out0` (Signal 71) to `GPIO2`:**
   - `GPIO_FUNC2_OUT_SEL_CFG_REG` (`0x3FF44530 + 4*2 = 0x3FF44538`): set `GPIO_FUNC2_OUT_SEL = 71` (`0x00000047`, `ledc_hs_sig_out0`) and `GPIO_FUNC2_OEN_SEL = 0` so the peripheral controls output enable [ESP32_TRM p.119, 127, 135, 147; ESP32_Datasheet p.65].
   - `GPIO_ENABLE_W1TS_REG` (`0x3FF44024`) = `(1U << 2)` (`0x00000004`) to enable output on GPIO2 [ESP32_TRM p.119, 134].
   - `IO_MUX_GPIO2_REG` (`0x3FF49040`): set `MCU_SEL` (bits `[14:12]`) to `2` (GPIO function, `0x00002000`) [ESP32_TRM p.119, 136, 149].

---

### Bare-Metal C Code (`esp32_ledc_gpio2_pwm.c`)

```c
#include <stdint.h>

#define REG32(addr) (*(volatile uint32_t *)(addr))

/* DPORT peripheral clock & reset registers */
#define DPORT_PERIP_CLK_EN_REG      REG32(0x3FF000C0U)
#define DPORT_PERIP_RST_EN_REG      REG32(0x3FF000C4U)
#define DPORT_LEDC_CLK_EN           (1U << 11)
#define DPORT_LEDC_RST              (1U << 11)

/* LEDC global, timer 0, and high-speed channel 0 registers */
#define LEDC_CONF_REG               REG32(0x3FF59190U)
#define LEDC_APB_CLK_SEL            (1U << 0)

#define LEDC_HSTIMER0_CONF_REG      REG32(0x3FF59140U)
#define LEDC_TICK_SEL_HSTIMER0      (1U << 25)
#define LEDC_HSTIMER0_RST           (1U << 24)
#define LEDC_HSTIMER0_PAUSE         (1U << 23)
#define LEDC_CLK_DIV_SHIFT          5U
#define LEDC_DUTY_RES_SHIFT         0U

#define LEDC_HSCH0_CONF0_REG        REG32(0x3FF59000U)
#define LEDC_HSCH0_HPOINT_REG       REG32(0x3FF59004U)
#define LEDC_HSCH0_DUTY_REG         REG32(0x3FF59008U)
#define LEDC_HSCH0_CONF1_REG        REG32(0x3FF5900CU)

#define LEDC_SIG_OUT_EN_HSCH0       (1U << 2)
#define LEDC_DUTY_START_HSCH0       (1U << 31)

/* GPIO Matrix & IO MUX for GPIO2 */
#define GPIO_ENABLE_W1TS_REG        REG32(0x3FF44024U)
#define GPIO_FUNC2_OUT_SEL_CFG_REG  REG32(0x3FF44538U)
#define IO_MUX_GPIO2_REG            REG32(0x3FF49040U)

#define LEDC_HS_SIG_OUT0_IDX        71U
#define IO_MUX_MCU_SEL_MASK         (0x7U << 12)
#define IO_MUX_MCU_SEL_GPIO         (2U << 12)

void esp32_led_pwm_init_70pct(void)
{
    /* 1. Enable LEDC peripheral clock and release reset */
    DPORT_PERIP_CLK_EN_REG |= DPORT_LEDC_CLK_EN;
    DPORT_PERIP_RST_EN_REG &= ~DPORT_LEDC_RST;

    /* 2. Select APB_CLK (80 MHz) for LEDC */
    LEDC_CONF_REG = LEDC_APB_CLK_SEL;

    /* 3. Configure High-Speed Timer 0: APB_CLK, 13-bit resolution, 5 kHz (div = 1 + 244/256) */
    const uint32_t div_num = (1U << 8) | 244U;
    const uint32_t duty_res = 13U;

    LEDC_HSTIMER0_CONF_REG = LEDC_TICK_SEL_HSTIMER0 | LEDC_HSTIMER0_RST |
                             (div_num << LEDC_CLK_DIV_SHIFT) | (duty_res << LEDC_DUTY_RES_SHIFT);
    LEDC_HSTIMER0_CONF_REG = LEDC_TICK_SEL_HSTIMER0 |
                             (div_num << LEDC_CLK_DIV_SHIFT) | (duty_res << LEDC_DUTY_RES_SHIFT);

    /* 4. Configure High-Speed Channel 0 for 70% duty cycle (5734 / 8192 = 69.995%) */
    LEDC_HSCH0_HPOINT_REG = 0U;
    LEDC_HSCH0_DUTY_REG   = (5734U << 4);
    LEDC_HSCH0_CONF0_REG  = LEDC_SIG_OUT_EN_HSCH0; /* Timer 0 selected (bits [1:0] = 0), output enabled */
    LEDC_HSCH0_CONF1_REG  = LEDC_DUTY_START_HSCH0; /* Latch duty configuration */

    /* 5. Route ledc_hs_sig_out0 (71) through GPIO Matrix to GPIO2 and set IO_MUX to GPIO */
    GPIO_FUNC2_OUT_SEL_CFG_REG = LEDC_HS_SIG_OUT0_IDX;
    GPIO_ENABLE_W1TS_REG       = (1U << 2);
    IO_MUX_GPIO2_REG           = (IO_MUX_GPIO2_REG & ~IO_MUX_MCU_SEL_MASK) | IO_MUX_MCU_SEL_GPIO;
}
```