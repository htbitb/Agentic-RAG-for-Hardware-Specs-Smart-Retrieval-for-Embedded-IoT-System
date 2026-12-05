Here is a bare-metal C implementation for the **ESP32** to drive a 7-segment LED display counting down from **9 to 0**.

### 1. Pin Assignment & Hardware Assumptions
Seven output-capable, non-strapping, non-flash GPIOs in the `GPIO0`–`GPIO31` bank were selected so all segments can be updated atomically via `GPIO_OUT_W1TS_REG` / `GPIO_OUT_W1TC_REG` [ESP32_TRM p.138]:

| Segment | ESP32 Pin | IO_MUX Register | `GPIO_FUNCn_OUT_SEL_CFG_REG` |
|---|---|---|---|
| **a** | `GPIO18` [ESP32_TRM p.133] | `0x3FF49070` [ESP32_TRM p.136] | `0x3FF44578` [ESP32_TRM p.147] |
| **b** | `GPIO19` [ESP32_TRM p.133] | `0x3FF49074` [ESP32_TRM p.136] | `0x3FF4457C` [ESP32_TRM p.147] |
| **c** | `GPIO21` [ESP32_TRM p.133] | `0x3FF4907C` [ESP32_TRM p.136] | `0x3FF44584` [ESP32_TRM p.147] |
| **d** | `GPIO22` [ESP32_TRM p.133] | `0x3FF49080` [ESP32_TRM p.136] | `0x3FF44588` [ESP32_TRM p.147] |
| **e** | `GPIO23` [ESP32_TRM p.133] | `0x3FF4908C` [ESP32_TRM p.137] | `0x3FF4458C` [ESP32_TRM p.147] |
| **f** | `GPIO25` [ESP32_TRM p.133] | `0x3FF49024` [ESP32_TRM p.136] | `0x3FF44594` [ESP32_TRM p.147] |
| **g** | `GPIO26` [ESP32_TRM p.133] | `0x3FF49028` [ESP32_TRM p.136] | `0x3FF44598` [ESP32_TRM p.147] |

* **Assumptions:**
  * **Common-cathode** 7-segment display (active-high segments). If you are using a **common-anode** display, invert the segment mask by writing `SEG_ALL_MASK` with `GPIO_OUT_W1TS_REG` and clearing `DIGIT_MASKS[d]` with `GPIO_OUT_W1TC_REG` (or set `INV_SEL` bit `[9]` in `GPIO_FUNCn_OUT_SEL_CFG_REG` [ESP32_TRM p.147]).
  * **Current-limiting resistors** are placed in series with each segment. At `VDD = 3.3 V`, ESP32 output `VOH` is at least `0.8 * VDD` (`2.64 V`) and `VOL` is at most `0.1 * VDD` (`0.33 V`) [ESP32_Datasheet p.52]. Note that `GPIO18`–`GPIO23` are on `VDD3P3_CPU` (typ. `40 mA` max source current at max drive strength, dropping toward `29 mA` per pin as more pins source simultaneously) [ESP32_Datasheet p.52], while `GPIO25`–`GPIO26` are on `VDD3P3_RTC` [ESP32_TRM p.133]. Size your series resistors to keep per-segment LED current well below those limits.
  * **Delay:** `delay_cycles()` is a simple busy-wait loop; its exact wall-clock duration depends on the CPU clock configuration.

### 2. Register Configuration Details
1. **IO_MUX (`IO_MUX_GPIOx_REG`):** Setting `MCU_SEL = 2` (bits `[14:12]`) selects the GPIO function [ESP32_TRM p.119, p.133], and `FUN_DRV = 1` (bits `[11:10]`) sets medium drive strength (`0x2400`).
2. **GPIO Matrix (`GPIO_FUNCn_OUT_SEL_CFG_REG`):** Writing `0x100` (`256`) to `OUT_SEL` (bits `[8:0]`) routes the simple `GPIO_OUT_DATA` bit directly to the pin [ESP32_TRM p.119, p.147].
3. **Output Enable & Data (`GPIO_ENABLE_W1TS_REG`, `GPIO_OUT_W1TS_REG`, `GPIO_OUT_W1TC_REG`):** Writing `1` to `GPIO_ENABLE_W1TS_REG` (`0x3FF44024`) enables output drivers for `GPIO0`–`GPIO31` [ESP32_TRM p.140], while `GPIO_OUT_W1TC_REG` (`0x3FF4400C`) and `GPIO_OUT_W1TS_REG` (`0x3FF44008`) atomically clear and set segment outputs [ESP32_TRM p.138].

