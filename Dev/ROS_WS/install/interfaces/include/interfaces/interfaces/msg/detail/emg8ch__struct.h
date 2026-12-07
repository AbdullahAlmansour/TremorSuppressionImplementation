// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from interfaces:msg/Emg8ch.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/emg8ch.h"


#ifndef INTERFACES__MSG__DETAIL__EMG8CH__STRUCT_H_
#define INTERFACES__MSG__DETAIL__EMG8CH__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.h"

/// Struct defined in msg/Emg8ch in the package interfaces.
typedef struct interfaces__msg__Emg8ch
{
  /// Sensor's original timestamp (Source)
  std_msgs__msg__Header header;
  double emg_channels[8];
} interfaces__msg__Emg8ch;

// Struct for a sequence of interfaces__msg__Emg8ch.
typedef struct interfaces__msg__Emg8ch__Sequence
{
  interfaces__msg__Emg8ch * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} interfaces__msg__Emg8ch__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // INTERFACES__MSG__DETAIL__EMG8CH__STRUCT_H_
