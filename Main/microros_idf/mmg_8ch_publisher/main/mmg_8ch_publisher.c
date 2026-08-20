// WiFi settings
#include "esp_wifi.h"

// Include standard headers
#include <string.h> 
#include <stdio.h>
#include <unistd.h> 
#include <stdlib.h> // Required for rand()

// Include ESP-IDF headers
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "esp_system.h"

// Include micro-ROS headers
#include <uros_network_interfaces.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <std_msgs/msg/int32_multi_array.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>

// If using (eXtremly Resource Constrained Environment) XRCE-DDS middleware, include the following header
#ifdef CONFIG_MICRO_ROS_ESP_XRCE_DDS_MIDDLEWARE
#include <rmw_microros/rmw_microros.h>
#endif

// Define macros for error checking: 
// checks if the return code of a function is RCL_RET_OK, if not, it prints the line number and the error code, then deletes the current task.
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Aborting.\n",__LINE__,(int)temp_rc);vTaskDelete(NULL);}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Continuing.\n",__LINE__,(int)temp_rc);}}

// Creating ROS publishers, and messages
rcl_publisher_t publisher;
std_msgs__msg__Int32MultiArray msg;
int32_t sensor_data[8] = {0, 0, 0, 0, 0, 0, 0, 0}; // Array to hold sensor data

// Defining a timer callback function
// This function is called when the timer expires. 
// It publishes a message and increments the value of msg.data.
void timer_callback(rcl_timer_t * timer, int64_t last_call_time)
{
    (void) last_call_time;
    if (timer != NULL) {
        for (int i = 0; i < 8; i++) {
            // Corrected: accessing the pointer inside the sequence struct
            msg.data.data[i] = sensor_data[i]; 
            
            // Add random number to sensor_data to simulate sensor readings for testing purposes
            sensor_data[i] += (rand() % 10) - 5; 
        }
        
        // Corrected: accessing the pointer for the print statement
        printf("Publishing: [%ld, %ld, %ld, %ld, %ld, %ld, %ld, %ld]\n", 
               msg.data.data[0], msg.data.data[1], msg.data.data[2], msg.data.data[3], 
               msg.data.data[4], msg.data.data[5], msg.data.data[6], msg.data.data[7]);
               
        // Publish the message
        RCSOFTCHECK(rcl_publish(&publisher, &msg, NULL)); 
    }
}

// Defining the micro-ROS task 
// This function initialises the micro-ROS environment, creates a node, publisher, timer
// and executor, and then enters a loop where it spins the executor to handle incoming messages and timer events.
void micro_ros_task(void * arg)
{
    // Initialise the micro-ROS allocator and support structure
    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;

    // Create init_options.
    rcl_init_options_t init_options = rcl_get_zero_initialized_init_options();
    RCCHECK(rcl_init_options_init(&init_options, allocator));

    // Set the domain ID (if needed)
#ifdef CONFIG_MICRO_ROS_ESP_XRCE_DDS_MIDDLEWARE
    rmw_init_options_t* rmw_options = rcl_init_options_get_rmw_init_options(&init_options);

    // Static Agent IP and port can be used instead of autodiscovery.
    RCCHECK(rmw_uros_options_set_udp_address(CONFIG_MICRO_ROS_AGENT_IP, CONFIG_MICRO_ROS_AGENT_PORT, rmw_options));
#endif

    // Setup support structure.
    RCCHECK(rclc_support_init_with_options(&support, 0, NULL, &init_options, &allocator));

    // Create node.
    rcl_node_t node = rcl_get_zero_initialized_node();
    RCCHECK(rclc_node_init_default(&node, "mmg_8ch_node", "", &support));

    // Create publisher.
    RCCHECK(rclc_publisher_init_default(
        &publisher,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32MultiArray),
        "mmg_8ch_publisher"));

    // Assign the static array to the message structure
    msg.data.capacity = 8;
    msg.data.size = 8;
    msg.data.data = sensor_data;

    // Create timer.
    rcl_timer_t timer = rcl_get_zero_initialized_timer();
    const unsigned int timer_timeout = 1000; // This parameter defines the timer period in milliseconds. 
    RCCHECK(rclc_timer_init_default2(
        &timer,
        &support,
        RCL_MS_TO_NS(timer_timeout),
        timer_callback,
        true));

    // Create executor.
    rclc_executor_t executor = rclc_executor_get_zero_initialized_executor();
    RCCHECK(rclc_executor_init(&executor, &support.context, 2, &allocator));
    unsigned int rcl_wait_timeout = 1000;   // in ms for the executor to wait for new data before timing out. 
    RCCHECK(rclc_executor_set_timeout(&executor, RCL_MS_TO_NS(rcl_wait_timeout)));

    // Add timer to executor.
    RCCHECK(rclc_executor_add_timer(&executor, &timer));

    // Spin forever.
    while(1){
        rclc_executor_spin_some(&executor, RCL_MS_TO_NS(100));
        usleep(100000); // Sleep for 100 milliseconds to avoid busy waiting.
    }

    // Free resources.
    RCCHECK(rcl_publisher_fini(&publisher, &node));
    RCCHECK(rcl_node_fini(&node));

    vTaskDelete(NULL);
}

void app_main(void)
{
#if defined(CONFIG_MICRO_ROS_ESP_NETIF_WLAN) || defined(CONFIG_MICRO_ROS_ESP_NETIF_ENET)
    ESP_ERROR_CHECK(uros_network_interface_initialize());
#endif

    esp_wifi_set_ps(WIFI_PS_NONE); // Disable Wi-Fi power save mode to improve performance

    // Pin micro-ROS task to APP_CPU to allow PRO_CPU to deal with Wi-Fi:
    xTaskCreate(micro_ros_task,
            "uros_task",
            CONFIG_MICRO_ROS_APP_STACK,
            NULL,
            CONFIG_MICRO_ROS_APP_TASK_PRIO,
            NULL);
}