#include "ads1256.h"

#include <string.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "driver/spi_master.h"
#include "driver/gpio.h"

#include "esp_log.h"
#include "esp_rom_sys.h"


#define ADS1256_SPI_HOST SPI2_HOST

#define ADS1256_VREF ADS1256_DEFAULT_VREF
#define ADS1256_GAIN ADS1256_DEFAULT_GAIN

#define ADS1256_MAX_CODE 8388607.0f


/* ADS1256 commands */
#define CMD_WAKEUP  0x00
#define CMD_RDATA   0x01
#define CMD_RREG    0x10
#define CMD_WREG    0x50
#define CMD_SYNC    0xFC
#define CMD_RESET   0xFE


/* ADS1256 registers */
#define REG_STATUS  0x00
#define REG_MUX     0x01
#define REG_ADCON   0x02
#define REG_DRATE   0x03


static const char *TAG = "ADS1256";

static spi_device_handle_t spi;


/* ------------------------------------------------------------
 * GPIO
 * ------------------------------------------------------------ */

static void init_gpios(void)
{
    gpio_config_t io_conf = {
        .intr_type = GPIO_INTR_DISABLE,
        .mode = GPIO_MODE_INPUT,
        .pin_bit_mask = (1ULL << ADS1256_PIN_DRDY),
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .pull_up_en = GPIO_PULLUP_ENABLE
    };

    ESP_ERROR_CHECK(gpio_config(&io_conf));


    io_conf.mode = GPIO_MODE_OUTPUT;
    io_conf.pin_bit_mask =
        (1ULL << ADS1256_PIN_CS) |
        (1ULL << ADS1256_PIN_PDWN);

    io_conf.pull_up_en = GPIO_PULLUP_DISABLE;
    io_conf.pull_down_en = GPIO_PULLDOWN_DISABLE;

    ESP_ERROR_CHECK(gpio_config(&io_conf));


    gpio_set_level(ADS1256_PIN_CS, 1);


    /*
     * Hardware reset.
     */
    ESP_LOGI(TAG, "Resetting ADS1256...");

    gpio_set_level(ADS1256_PIN_PDWN, 0);

    vTaskDelay(pdMS_TO_TICKS(50));

    gpio_set_level(ADS1256_PIN_PDWN, 1);

    vTaskDelay(pdMS_TO_TICKS(100));
}


/* ------------------------------------------------------------
 * SPI
 * ------------------------------------------------------------ */

static void init_spi(void)
{
    spi_bus_config_t buscfg = {
        .miso_io_num = ADS1256_PIN_MISO,
        .mosi_io_num = ADS1256_PIN_MOSI,
        .sclk_io_num = ADS1256_PIN_CLK,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = 32
    };


    spi_device_interface_config_t devcfg = {
        .clock_speed_hz = 1500000,
        .mode = 1,
        .spics_io_num = -1,
        .queue_size = 1
    };


    ESP_ERROR_CHECK(
        spi_bus_initialize(
            ADS1256_SPI_HOST,
            &buscfg,
            SPI_DMA_CH_AUTO
        )
    );


    ESP_ERROR_CHECK(
        spi_bus_add_device(
            ADS1256_SPI_HOST,
            &devcfg,
            &spi
        )
    );
}


/* ------------------------------------------------------------
 * DRDY
 * ------------------------------------------------------------ */

static void wait_drdy(void)
{
    while (gpio_get_level(ADS1256_PIN_DRDY) == 1) {
        vTaskDelay(pdMS_TO_TICKS(1));
    }
}


/* ------------------------------------------------------------
 * Send command
 * ------------------------------------------------------------ */

static void send_command(uint8_t command)
{
    spi_transaction_t t;

    memset(&t, 0, sizeof(t));

    t.length = 8;
    t.tx_buffer = &command;

    ESP_ERROR_CHECK(
        spi_device_polling_transmit(spi, &t)
    );
}


/* ------------------------------------------------------------
 * Write register
 * ------------------------------------------------------------ */

