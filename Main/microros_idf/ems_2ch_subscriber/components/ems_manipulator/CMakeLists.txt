idf_component_register(SRCS "ems_manipulator.c"
                INCLUDE_DIRS "include"
                PRIV_REQUIRES esp_driver_dac esp_driver_gpio
            )