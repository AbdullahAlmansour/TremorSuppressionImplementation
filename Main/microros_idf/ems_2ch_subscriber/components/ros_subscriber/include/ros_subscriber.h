#pragma once

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

void dac_init(void);
void micro_ros_init(void);
void ros_spin_some(uint64_t timeout_ms);
void ros_publish_adc(uint16_t adc_val);

#ifdef __cplusplus
}
#endif