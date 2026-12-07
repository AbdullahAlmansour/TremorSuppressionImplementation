idf_component_register(
    SRCS "ros_subscriber.c"
    INCLUDE_DIRS "include"
    PRIV_REQUIRES micro_ros_espidf_component ems_manipulator
)