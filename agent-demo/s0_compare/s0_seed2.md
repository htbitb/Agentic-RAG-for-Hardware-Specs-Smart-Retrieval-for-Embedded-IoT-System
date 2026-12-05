On most ESP32 development boards (such as ESP32-DevKitC / WROOM-32), the onboard LED is connected to **GPIO 2** (verify with your board's schematic, as some boards use a different pin).

Use the **LEDC (LED Control)** peripheral in ESP-IDF (`driver/ledc.h`) to generate PWM:

```c
#include "driver/ledc.h"
#include "esp_err.h"

#define LED_GPIO        GPIO_NUM_2
#define PWM_FREQ_HZ     5000
#define PWM_RES         LEDC_TIMER_10_BIT          // 0..1023
#define PWM_DUTY_70_PCT ((1023 * 70) / 100)        // 716 (~70%)

void led_pwm_init(void)
{
    ledc_timer_config_t ledc_timer = {
        .speed_mode      = LEDC_LOW_SPEED_MODE,
        .timer_num       = LEDC_TIMER_0,
        .duty_resolution = PWM_RES,
        .freq_hz         = PWM_FREQ_HZ,
        .clk_cfg         = LEDC_AUTO_CLK
    };
    ESP_ERROR_CHECK(ledc_timer_config(&ledc_timer));

    ledc_channel_config_t ledc_channel = {
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .channel    = LEDC_CHANNEL_0,
        .timer_sel  = LEDC_TIMER_0,
        .intr_type  = LEDC_INTR_DISABLE,
        .gpio_num   = LED_GPIO,
        .duty       = PWM_DUTY_70_PCT,
        .hpoint     = 0
    };
    ESP_ERROR_CHECK(ledc_channel_config(&ledc_channel));
}
```

### Key Details
- **Duty cycle calculation:** With 10-bit resolution (`0–1023`), 70% is `1023 * 0.70 ≈ 716`.
- **Updating duty at runtime:**
  ```c
  ledc_set_duty(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0, new_duty);
  ledc_update_duty(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0);
  ```
- **Active-low LEDs:** Some boards wire the onboard LED active-low (LED lights when GPIO is `0`). If so, invert the duty cycle (`1023 - PWM_DUTY_70_PCT = 307`) for 70% brightness.
