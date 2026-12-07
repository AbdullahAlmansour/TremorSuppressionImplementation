idf_component_register(
    SRCS "main.c"
    INCLUDE_DIRS "."
    PRIV_REQUIRES nvs_flash ros_subscriber ems_manipulator esp_adc wifi_config
)