static void write_register(uint8_t reg, uint8_t value)
{
    uint8_t data[3];

    data[0] = CMD_WREG | (reg & 0x0F);
    data[1] = 0x00;
    data[2] = value;


    gpio_set_level(ADS1256_PIN_CS, 0);


    spi_transaction_t t;

    memset(&t, 0, sizeof(t));

    t.length = 24;
    t.tx_buffer = data;

    ESP_ERROR_CHECK(
        spi_device_polling_transmit(spi, &t)
    );


    gpio_set_level(ADS1256_PIN_CS, 1);

    esp_rom_delay_us(10);
}


/* ------------------------------------------------------------
 * Read register
 * ------------------------------------------------------------ */

static uint8_t read_register(uint8_t reg)
{
    uint8_t command[2];

    command[0] = CMD_RREG | (reg & 0x0F);
    command[1] = 0x00;


    gpio_set_level(ADS1256_PIN_CS, 0);


    spi_transaction_t t;

    memset(&t, 0, sizeof(t));

    t.length = 16;
    t.tx_buffer = command;

    ESP_ERROR_CHECK(
        spi_device_polling_transmit(spi, &t)
    );


    esp_rom_delay_us(7);


    uint8_t value = 0;

    memset(&t, 0, sizeof(t));

    t.length = 8;
    t.rx_buffer = &value;

    ESP_ERROR_CHECK(
        spi_device_polling_transmit(spi, &t)
    );


    gpio_set_level(ADS1256_PIN_CS, 1);

    return value;
}


/* ------------------------------------------------------------
 * Read ADC conversion
 * ------------------------------------------------------------ */

static int32_t read_data(void)
{
    uint8_t rx_data[3] = {0};


    gpio_set_level(ADS1256_PIN_CS, 0);


    uint8_t command = CMD_RDATA;

    spi_transaction_t t;

    memset(&t, 0, sizeof(t));

    t.length = 8;
    t.tx_buffer = &command;

    ESP_ERROR_CHECK(
        spi_device_polling_transmit(spi, &t)
    );


    /*
     * ADS1256 t6 delay.
     */
    esp_rom_delay_us(7);


    memset(&t, 0, sizeof(t));

    t.length = 24;
    t.rx_buffer = rx_data;

    ESP_ERROR_CHECK(
        spi_device_polling_transmit(spi, &t)
    );


    gpio_set_level(ADS1256_PIN_CS, 1);


    /*
     * Assemble 24-bit ADC result.
     */
    int32_t value =
        ((int32_t)rx_data[0] << 16) |
        ((int32_t)rx_data[1] << 8) |
        (int32_t)rx_data[2];


    /*
     * Sign extend 24-bit two's complement.
     */
    if (value & 0x800000) {
        value |= 0xFF000000;
    }


    return value;
}


/* ------------------------------------------------------------
 * Select channel
 *
 * AINx - AINCOM
 * ------------------------------------------------------------ */

static void select_channel(uint8_t channel)
{
    if (channel > 7) {
        return;
    }


    /*
     * Positive input = AINx
     * Negative input = AINCOM
     */
    uint8_t mux =
        ((channel & 0x07) << 4) | 0x08;


    write_register(REG_MUX, mux);


    /*
     * Synchronize ADC.
     */
    gpio_set_level(ADS1256_PIN_CS, 0);

    send_command(CMD_SYNC);

    gpio_set_level(ADS1256_PIN_CS, 1);


    esp_rom_delay_us(10);


    /*
     * Wake ADC.
     */
    gpio_set_level(ADS1256_PIN_CS, 0);

    send_command(CMD_WAKEUP);

    gpio_set_level(ADS1256_PIN_CS, 1);
}


/* ------------------------------------------------------------
 * PUBLIC API
 * ------------------------------------------------------------ */

