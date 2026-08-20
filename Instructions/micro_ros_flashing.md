# 🚀 micro-ROS on ESP32 (FreeRTOS): Complete Command Reference

This guide outlines the complete, end-to-end process for building, flashing, and running micro-ROS on an ESP32. It includes the necessary environment patches to ensure compatibility between ROS 2 (Jazzy) and the ESP-IDF (v5.3) toolchains.

---

## 1. Initialise the Workspace

These commands set up the base micro-ROS directory and download the required compilation tools.

```bash
# 1. Create a workspace directory and navigate into it
mkdir -p ~/microros_ws/src
cd ~/microros_ws

# 2. Source the ROS 2 environment
source /opt/ros/jazzy/setup.bash

# 3. Clone the micro-ROS setup repository (ensure the branch matches your ROS distro)
git clone -b jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup

# 4. Update system packages and install ROS dependencies
sudo apt update && rosdep update
rosdep install --from-path src --ignore-src -y

# 5. Build the setup tools and source the local installation
colcon build
source install/local_setup.bash

```

### The Firmware Creation Step (With Dependency Patch)

Because the ESP-IDF installer internally downloads the latest Python packages, modern versions of `setuptools` (v70+) cause the setup to crash due to a deprecated `pkg_resources` module. We force pip to use an older version to bypass this.

```bash
# 1. Force pip to restrict the setuptools version for all subsequent commands
echo "setuptools<70.0.0" > /tmp/pip_constraints.txt
export PIP_CONSTRAINT=/tmp/pip_constraints.txt

# 2. Download the FreeRTOS and ESP-IDF toolchains for the ESP32 platform
ros2 run micro_ros_setup create_firmware_ws.sh freertos esp32

```

---

## 2. Configure the Firmware

Before compiling, the firmware must be configured to point to a specific application and told how to communicate with the host computer.

```bash
# 1. Find your host computer's active local IP address
ip route get 1.1.1.1 | awk '{print $7}'

# 2. Configure the firmware parameters
# Syntax: configure_firmware.sh [APP_NAME] -t [TRANSPORT] -i [AGENT_IP] -p [PORT]
ros2 run micro_ros_setup configure_firmware.sh int32_publisher -t udp -i <YOUR_LOCAL_IP> -p 8888

```

* **`[APP_NAME]`**: The name of the folder in `firmware/freertos_apps/apps` you want to compile.
* **`-t udp`**: Sets the transport protocol to UDP over Wi-Fi.
* **`-i <YOUR_LOCAL_IP>`**: The IP address of the machine that will run the micro-ROS agent.
* **`-p 8888`**: The UDP port used for communication.

---

## 3. Patch the ESP-IDF Environment

ESP-IDF isolates its compilation tools inside its own Python virtual environment. This environment requires ROS 2 build tools (`catkin_pkg`, `empy`, etc.) to process `.msg` and `.srv` files into C headers.

```bash
# 1. Activate the ESP-IDF virtual environment (path varies slightly by Python version)
source ~/.espressif/python_env/idf5.3_py*/bin/activate

# 2. Install the necessary ROS 2 build dependencies alongside the pinned setuptools
pip install catkin_pkg empy lark pyyaml "setuptools<70.0.0"

# 3. Exit the virtual environment
deactivate

```

---

## 4. Set Network Credentials, Build, and Flash

With the environment patched, you can compile the C code into a `.bin` file and upload it to the microcontroller.

```bash
# 1. Open the ESP-IDF menuconfig interface
ros2 run micro_ros_setup build_firmware.sh menuconfig

```

> **Action:** Navigate to **micro-ROS Transport Settings** -> **WiFi Configuration**. Enter your Wi-Fi SSID and Password. Press `S` to save and `Q` to quit.

```bash
# 2. Compile the firmware into a binary file
ros2 run micro_ros_setup build_firmware.sh

# 3. Upload the compiled binary to the ESP32 via USB
ros2 run micro_ros_setup flash_firmware.sh

```

> **Note:** If the flash command fails to connect, you may need to hold the **BOOT** button on the ESP32 board while the terminal displays `Connecting...`

---

## 5. Build and Run the micro-ROS Agent

The micro-ROS agent runs on your computer. It listens to the UDP packets from the ESP32 and bridges them into the standard ROS 2 network.

```bash
# 1. Download the agent packages into your workspace
ros2 run micro_ros_setup create_agent_ws.sh

# 2. Build the agent packages
ros2 run micro_ros_setup build_agent.sh

# 3. Source the updated workspace to make the agent executable available
source install/local_setup.bash

# 4. Start the agent (listening on the port configured in Step 2)
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888

```

To verify the connection, open a **new terminal**, source ROS 2, and list the active topics:

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic list
ros2 topic echo /freertos_int32_publisher

```

---

## 6. Maintenance & Troubleshooting Commands

If a build fails or you need to switch networks, use these commands to clean the environment and reconfigure without starting from scratch.

### Clear CMake Caches (Fixes "Missing Separator" or Build Crashes)

When environment variables change or a build is interrupted, CMake can generate corrupted `.make` files. Clear the build caches to force a clean generation:

```bash
cd ~/microros_ws
rm -rf firmware/freertos_apps/microros_esp32_extensions/build
rm -rf firmware/mcu_ws/build
rm -rf firmware/mcu_ws/install
rm -rf firmware/mcu_ws/log

# Always re-run configuration after clearing caches
ros2 run micro_ros_setup configure_firmware.sh <APP_NAME> -t udp -i <HOST_IP> -p 8888

```

### Change Wi-Fi Network or Host IP

If your computer gets a new IP address or you move to a new Wi-Fi network:

```bash
# 1. Update the IP address in the firmware configuration
ros2 run micro_ros_setup configure_firmware.sh <APP_NAME> -t udp -i <NEW_HOST_IP> -p 8888

# 2. (Optional) Update the Wi-Fi SSID and Password if the network changed
ros2 run micro_ros_setup build_firmware.sh menuconfig

# 3. Rebuild and flash
ros2 run micro_ros_setup build_firmware.sh
ros2 run micro_ros_setup flash_firmware.sh

```