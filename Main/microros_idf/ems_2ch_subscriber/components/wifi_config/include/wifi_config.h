#pragma once

#ifdef __cplusplus
extern "C" {
#endif

void wifi_init_sta(void);
void wait_for_wifi_connection(void);

#ifdef __cplusplus
}
#endif