esp_err_t ads1256_init(void)
{
    ESP_LOGI(TAG, "Initializing ADS1256");


    init_gpios();

    init_spi();


    /*
     * Software reset.
     */
    gpio_set_level(ADS1256_PIN_CS, 0);

    send_command(CMD_RESET);

    gpio_set_level(ADS1256_PIN_CS, 1);


    vTaskDelay(pdMS_TO_TICKS(10));


    wait_drdy();


    /*
     * Read STATUS for diagnostic purposes.
     */
    uint8_t status = read_register(REG_STATUS);

    ESP_LOGI(TAG,
             "STATUS = 0x%02X",
             status);


    /*
     * PGA = 1.
     */
    write_register(REG_ADCON, 0x00);


    // /*
    //  * 1000 SPS (0xA1) -> ~0.2–0.3 kHz 8-channel scan (~1.6 ms per sweep)
    //  * 7500 SPS (0xD0) -> ~1.6–1.9 kHz 8-channel scan (~0.55 ms per sweep)
    //  * 15000 SPS (0xE0) -> ~2.6–3.1 kHz 8-channel scan (~0.35 ms per sweep)
    //  * 30000 SPS (0xF0) -> ~5.2–6.1 kHz 8-channel scan (~0.17 ms per sweep)
    //  */
    // write_register(REG_DRATE, 0xA1);
    write_register(REG_DRATE, 0xF0); 


    /*
     * Start at AIN0 - AINCOM.
     */
    select_channel(0);


    wait_drdy();


    /*
     * Discard first conversion.
     */
    (void)read_data();


    ESP_LOGI(TAG,
             "ADS1256 initialized successfully");


    return ESP_OK;
}


/* ------------------------------------------------------------
 * Read one raw channel
 * ------------------------------------------------------------ */

esp_err_t ads1256_read_channel(
    uint8_t channel,
    int32_t *raw_value)
{
    if (raw_value == NULL) {
        return ESP_ERR_INVALID_ARG;
    }


    if (channel >= ADS1256_NUM_CHANNELS) {
        return ESP_ERR_INVALID_ARG;
    }


    select_channel(channel);


    wait_drdy();


    *raw_value = read_data();


    return ESP_OK;
}


/* ------------------------------------------------------------
 * Raw -> voltage
 * ------------------------------------------------------------ */

float ads1256_raw_to_voltage(int32_t raw_value)
{
    return ((float)raw_value * ADS1256_VREF) /
           (ADS1256_MAX_CODE * ADS1256_GAIN);
}


/* ------------------------------------------------------------
 * Read one channel as voltage
 * ------------------------------------------------------------ */

esp_err_t ads1256_read_voltage(
    uint8_t channel,
    float *voltage)
{
    if (voltage == NULL) {
        return ESP_ERR_INVALID_ARG;
    }


    int32_t raw_value;


    esp_err_t ret =
        ads1256_read_channel(
            channel,
            &raw_value
        );


    if (ret != ESP_OK) {
        return ret;
    }


    *voltage =
        ads1256_raw_to_voltage(raw_value);


    return ESP_OK;
}


/* ------------------------------------------------------------
 * Read all raw channels
 * ------------------------------------------------------------ */

esp_err_t ads1256_read_all(
    int32_t raw_values[ADS1256_NUM_CHANNELS])
{
    if (raw_values == NULL) {
        return ESP_ERR_INVALID_ARG;
    }


    for (uint8_t channel = 0;
         channel < ADS1256_NUM_CHANNELS;
         channel++) {

        esp_err_t ret =
            ads1256_read_channel(
                channel,
                &raw_values[channel]
            );


        if (ret != ESP_OK) {
            return ret;
        }
    }


    return ESP_OK;
}


/* ------------------------------------------------------------
 * Read all channels as voltage
 * ------------------------------------------------------------ */

esp_err_t ads1256_read_all_voltage(
    float voltages[ADS1256_NUM_CHANNELS])
{
    if (voltages == NULL) {
        return ESP_ERR_INVALID_ARG;
    }


    for (uint8_t channel = 0;
         channel < ADS1256_NUM_CHANNELS;
         channel++) {

        esp_err_t ret =
            ads1256_read_voltage(
                channel,
                &voltages[channel]
            );


        if (ret != ESP_OK) {
            return ret;
        }
    }


    return ESP_OK;
}


/* ------------------------------------------------------------
 * Get VREF
 * ------------------------------------------------------------ */

float ads1256_get_vref(void)
{
    return ADS1256_VREF;
}


/* ------------------------------------------------------------
 * Get PGA gain
 * ------------------------------------------------------------ */

float ads1256_get_gain(void)
{
    return ADS1256_GAIN;
}