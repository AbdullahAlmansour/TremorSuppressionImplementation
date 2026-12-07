/* Mechanomyography (MMG) 8-channel publisher using micro-ROS on ESP32
   This code is designed to run on an ESP32 microcontroller and publish 8-channel mechanomyography (MMG) data using the micro-ROS framework. 
   It initialises a micro-ROS node, creates a best-effort publisher for the MMG data, samples the ADS1256 at 500 Hz on Core 1,
   and publishes batches of 10 consecutive 8-channel frames (80 int32 values) at 50 Hz over UDP.
   Author: Abdullah Almansour
   Date: 2026-08-15
*/
////////////////////////////////////////////////////////////////////////////////////////
// Standard headers
#include <string.h> 
#include <stdio.h>
#include <unistd.h> 
#include <stdlib.h>
#include <stdbool.h>

// ESP-IDF headers
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include "esp_system.h"

// micro-ROS headers
#include <uros_network_interfaces.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <std_msgs/msg/int32_multi_array.h>
#include <rclc/rclc.h>
#include <rclc/executor.h> 
#ifdef CONFIG_MICRO_ROS_ESP_XRCE_DDS_MIDDLEWARE 
    #include <rmw_microros/rmw_microros.h>
#endif

// WiFi header
#include "esp_wifi.h"

// Components libraries
#include "ads1256.h"

// Defining macros for error checking: 
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Aborting.\n",__LINE__,(int)temp_rc);vTaskDelete(NULL);}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Continuing.\n",__LINE__,(int)temp_rc);}}

// Sampling & Batching Configuration
#define SAMPLE_RATE_HZ       500
#define SAMPLE_PERIOD_MS     (1000 / SAMPLE_RATE_HZ)   // 2 ms period (requires CONFIG_FREERTOS_HZ = 1000)
#define SAMPLES_PER_PACKET   10                        // 10 frames/packet -> 50 Hz UDP publish rate
#define BATCH_LENGTH         (ADS1256_NUM_CHANNELS * SAMPLES_PER_PACKET) // 80 int32_t values per packet

////////////////////////////////////////////////////////////////////////////////////////
// Defining global variables
// ROS2 Publisher and message structures
rcl_publisher_t publisher;
std_msgs__msg__Int32MultiArray msg;

// Ping-pong double buffer for lock-free ADC acquisition -> micro-ROS publish handoff
static int32_t batch_buffers[2][BATCH_LENGTH];
static volatile uint8_t active_write_buf = 0;
static volatile uint8_t ready_read_buf = 0;
static SemaphoreHandle_t batch_ready_sem = NULL;

////////////////////////////////////////////////////////////////////////////////////////
// Function declarations
void adc_acquisition_task(void * arg);
void micro_ros_task(void * arg);

////////////////////////////////////////////////////////////////////////////////////////
// Main application
void app_main(void) {
    #if defined(CONFIG_MICRO_ROS_ESP_NETIF_WLAN) || defined(CONFIG_MICRO_ROS_ESP_NETIF_ENET)
        ESP_ERROR_CHECK(uros_network_interface_initialize()); // Initialize the network interface for micro-ROS communication
    #endif

    esp_wifi_set_ps(WIFI_PS_NONE); // Disable Wi-Fi power save mode to prevent UDP latency spikes

    // Initialise ADS1256
    ESP_ERROR_CHECK(ads1256_init());

    // Create binary semaphore to signal when a 10-sample batch is ready
    batch_ready_sem = xSemaphoreCreateBinary();
    configASSERT(batch_ready_sem != NULL);

    // Pin micro-ROS task to APP_CPU (Core 1) to allow PRO_CPU (Core 0) to handle Wi-Fi
    xTaskCreatePinnedToCore(
            micro_ros_task,
            "uros_task",
            CONFIG_MICRO_ROS_APP_STACK,
            NULL,
            CONFIG_MICRO_ROS_APP_TASK_PRIO,
            NULL,
            1);
}

////////////////////////////////////////////////////////////////////////////////////////
// Function definitions