### 3. Bare-Metal C Code
```c
#include <stdint.h>

#define GPIO_OUT_W1TS_REG        (*(volatile uint32_t *)0x3FF44008U)
#define GPIO_OUT_W1TC_REG        (*(volatile uint32_t *)0x3FF4400CU)
#define GPIO_ENABLE_W1TS_REG     (*(volatile uint32_t *)0x3FF44024U)

#define GPIO_FUNC18_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF44578U)
#define GPIO_FUNC19_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF4457CU)
#define GPIO_FUNC21_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF44584U)
#define GPIO_FUNC22_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF44588U)
#define GPIO_FUNC23_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF4458CU)
#define GPIO_FUNC25_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF44594U)
#define GPIO_FUNC26_OUT_SEL_CFG  (*(volatile uint32_t *)0x3FF44598U)

#define IO_MUX_GPIO18_REG        (*(volatile uint32_t *)0x3FF49070U)
#define IO_MUX_GPIO19_REG        (*(volatile uint32_t *)0x3FF49074U)
#define IO_MUX_GPIO21_REG        (*(volatile uint32_t *)0x3FF4907CU)
#define IO_MUX_GPIO22_REG        (*(volatile uint32_t *)0x3FF49080U)
#define IO_MUX_GPIO23_REG        (*(volatile uint32_t *)0x3FF4908CU)
#define IO_MUX_GPIO25_REG        (*(volatile uint32_t *)0x3FF49024U)
#define IO_MUX_GPIO26_REG        (*(volatile uint32_t *)0x3FF49028U)

/* IO_MUX: MCU_SEL = 2 (GPIO function, bits [14:12]), FUN_DRV = 1 (bits [11:10]) -> 0x2400 */
#define IO_MUX_GPIO_OUT_CFG      ((2U << 12) | (1U << 10))
/* GPIO Matrix: OUT_SEL = 0x100 (simple GPIO output) */
#define GPIO_MATRIX_SIMPLE_OUT   0x100U

#define SEG_A_BIT  (1U << 18)
#define SEG_B_BIT  (1U << 19)
#define SEG_C_BIT  (1U << 21)
#define SEG_D_BIT  (1U << 22)
#define SEG_E_BIT  (1U << 23)
#define SEG_F_BIT  (1U << 25)
#define SEG_G_BIT  (1U << 26)

#define SEG_ALL_MASK (SEG_A_BIT | SEG_B_BIT | SEG_C_BIT | SEG_D_BIT | SEG_E_BIT | SEG_F_BIT | SEG_G_BIT)

/* Common-cathode (active-high) 7-segment bitmasks for digits 0..9 */
static const uint32_t DIGIT_MASKS[10] = {
    SEG_A_BIT | SEG_B_BIT | SEG_C_BIT | SEG_D_BIT | SEG_E_BIT | SEG_F_BIT,             /* 0 */
    SEG_B_BIT | SEG_C_BIT,                                                             /* 1 */
    SEG_A_BIT | SEG_B_BIT | SEG_D_BIT | SEG_E_BIT | SEG_G_BIT,                         /* 2 */
    SEG_A_BIT | SEG_B_BIT | SEG_C_BIT | SEG_D_BIT | SEG_G_BIT,                         /* 3 */
    SEG_B_BIT | SEG_C_BIT | SEG_F_BIT | SEG_G_BIT,                                     /* 4 */
    SEG_A_BIT | SEG_C_BIT | SEG_D_BIT | SEG_F_BIT | SEG_G_BIT,                         /* 5 */
    SEG_A_BIT | SEG_C_BIT | SEG_D_BIT | SEG_E_BIT | SEG_F_BIT | SEG_G_BIT,             /* 6 */
    SEG_A_BIT | SEG_B_BIT | SEG_C_BIT,                                                 /* 7 */
    SEG_A_BIT | SEG_B_BIT | SEG_C_BIT | SEG_D_BIT | SEG_E_BIT | SEG_F_BIT | SEG_G_BIT, /* 8 */
    SEG_A_BIT | SEG_B_BIT | SEG_C_BIT | SEG_D_BIT | SEG_F_BIT | SEG_G_BIT              /* 9 */
};

static void delay_cycles(volatile uint32_t count) {
    while (count--) {
    }
}

void seven_seg_init(void) {
    IO_MUX_GPIO18_REG = IO_MUX_GPIO_OUT_CFG;
    IO_MUX_GPIO19_REG = IO_MUX_GPIO_OUT_CFG;
    IO_MUX_GPIO21_REG = IO_MUX_GPIO_OUT_CFG;
    IO_MUX_GPIO22_REG = IO_MUX_GPIO_OUT_CFG;
    IO_MUX_GPIO23_REG = IO_MUX_GPIO_OUT_CFG;
    IO_MUX_GPIO25_REG = IO_MUX_GPIO_OUT_CFG;
    IO_MUX_GPIO26_REG = IO_MUX_GPIO_OUT_CFG;

    GPIO_FUNC18_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;
    GPIO_FUNC19_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;
    GPIO_FUNC21_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;
    GPIO_FUNC22_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;
    GPIO_FUNC23_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;
    GPIO_FUNC25_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;
    GPIO_FUNC26_OUT_SEL_CFG = GPIO_MATRIX_SIMPLE_OUT;

    GPIO_ENABLE_W1TS_REG = SEG_ALL_MASK;
    GPIO_OUT_W1TC_REG    = SEG_ALL_MASK;
}

int main(void) {
    seven_seg_init();

    for (int d = 9; d >= 0; d--) {
        GPIO_OUT_W1TC_REG = SEG_ALL_MASK;
        GPIO_OUT_W1TS_REG = DIGIT_MASKS[d];
        delay_cycles(8000000U);
    }

    return 0;
}
```

### 4. Verification Summary
* **Board DRC:** Passed (`ok: true`, 0 errors, 0 warnings) for all 7 GPIO output allocations (`R1`–`R7`).
* **Register Simulation:** `simulate_register_writes` verified the register addresses, reset values, and access masks for all 17 register operations (`IO_MUX_GPIO18/19/21/22/23/25/26`, `GPIO_FUNC18/19/21/22/23/25/26_OUT_SEL_CFG`, `GPIO_ENABLE_W1TS`, `GPIO_OUT_W1TC`, `GPIO_OUT_W1TS`). Because the simulator has no behavioral GPIO output model for ESP32 (only the generic register layer) and `analyze_c_code` only supports STM32G474, `R1`–`R7` are waived for behavioral simulation.