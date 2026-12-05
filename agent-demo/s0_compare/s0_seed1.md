On ESP32, PWM is configured via the **LEDC** (LED Control) peripheral. Most ESP32 DevKit boards connect the onboard LED to **GPIO 2** (verify against your specific board schematic).

### ESP-IDF Example (`driver/ledc.h`)

Using 10-bit resolution ($2^{10} = 1024$ steps), a 70% duty cycle is $1024 \times 0.70 \approx 717$:

```c
#include "driver/ledc.h"

#define LED_GPIO        2
#define PWM_FREQ_HZ     5000
#define PWM_RESOLUTION  LEDC_TIMER_10_BIT
#define PWM_DUTY_70_PCT 717  // (1 << 10) * 0.70

void pwm_led_init(void)
{
    ledc_timer_config_t timer_conf = {
        .speed_mode      = LEDC_LOW_SPEED_MODE,
        .duty_resolution = PWM_RESOLUTION,
        .timer_num       = LEDC_TIMER_0,
        .freq_hz         = PWM_FREQ_HZ,
        .clk_cfg         = LEDC_AUTO_CLK,
    };
    ledc_timer_config(&timer_conf);

    ledc_channel_config_t ch_conf = {
        .gpio_num   = LED_GPIO,
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .channel    = LEDC_CHANNEL_0,
        .timer_sel  = LEDC_TIMER_0,
        .duty       = PWM_DUTY_70_PCT,
        .hpoint     = 0,
    };
    ledc_channel_config(&ch_conf);
}
```

### Arduino-ESP32 (v3.x) Alternative

```cpp
const int ledPin = 2;
// 5 kHz, 8-bit resolution (0–255); 70% of 255 = 179
ledcAttach(ledPin, 5000, 8);
ledcWrite(ledPin, 179);
```

> **Note:** If your board's onboard LED is active-low, invert the duty cycle to 30% (`307` for 10-bit, `77` for 8-bit) to achieve 70% LED on-time.