/*
   Deterministic 500 Hz ADC acquisition task pinned to Core 1.
   Reads all 8 ADS1256 channels every 2 ms and swaps the ping-pong buffer every 10 samples.
*/
void adc_acquisition_task(void * arg) {
    (void)arg;
    int32_t raw[ADS1256_NUM_CHANNELS];
    uint32_t sample_idx = 0;

    TickType_t xLastWakeTime = xTaskGetTickCount();
    const TickType_t xFrequency = pdMS_TO_TICKS(SAMPLE_PERIOD_MS);

    while (1) {
        if (ads1256_read_all(raw) == ESP_OK) {
            memcpy(&batch_buffers[active_write_buf][sample_idx * ADS1256_NUM_CHANNELS],
                   raw,
                   sizeof(raw));
            sample_idx++;

            if (sample_idx >= SAMPLES_PER_PACKET) {
                ready_read_buf = active_write_buf;
                active_write_buf ^= 1; // Switch to the other buffer
                sample_idx = 0;
                xSemaphoreGive(batch_ready_sem);
            }
        }

        // Sleep until exact next 2 ms tick boundary
        vTaskDelayUntil(&xLastWakeTime, xFrequency);
    }
}

/* 
   micro_ros_task initialises the micro-ROS environment, creates the node and best-effort publisher,
   starts the 500 Hz ADC acquisition task, and publishes each completed batch immediately.
*/
void micro_ros_task(void * arg) {
    (void)arg;

    // Initialise the micro-ROS support structure with default options and allocator
    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;
    rcl_init_options_t init_options = rcl_get_zero_initialized_init_options();

    RCCHECK(rcl_init_options_init(&init_options, allocator));
    #ifdef CONFIG_MICRO_ROS_ESP_XRCE_DDS_MIDDLEWARE
        rmw_init_options_t* rmw_options = rcl_init_options_get_rmw_init_options(&init_options);
        // Static Agent IP and port configured via menuconfig
        RCCHECK(rmw_uros_options_set_udp_address(CONFIG_MICRO_ROS_AGENT_IP, CONFIG_MICRO_ROS_AGENT_PORT, rmw_options));
    #endif
    RCCHECK(rclc_support_init_with_options(&support, 0, NULL, &init_options, &allocator));

    // Create ROS node and Best-Effort publisher for high-rate MMG data streaming
    rcl_node_t node = rcl_get_zero_initialized_node();
    RCCHECK(rclc_node_init_default(&node, "mmg_top8ch_node", "", &support));
    RCCHECK(rclc_publisher_init_best_effort(
        &publisher,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32MultiArray),
        "mmg_top8ch_data"));

    // Allocate message payload for 10 frames x 8 channels = 80 int32 values
    std_msgs__msg__Int32MultiArray__init(&msg);
    msg.data.capacity = BATCH_LENGTH;
    msg.data.size = BATCH_LENGTH;
    msg.data.data = (int32_t *)malloc(sizeof(int32_t) * msg.data.capacity);
    configASSERT(msg.data.data != NULL);

    // Start the 500 Hz ADC acquisition task at higher priority on Core 1
    xTaskCreatePinnedToCore(
            adc_acquisition_task,
            "adc_500hz_task",
            4096,
            NULL,
            CONFIG_MICRO_ROS_APP_TASK_PRIO + 1,
            NULL,
            1);

    // Wait for each 10-sample batch and publish over UDP
    while (1) {
        if (xSemaphoreTake(batch_ready_sem, portMAX_DELAY) == pdTRUE) {
            memcpy(msg.data.data,
                   batch_buffers[ready_read_buf],
                   sizeof(int32_t) * BATCH_LENGTH);

            RCSOFTCHECK(rcl_publish(&publisher, &msg, NULL));
        }
    }

    // Cleanup resources when the task exits
    free(msg.data.data);
    RCCHECK(rcl_publisher_fini(&publisher, &node));
    RCCHECK(rcl_node_fini(&node));
    vTaskDelete(NULL);
}