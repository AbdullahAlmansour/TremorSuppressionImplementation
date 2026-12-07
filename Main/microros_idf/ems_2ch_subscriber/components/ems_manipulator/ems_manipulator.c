#include <stdint.h>
#include <stdbool.h>
#include "esp_log.h"
#include "driver/gpio.h"
#include "driver/dac_oneshot.h"
#include "ems_manipulator.h"

#define RELAY_1_GPIO GPIO_NUM_22
#define RELAY_2_GPIO GPIO_NUM_23

static const char *TAG = "EMS_MANIP";

static dac_oneshot_handle_t dac25 = NULL;
static dac_oneshot_handle_t dac26 = NULL;

void dac_init(void) {
    dac_oneshot_config_t config25 = { .chan_id = DAC_CHAN_0 }; // GPIO 25
    dac_oneshot_config_t config26 = { .chan_id = DAC_CHAN_1 }; // GPIO 26

    if (dac_oneshot_new_channel(&config25, &dac25) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to init DAC0");
        return;
    }
    if (dac_oneshot_new_channel(&config26, &dac26) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to init DAC1");
        return;
    }

    dac_oneshot_output_voltage(dac25, 0);
    dac_oneshot_output_voltage(dac26, 0);
}

void set_dac_output(uint8_t channel, uint8_t value) {
    if (channel == 0) {
        if (dac25 == NULL) {
            ESP_LOGE(TAG, "DAC0 not initialized");
            return;
        }
        dac_oneshot_output_voltage(dac25, value);
    } else if (channel == 1) {
        if (dac26 == NULL) {
            ESP_LOGE(TAG, "DAC1 not initialized");
            return;
        }
        dac_oneshot_output_voltage(dac26, value);
    } else {
        ESP_LOGE(TAG, "Invalid DAC channel: %d", channel);
    }
}

void relay_init(void) {
    // Pre-set output levels before enabling output drivers to avoid boot glitches
    gpio_set_level(RELAY_1_GPIO, 0);
    gpio_set_level(RELAY_2_GPIO, 0);

    gpio_config_t io_conf = {
        .pin_bit_mask = (1ULL << RELAY_1_GPIO) | (1ULL << RELAY_2_GPIO),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE
    };
    gpio_config(&io_conf);
}

void set_relay_state(uint8_t channel, bool state) {
    uint32_t level = state ? 1 : 0;

    if (channel == 0) {
        gpio_set_level(RELAY_1_GPIO, level);
    } else if (channel == 1) {
        gpio_set_level(RELAY_2_GPIO, level);
    } else {
        ESP_LOGE(TAG, "Invalid relay channel: %d", channel);
    }
}