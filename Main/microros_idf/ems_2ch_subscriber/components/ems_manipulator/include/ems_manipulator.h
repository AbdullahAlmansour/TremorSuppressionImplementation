#ifndef EMS_MANIPULATOR_H
#define EMS_MANIPULATOR_H

#include <stdint.h>
#include <stdbool.h>

void dac_init(void);
void set_dac_output(uint8_t channel, uint8_t value);
void relay_init(void);
void set_relay_state(uint8_t channel, bool state);

#endif // EMS_MANIPULATOR_H