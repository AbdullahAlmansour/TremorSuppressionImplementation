#define __STDC_WANT_LIB_EXT1__ 0

#include <stdint.h>
#include <stdlib.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include <rcl/rcl.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <rmw_microros/rmw_microros.h>
#include <std_msgs/msg/u_int8_multi_array.h>
#include <std_msgs/msg/u_int16.h>

#include "ros_subscriber.h"
#include "ems_manipulator.h"

static rcl_allocator_t allocator;
static rclc_support_t support;
static rcl_node_t node;

static rcl_subscription_t subscriber;
static std_msgs__msg__UInt8MultiArray sub_msg;

static rcl_publisher_t publisher;
static std_msgs__msg__UInt16 pub_msg;

static rclc_executor_t executor;

static void callback(const void *msgin);

void micro_ros_init(void) {
    allocator = rcl_get_default_allocator();

    rcl_init_options_t init_options = rcl_get_zero_initialized_init_options();
    rcl_ret_t rc = rcl_init_options_init(&init_options, allocator);
    if (rc != RCL_RET_OK) {
        return;
    }

    rmw_init_options_t *rmw_options = rcl_init_options_get_rmw_init_options(&init_options);
    rmw_uros_options_set_udp_address(CONFIG_MICRO_ROS_AGENT_IP, CONFIG_MICRO_ROS_AGENT_PORT, rmw_options);

    while (rmw_uros_ping_agent_options(500, 1, rmw_options) != RMW_RET_OK) {
        vTaskDelay(pdMS_TO_TICKS(500));
    }

    rc = rclc_support_init_with_options(&support, 0, NULL, &init_options, &allocator);
    if (rc != RCL_RET_OK) {
        return;
    }

    rclc_node_init_default(&node, "ems_subscriber", "", &support);

    rclc_subscription_init_best_effort(
        &subscriber,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, UInt8MultiArray),
        "ems_channels"
    );

    std_msgs__msg__UInt8MultiArray__init(&sub_msg);

    sub_msg.data.capacity = 8;
    sub_msg.data.size = 0;
    sub_msg.data.data = (uint8_t *)malloc(sub_msg.data.capacity * sizeof(uint8_t));

    sub_msg.layout.dim.capacity = 4;
    sub_msg.layout.dim.size = 0;
    sub_msg.layout.dim.data = (std_msgs__msg__MultiArrayDimension *)calloc(
        sub_msg.layout.dim.capacity, sizeof(std_msgs__msg__MultiArrayDimension));

    rclc_publisher_init_best_effort(
        &publisher,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, UInt16),
        "ADC_val"
    );
    pub_msg.data = 0;

    rclc_executor_init(&executor, &support.context, 1, &allocator);
    rclc_executor_add_subscription(&executor, &subscriber, &sub_msg, &callback, ON_NEW_DATA);
}

static void callback(const void *msgin) {
    const std_msgs__msg__UInt8MultiArray *m = (const std_msgs__msg__UInt8MultiArray *)msgin;
    if (m == NULL || m->data.size < 2) {
        return;
    }

    if (m->data.data[0] > 0) {
        set_dac_output(0, m->data.data[0]);
        set_relay_state(0, true);
    } else {
        set_dac_output(0, 0);
        set_relay_state(0, false);
    }

    if (m->data.data[1] > 0) {
        set_dac_output(1, m->data.data[1]);
        set_relay_state(1, true);
    } else {
        set_dac_output(1, 0);
        set_relay_state(1, false);
    }
}

void ros_spin_some(uint64_t timeout_ms) {
    rclc_executor_spin_some(&executor, RCL_MS_TO_NS(timeout_ms));
}

void ros_publish_adc(uint16_t adc_val) {
    pub_msg.data = adc_val;
    rcl_ret_t rc = rcl_publish(&publisher, &pub_msg, NULL);
    (void)rc;
}