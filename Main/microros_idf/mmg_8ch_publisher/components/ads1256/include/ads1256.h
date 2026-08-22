#ifndef ADS1256_H
#define ADS1256_H

#include <stdint.h>
#include "esp_err.h"

#define ADS1256_NUM_CHANNELS 8

#define ADS1256_PIN_MISO  19
#define ADS1256_PIN_MOSI  23
#define ADS1256_PIN_CLK   18
#define ADS1256_PIN_CS     5
#define ADS1256_PIN_DRDY  17
#define ADS1256_PIN_PDWN  16

#define ADS1256_DEFAULT_VREF  2.500f
#define ADS1256_DEFAULT_GAIN  1.0f

esp_err_t ads1256_init(void);

esp_err_t ads1256_read_channel(
    uint8_t channel,
    int32_t *raw_value);

esp_err_t ads1256_read_voltage(
    uint8_t channel,
    float *voltage);

esp_err_t ads1256_read_all(
    int32_t raw_values[ADS1256_NUM_CHANNELS]);

esp_err_t ads1256_read_all_voltage(
    float voltages[ADS1256_NUM_CHANNELS]);

float ads1256_raw_to_voltage(int32_t raw_value);

float ads1256_get_vref(void);

float ads1256_get_gain(void);

#endif