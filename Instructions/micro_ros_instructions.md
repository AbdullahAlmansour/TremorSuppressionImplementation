
---

# ESP32 micro-ROS Workflow Guide

## 1. Connecting to a New Wi-Fi (Existing Workspace)

If you are using an existing workspace but have moved to a new network or your computer has been assigned a new local IP address, you do not need to rebuild the entire workspace.

1. **Find your new local IP address:**
```bash
ip route get 1.1.1.1 | awk '{print $7}'

```


2. **Update the firmware configuration:**
Run this from the root of your `microros_ws`, replacing `<NEW_IP>` with the output from the previous step, and `<APP_NAME>` with your current app (e.g., `int32_publisher`).
```bash
ros2 run micro_ros_setup configure_firmware.sh <APP_NAME> -t udp -i <NEW_IP> -p 8888

```


3. **Update the Wi-Fi credentials:**
Open the configuration menu:
```bash
ros2 run micro_ros_setup build_firmware.sh menuconfig

```


Navigate to **micro-ROS Transport Settings** -> **WiFi Configuration**. Enter the new SSID and Password, then save and exit.
4. **Rebuild and flash to the ESP32:**
```bash
ros2 run micro_ros_setup build_firmware.sh
ros2 run micro_ros_setup flash_firmware.sh

```



---

## 2. Creating a New Workspace (From Scratch)

If you need to initialise a completely fresh micro-ROS workspace, use this sequence to bypass the Python `setuptools` dependency errors.

1. **Create and initialise the workspace:**
```bash
mkdir -p ~/microros_ws/src
cd ~/microros_ws
source /opt/ros/jazzy/setup.bash
git clone -b jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup

# Update dependencies and build the setup tools
sudo apt update && rosdep update
rosdep install --from-path src --ignore-src -y
colcon build
source install/local_setup.bash

```


2. **Lock pip constraints and create the firmware:**
Force pip to use an older version of `setuptools` to prevent ESP-IDF installation crashes.
```bash
echo "setuptools<70.0.0" > /tmp/pip_constraints.txt
export PIP_CONSTRAINT=/tmp/pip_constraints.txt

ros2 run micro_ros_setup create_firmware_ws.sh freertos esp32

```


3. **Configure the base firmware:**
```bash
ros2 run micro_ros_setup configure_firmware.sh int32_publisher -t udp -i <HOST_IP> -p 8888

```


4. **Inject ROS 2 dependencies into the ESP-IDF virtual environment:**
```bash
source ~/.espressif/python_env/idf5.3_py*/bin/activate
pip install catkin_pkg empy lark pyyaml
deactivate

```


5. **Configure Wi-Fi, build, and flash:**
```bash
ros2 run micro_ros_setup build_firmware.sh menuconfig
ros2 run micro_ros_setup build_firmware.sh
ros2 run micro_ros_setup flash_firmware.sh

```



---

## 3. Creating a New Custom Project

The micro-ROS build system automatically detects new folders inside the `apps` directory.

1. **Create the app directory:**
Navigate to the apps folder and create a directory named after your new project.
```bash
cd ~/microros_ws/firmware/freertos_apps/apps
mkdir my_custom_app
cd my_custom_app

```


2. **Create the source file:**
Create a C file named `app.c`. This file must contain the `appMain` function, which serves as the entry point for FreeRTOS.
```bash
touch app.c

```


3. **Add the boilerplate code:**
Open `app.c` and add the basic micro-ROS structure:
```c
#include <rcl/rcl.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

void appMain(void * argument)
{
    // 1. Initialise memory allocator
    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;

    // 2. Initialise and connect to the micro-ROS agent
    rclc_support_init(&support, 0, NULL, &allocator);

    // 3. Create the node
    rcl_node_t node;
    rclc_node_init_default(&node, "my_custom_esp32_node", "", &support);

    // 4. Set up publishers, subscribers, or timers here...

    // 5. Execution loop
    while(1){
        // Keep the node alive and yield to FreeRTOS
        vTaskDelay(100 / portTICK_PERIOD_MS); 
    }
}

```


4. **Target the new app and compile:**
Return to your workspace root, configure the build system to target your new folder (`my_custom_app`), and build the firmware.
```bash
cd ~/microros_ws
source install/local_setup.bash

# Point the firmware to your new app
ros2 run micro_ros_setup configure_firmware.sh my_custom_app -t udp -i <HOST_IP> -p 8888

# Build and flash
ros2 run micro_ros_setup build_firmware.sh
ros2 run micro_ros_setup flash_firmware.sh

```