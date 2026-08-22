#include "ads1256.h"

#include <string.h>

#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "ADS1256";

/* ADS1256 commands */
#define CMD_WAKEUP   0x00
#define CMD_RDATA    0x01
#define CMD_RDATAC   0x03
#define CMD_SDATAC   0x0F
#define CMD_RREG     0x10
#define CMD_WREG     0x50
#define CMD_SELFCAL  0xF0
#define CMD_SYNC     0xFC
#define CMD_STANDBY  0xFD
#define CMD_RESET    0xFE

/* ADS1256 registers */
#define REG_STATUS   0x00
#define REG_MUX      0x01
#define REG_ADCON    0x02
#define REG_DRATE    0x03

/* Status register:
 * default configuration keeps ACAL enabled/disabled according
 * to our explicit configuration below.
 */
#define STATUS_DEFAULT 0x01

/* ADS1256 gain codes */
#define PGA_1   0
#define PGA_2   1
#define PGA_4   2
#define PGA_8   3
#define PGA_16  4
#define PGA_32  5
#define PGA_64  6

/* ADS1256 data-rate codes */
#define DRATE_30000SPS  0xF0
#define DRATE_15000SPS  0xE0
#define DRATE_7500SPS   0xD0
#define DRATE_3750SPS   0xC0
#define DRATE_2000SPS   0xB0
#define DRATE_1000SPS   0xA1
#define DRATE_500SPS    0x92
#define DRATE_100SPS    0x82
#define DRATE_60SPS     0x72
#define DRATE_50SPS     0x63
#define DRATE_30SPS     0x53
#define DRATE_25SPS     0x43
#define DRATE_15SPS     0x33
#define DRATE_10SPS     0x23
#define DRATE_5SPS      0x13
#define DRATE_2_5SPS    0x03


static esp_err_t spi_write_bytes(
    ads1256_t *adc,
    const uint8_t *data,
    size_t len
)
{
    spi_transaction_t t;

    memset(&t, 0, sizeof(t));

    t.length = len * 8;
    t.tx_buffer = data;

    return spi_device_transmit(adc->spi, &t);
}


static esp_err_t spi_transfer(
    ads1256_t *adc,
    const uint8_t *tx,
    uint8_t *rx,
    size_t len
)
{
    spi_transaction_t t;

    memset(&t, 0, sizeof(t));

    t.length = len * 8;
    t.tx_buffer = tx;
    t.rx_buffer = rx;

    return spi_device_transmit(adc->spi, &t);
}


static bool ads1256_write_register(
    ads1256_t *adc,
    uint8_t reg,
    uint8_t value
)
{
    uint8_t command[3];

    command[0] = CMD_WREG | (reg & 0x0F);
    command[1] = 0x00;
    command[2] = value;

    if (spi_write_bytes(adc, command, sizeof(command)) != ESP_OK) {
        return false;
    }

    /* Minimum command spacing. */
    esp_rom_delay_us(10);

    return true;
}


static bool ads1256_read_register(
    ads1256_t *adc,
    uint8_t reg,
    uint8_t *value
)
{
    uint8_t tx[3] = {
        CMD_RREG | (reg & 0x0F),
        0x00,
        0xFF
    };

    uint8_t rx[3] = {0};

    if (spi_transfer(adc, tx, rx, sizeof(tx)) != ESP_OK) {
        return false;
    }

    *value = rx[2];

    return true;
}


bool ads1256_wait_drdy(
    ads1256_t *adc,
    uint32_t timeout_ms
)
{
    TickType_t start = xTaskGetTickCount();
    TickType_t timeout =
        pdMS_TO_TICKS(timeout_ms);

    while (gpio_get_level(adc->drdy_pin) != 0) {

        if ((xTaskGetTickCount() - start) > timeout) {
            ESP_LOGE(TAG, "DRDY timeout");
            return false;
        }

        esp_rom_delay_us(10);
    }

    return true;
}


bool ads1256_reset(ads1256_t *adc)
{
    uint8_t cmd = CMD_RESET;

    if (spi_write_bytes(adc, &cmd, 1) != ESP_OK) {
        return false;
    }

    vTaskDelay(pdMS_TO_TICKS(5));

    return true;
}


static bool ads1256_sync_wakeup(
    ads1256_t *adc
)
{
    uint8_t sync = CMD_SYNC;

    if (spi_write_bytes(adc, &sync, 1) != ESP_OK) {
        return false;
    }

    esp_rom_delay_us(10);

    uint8_t wakeup = CMD_WAKEUP;

    if (spi_write_bytes(adc, &wakeup, 1) != ESP_OK) {
        return false;
    }

    return true;
}


bool ads1256_set_pga(
    ads1256_t *adc,
    uint8_t gain
)
{
    if (gain > PGA_64) {
        return false;
    }

    uint8_t adcon =
        gain & 0x07;

    return ads1256_write_register(
        adc,
        REG_ADCON,
        adcon
    );
}


