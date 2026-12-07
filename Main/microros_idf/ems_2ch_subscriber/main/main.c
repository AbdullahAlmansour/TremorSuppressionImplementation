/* Electrical Muscle Stimulation (EMS) 2-channel subscriber using micro-ROS on ESP32
   UDP transport build: initialises NVS and Wi-Fi STA, two 8-bit DAC channels,
   two relay outputs, two ADC channels, and a micro-ROS node subscribing to
   2-channel EMS commands.
*/

// Standard headers
#include <stdint.h>
#include <stdlib.h>

// FreeRTOS & ESP-IDF headers
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_system.h"
#include "esp_err.h"
#include "nvs_flash.h"
#include "esp_adc/adc_oneshot.h"

// Custom libraries
#include "wifi_config.h"
#include "ros_subscriber.h"
#include "ems_manipulator.h"

void app_main(void) {

    ///// 1. NVS & Wi-Fi Initialisation /////
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);

    wifi_init_sta();
    wait_for_wifi_connection();

    ///// 2. ADC Initialisation (ESP-IDF v5/v6 Oneshot Driver) /////
    adc_oneshot_unit_handle_t adc1_handle;
    adc_oneshot_unit_init_cfg_t init_config1 = {
        .unit_id = ADC_UNIT_1,
    };
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&init_config1, &adc1_handle));

    adc_oneshot_chan_cfg_t adc_config = {
        .bitwidth = ADC_BITWIDTH_DEFAULT, // 12-bit (0–4095)
        .atten = ADC_ATTEN_DB_12,         // Full ~0–3.3 V input range
    };
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc1_handle, ADC_CHANNEL_0, &adc_config)); // GPIO 36 (VP)
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc1_handle, ADC_CHANNEL_3, &adc_config)); // GPIO 39 (VN)

    ///// 3. Hardware and micro-ROS Initialisation /////
    relay_init();
    dac_init();
    micro_ros_init();

    ///// 4. Main Loop /////
    int adc_reading1 = 0;
    int adc_reading2 = 0;
    uint32_t adc_div = 0;

    while (1) {
        // Drain all queued incoming UDP packets without blocking
        for (int i = 0; i < 10; i++) {
            ros_spin_some(0);
        }

        // Publish ADC at 20 Hz (every 10th 5 ms loop)
        if (++adc_div >= 10) {
            adc_div = 0;
            adc_oneshot_read(adc1_handle, ADC_CHANNEL_0, &adc_reading1);
            adc_oneshot_read(adc1_handle, ADC_CHANNEL_3, &adc_reading2);

            ros_publish_adc((uint16_t)adc_reading1);
            (void)adc_reading2;
        }

        vTaskDelay(pdMS_TO_TICKS(5));
    }
}