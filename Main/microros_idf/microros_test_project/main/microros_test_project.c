#include <string.h>
#include <stdio.h>
#include <unistd.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_random.h" // Hardware random number generator

#include <uros_network_interfaces.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <std_msgs/msg/int32.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>

// Macros to check for errors and avoid cluttered code
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Aborting.\n",__LINE__,(int)temp_rc);vTaskDelete(NULL);}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){printf("Failed status on line %d: %d. Continuing.\n",__LINE__,(int)temp_rc);}}

// Global variables for the micro-ROS entities
rcl_publisher_t publisher;
rcl_subscription_t subscriber;
std_msgs__msg__Int32 pub_msg;
std_msgs__msg__Int32 sub_msg;

// Callback triggered when a new message arrives on the subscribed topic
void subscription_callback(const void * msgin)
{
    // Cast the incoming message to the correct type
    const std_msgs__msg__Int32 * msg = (const std_msgs__msg__Int32 *)msgin;
    printf("Received variable from subscriber: %ld\n", (long) msg->data);
}

// Callback triggered by the timer to handle publishing
void timer_callback(rcl_timer_t * timer, int64_t last_call_time)
{
    (void) last_call_time;
    if (timer != NULL) {
        // Generate a random 32-bit integer
        pub_msg.data = (int32_t) esp_random();
        printf("Publishing random value: %ld\n", (long) pub_msg.data);
        
        // Publish the message to the network
        RCSOFTCHECK(rcl_publish(&publisher, &pub_msg, NULL));
    }
}

void microros_task(void * arg)
{
    // Initialise the network interface if Wi-Fi or Ethernet is configured via menuconfig
#if defined(CONFIG_MICRO_ROS_ESP_NETIF_WLAN) || defined(CONFIG_MICRO_ROS_ESP_NETIF_ENET)
    ESP_ERROR_CHECK(uros_network_interface_initialize());
#endif

    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;

    // 1. Initialise micro-ROS support structure
    RCCHECK(rclc_support_init(&support, 0, NULL, &allocator));

    // 2. Initialise the ROS 2 node
    rcl_node_t node;
    RCCHECK(rclc_node_init_default(&node, "esp32_pub_sub_node", "", &support));

    // 3. Initialise the publisher
    RCCHECK(rclc_publisher_init_default(
        &publisher,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
        "random_number"));

    // 4. Initialise the subscriber
    RCCHECK(rclc_subscription_init_default(
        &subscriber,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
        "input_variable"));

    // 5. Initialise a timer that fires every 1000 milliseconds
    rcl_timer_t timer;
    const unsigned int timer_timeout = 1000;
    RCCHECK(rclc_timer_init_default2(
        &timer,
        &support,
        RCL_MS_TO_NS(timer_timeout),
        timer_callback,
    true)); // Autostart the timer

    // 6. Initialise the executor
    // The executor needs '2' handles: one for the timer, one for the subscriber
    rclc_executor_t executor;
    RCCHECK(rclc_executor_init(&executor, &support.context, 2, &allocator));
    
    // Add the timer and subscriber to the executor
    RCCHECK(rclc_executor_add_timer(&executor, &timer));
    RCCHECK(rclc_executor_add_subscription(
        &executor, 
        &subscriber, 
        &sub_msg, 
        &subscription_callback, 
        ON_NEW_DATA));

    // 7. Spin the executor indefinitely to process callbacks
    while (1) {
        rclc_executor_spin_some(&executor, RCL_MS_TO_NS(100));
        
        // Brief delay to yield to the FreeRTOS watchdog timer
        vTaskDelay(10 / portTICK_PERIOD_MS); 
    }

    // Clean up (unreachable in this infinite loop, but good practice)
    RCCHECK(rcl_subscription_fini(&subscriber, &node));
    RCCHECK(rcl_publisher_fini(&publisher, &node));
    RCCHECK(rcl_timer_fini(&timer));
    RCCHECK(rcl_node_fini(&node));
}

void app_main(void)
{
    printf("Initialising micro-ROS task...\n");
    
    // Create the FreeRTOS task and pin it to handle micro-ROS operations
    // xTaskCreate(microros_task, 
    //             "microros_task", 
    //             CONFIG_MICROROS_APP_STACK, // Size defined in menuconfig (typically 8192)
    //             NULL, 
    //             5, 
    //             NULL);
    xTaskCreate(microros_task, 
                "microros_task", 
                8192, 
                NULL, 
                5, 
                NULL);
}