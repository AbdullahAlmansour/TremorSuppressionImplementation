/* Mechanomyography (MMG) 8-channel publisher using micro-ROS on ESP32
   This code is designed to run on an ESP32 microcontroller and publish 8-channel mechanomyography (MMG) data using the micro-ROS framework. 
   It initializes a micro-ROS node, creates a publisher for the MMG data, and sets up a timer to periodically publish the data.
   Author: Abdullah Almansour
   Date: 2026-08-15
*/
////////////////////////////////////////////////////////////////////////////////////////
// Including requird headers, libraries, and defining macros
// Standard headers
#include <string.h> 
#include <stdio.h>
#include <unistd.h> 
#include <stdlib.h> // Required for rand()
// ESP-IDF headers
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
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
    #include <rmw_microros/rmw_microros.h> // This is true, and hence included
#endif
// WiFi header
#include "esp_wifi.h"
// Components libraries
#include "ads1256.h" // Include the header for the ADS1256 library

// Defining macros for error checking: 
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Aborting.\n",__LINE__,(int)temp_rc);vTaskDelete(NULL);}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Continuing.\n",__LINE__,(int)temp_rc);}}

////////////////////////////////////////////////////////////////////////////////////////
// Defining global variables
// ROS2 Publisher and message structures
rcl_publisher_t publisher;
std_msgs__msg__Int32MultiArray msg;

// Data variables
int32_t raw[ADS1256_NUM_CHANNELS];

////////////////////////////////////////////////////////////////////////////////////////
// Function declarations
void timer_callback(rcl_timer_t * timer, int64_t last_call_time);
void micro_ros_task(void * arg);

////////////////////////////////////////////////////////////////////////////////////////
// Main application
void app_main(void) {
    #if defined(CONFIG_MICRO_ROS_ESP_NETIF_WLAN) || defined(CONFIG_MICRO_ROS_ESP_NETIF_ENET)
        ESP_ERROR_CHECK(uros_network_interface_initialize()); // Initialize the network interface for micro-ROS communication
    #endif
    // esp_wifi_set_ps(WIFI_PS_NONE); // Disable Wi-Fi power save mode to improve performance
    
    // Initialise ADS1256
    ESP_ERROR_CHECK(ads1256_init());

    // Pin micro-ROS task to APP_CPU to allow PRO_CPU to deal with Wi-Fi:
    xTaskCreate(micro_ros_task,
            "uros_task",
            CONFIG_MICRO_ROS_APP_STACK,
            NULL,
            CONFIG_MICRO_ROS_APP_TASK_PRIO,
            NULL);
}

////////////////////////////////////////////////////////////////////////////////////////
// Function definitions

/*
   Timer callback function that is called periodically based on the timer configuration.
   It updates the sensor data and publishes it to the ROS topic.
*/
void timer_callback(rcl_timer_t *timer, int64_t last_call_time)
{
    (void)last_call_time;

    if (timer == NULL) {
        return;
    }

    if (ads1256_read_all(raw) != ESP_OK) {
        return;
    }

    memcpy(msg.data.data, raw, sizeof(raw));

    RCSOFTCHECK(
        rcl_publish(&publisher, &msg, NULL)
    );
}

/* 
   micro_ros_task is the main task that initializes the micro-ROS environment, creates a node, publisher, timer, and executor.
   It runs an infinite loop to spin the executor and handle incoming events.
*/
void micro_ros_task(void * arg) {
    // Initialise the micro-ROS support structure with default options and allocator.
    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;
    rcl_init_options_t init_options = rcl_get_zero_initialized_init_options();
    RCCHECK(rcl_init_options_init(&init_options, allocator));
    #ifdef CONFIG_MICRO_ROS_ESP_XRCE_DDS_MIDDLEWARE
        rmw_init_options_t* rmw_options = rcl_init_options_get_rmw_init_options(&init_options);

        // Static Agent IP and port can be used instead of autodiscovery.
        RCCHECK(rmw_uros_options_set_udp_address(CONFIG_MICRO_ROS_AGENT_IP, CONFIG_MICRO_ROS_AGENT_PORT, rmw_options));
    #endif
    RCCHECK(rclc_support_init_with_options(&support, 0, NULL, &init_options, &allocator));

    // Create ROS node and publisher for the MMG data, and define the message structure.
    rcl_node_t node = rcl_get_zero_initialized_node();
    RCCHECK(rclc_node_init_default(&node, "mmg_top8ch_node", "", &support));
    RCCHECK(rclc_publisher_init_default(
        &publisher,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32MultiArray),
        "mmg_top8ch_data"));
    msg.data.capacity = 8;
    msg.data.size = 8;
    msg.data.data = (int32_t *)malloc(sizeof(int32_t) * msg.data.capacity);
    
    // Create a time and executor to handle the timer and publisher callbacks
    // Timer definition
    const unsigned int timer_timeout = 1000; // Timer period in milliseconds
    rcl_timer_t timer = rcl_get_zero_initialized_timer();
    RCCHECK(rclc_timer_init_default2(
        &timer,
        &support,
        RCL_MS_TO_NS(timer_timeout),
        timer_callback,
        true));

    // Executor definition
    unsigned int rcl_wait_timeout = 1000;   // in ms for the executor to wait for new data before timing out.
    rclc_executor_t executor = rclc_executor_get_zero_initialized_executor();
    RCCHECK(rclc_executor_init(&executor, &support.context, 2, &allocator));
    RCCHECK(rclc_executor_set_timeout(&executor, RCL_MS_TO_NS(rcl_wait_timeout)));

    // Adding timer to executor.
    RCCHECK(rclc_executor_add_timer(&executor, &timer));

    // Spin executor
    while(1){
        rclc_executor_spin_some(&executor, RCL_MS_TO_NS(100));
        usleep(100000); // Sleep for 100 milliseconds to avoid busy waiting.
    }

    // When the task is deleted, clean up resources and finalize the node and publisher.
    RCCHECK(rcl_publisher_fini(&publisher, &node));
    RCCHECK(rcl_node_fini(&node));
    vTaskDelete(NULL);
}