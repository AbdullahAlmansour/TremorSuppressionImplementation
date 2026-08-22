#ifndef ADS1256_H
#define ADS1256_H

#include <stdint.h>
#include <stdbool.h>

#include "driver/spi_master.h"
#include "driver/gpio.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    spi_device_handle_t spi;

    gpio_num_t drdy_pin;
    gpio_num_t pdwn_pin;

    float vref;
    float gain;
} ads1256_t;

typedef enum {
    ADS1256_MUX_AIN0_AINCOM = 0x08,
    ADS1256_MUX_AIN1_AINCOM = 0x18,
    ADS1256_MUX_AIN2_AINCOM = 0x28,
    ADS1256_MUX_AIN3_AINCOM = 0x38,
    ADS1256_MUX_AIN4_AINCOM = 0x48,
    ADS1256_MUX_AIN5_AINCOM = 0x58,
    ADS1256_MUX_AIN6_AINCOM = 0x68,
    ADS1256_MUX_AIN7_AINCOM = 0x78
} ads1256_mux_t;

bool ads1256_init(
    ads1256_t *adc,
    spi_host_device_t host,
    gpio_num_t mosi,
    gpio_num_t miso,
    gpio_num_t sclk,
    gpio_num_t cs,
    gpio_num_t drdy,
    gpio_num_t pdwn,
    float vref
);

bool ads1256_reset(ads1256_t *adc);

bool ads1256_set_pga(
    ads1256_t *adc,
    uint8_t gain
);

bool ads1256_set_data_rate(
    ads1256_t *adc,
    uint8_t drate
);

bool ads1256_read_channel(
    ads1256_t *adc,
    uint8_t channel,
    int32_t *raw_value,
    float *voltage
);

bool ads1256_wait_drdy(
    ads1256_t *adc,
    uint32_t timeout_ms
);

#ifdef __cplusplus
}
#endif

#endif