bool ads1256_set_data_rate(
    ads1256_t *adc,
    uint8_t drate
)
{
    return ads1256_write_register(
        adc,
        REG_DRATE,
        drate
    );
}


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
)
{
    if (adc == NULL) {
        return false;
    }

    memset(adc, 0, sizeof(*adc));

    adc->drdy_pin = drdy;
    adc->pdwn_pin = pdwn;
    adc->vref = vref;
    adc->gain = 1.0f;

    /* -----------------------------
     * DRDY
     * ----------------------------- */

    gpio_config_t drdy_config = {
        .pin_bit_mask = 1ULL << drdy,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE
    };

    if (gpio_config(&drdy_config) != ESP_OK) {
        return false;
    }

    /* -----------------------------
     * PDWN
     * ----------------------------- */

    gpio_config_t pdwn_config = {
        .pin_bit_mask = 1ULL << pdwn,
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE
    };

    if (gpio_config(&pdwn_config) != ESP_OK) {
        return false;
    }

    gpio_set_level(pdwn, 1);

    /* -----------------------------
     * SPI bus
     * ----------------------------- */

    spi_bus_config_t bus_config = {
        .mosi_io_num = mosi,
        .miso_io_num = miso,
        .sclk_io_num = sclk,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = 8
    };

    esp_err_t ret =
        spi_bus_initialize(
            host,
            &bus_config,
            SPI_DMA_CH_AUTO
        );

    if (ret != ESP_OK &&
        ret != ESP_ERR_INVALID_STATE) {

        ESP_LOGE(
            TAG,
            "spi_bus_initialize failed: %s",
            esp_err_to_name(ret)
        );

        return false;
    }

    /* ADS1256 SPI mode is MODE1. */
    spi_device_interface_config_t dev_config = {
        .clock_speed_hz = 1000000,
        .mode = 1,
        .spics_io_num = cs,
        .queue_size = 1,
        .flags = 0
    };

    ret = spi_bus_add_device(
        host,
        &dev_config,
        &adc->spi
    );

    if (ret != ESP_OK) {

        ESP_LOGE(
            TAG,
            "spi_bus_add_device failed: %s",
            esp_err_to_name(ret)
        );

        return false;
    }

    /* Reset ADC */
    if (!ads1256_reset(adc)) {
        return false;
    }

    /* Stop continuous read mode */
    uint8_t sdatac = CMD_SDATAC;

    if (spi_write_bytes(adc, &sdatac, 1) != ESP_OK) {
        return false;
    }

    esp_rom_delay_us(10);

    /* STATUS */
    if (!ads1256_write_register(
            adc,
            REG_STATUS,
            STATUS_DEFAULT)) {
        return false;
    }

    /* PGA = 1 */
    if (!ads1256_set_pga(adc, PGA_1)) {
        return false;
    }

    /* 15 kSPS */
    if (!ads1256_set_data_rate(
            adc,
            DRATE_15000SPS)) {
        return false;
    }

    /* Initial channel */
    if (!ads1256_write_register(
            adc,
            REG_MUX,
            ADS1256_MUX_AIN0_AINCOM)) {
        return false;
    }

    if (!ads1256_sync_wakeup(adc)) {
        return false;
    }

    ESP_LOGI(
        TAG,
        "ADS1256 initialized: SPI=1MHz, MODE1, PGA=1, 15kSPS"
    );

    return true;
}


static int32_t sign_extend_24(
    uint32_t value
)
{
    if (value & 0x800000) {
        value |= 0xFF000000;
    }

    return (int32_t)value;
}


static bool ads1256_read_raw(
    ads1256_t *adc,
    int32_t *value
)
{
    if (!ads1256_wait_drdy(adc, 100)) {
        return false;
    }

    uint8_t tx[4] = {
        CMD_RDATA,
        0xFF,
        0xFF,
        0xFF
    };

    uint8_t rx[4] = {0};

    if (spi_transfer(
            adc,
            tx,
            rx,
            sizeof(tx)) != ESP_OK) {

        return false;
    }

    uint32_t raw =
        ((uint32_t)rx[1] << 16) |
        ((uint32_t)rx[2] << 8) |
        ((uint32_t)rx[3]);

    *value = sign_extend_24(raw);

    return true;
}


bool ads1256_read_channel(
    ads1256_t *adc,
    uint8_t channel,
    int32_t *raw_value,
    float *voltage
)
{
    if (channel >= 8) {
        return false;
    }

    /*
     * Read the current conversion first.
     *
     * Then select the next channel.
     *
     * The ADS1256 datasheet specifies the MUX/SYNC/WAKEUP
     * sequence for input cycling.
     */

    if (!ads1256_read_raw(
            adc,
            raw_value)) {

        return false;
    }

    float full_scale =
        8388607.0f;

    *voltage =
        ((float)(*raw_value) *
         adc->vref) /
        (full_scale * adc->gain);

    uint8_t mux =
        0x08 | ((channel & 0x07) << 4);

    if (!ads1256_write_register(
            adc,
            REG_MUX,
            mux)) {

        return false;
    }

    if (!ads1256_sync_wakeup(adc)) {
        return false;
    }

    return true;
}
