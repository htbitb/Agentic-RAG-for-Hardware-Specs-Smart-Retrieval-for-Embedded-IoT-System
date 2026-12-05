In ESP-IDF, use the **LEDC** (LED Control) peripheral. On most ESP32 DevKits, the onboard LED is connected to **GPIO 2** (verify your specific board schematic).

For an 8-bit resolution ($2^8 = 256$ steps), a 70% duty cycle is $256 \times 0.70 \approx 179$.

```c
#include "driver/ledc.h"

#define LED_GPIO        2
#define LEDC_FREQUENCY  5000    // 5 kHz
#define LEDC_DUTY_70    179     // 70% of 256 (8-bit)

void led_pwm_init(void)
{
    ledc_timer_config_t ledc_timer = {
        .speed_mode       = LEDC_LOW_SPEED_MODE,
        .duty_resolution  = LEDC_TIMER_8_BIT,
        .timer_num        = LEDC_TIMER_0,
        .freq_hz          = LEDC_FREQUENCY,
        .clk_cfg          = LEDC_AUTO_CLK
    };
    ledc_timer_config(&ledc_timer);

    ledc_channel_config_t ledc_channel = {
        .speed_mode     = LEDC_LOW_SPEED_MODE,
        .channel        = LEDC_CHANNEL_0,
        .timer_sel      = LEDC_TIMER_0,
        .intr_type      = LEDC_INTR_DISABLE,
        .gpio_num       = LED_GPIO,
        .duty           = LEDC_DUTY_70,
        .hpoint         = 0
    };
    ledc_channel_config(&ledc_channel);
}
```

### Arduino Framework Alternative
If using the Arduino core for ESP32 (v3.x):
```cpp
#define LED_GPIO 2

void setup() {
    ledcAttach(LED_GPIO, 5000, 8); // GPIO 2, 5 kHz, 8-bit resolution
    ledcWrite(LED_GPIO, 179);      // 70% duty cycle
}
```
