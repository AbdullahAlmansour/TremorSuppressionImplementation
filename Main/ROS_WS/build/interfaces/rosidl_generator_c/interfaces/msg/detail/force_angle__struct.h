// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from interfaces:msg/ForceAngle.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/force_angle.h"


#ifndef INTERFACES__MSG__DETAIL__FORCE_ANGLE__STRUCT_H_
#define INTERFACES__MSG__DETAIL__FORCE_ANGLE__STRUCT_H_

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

/// Struct defined in msg/ForceAngle in the package interfaces.
typedef struct interfaces__msg__ForceAngle
{
  std_msgs__msg__Header header;
  float force;
  float angle;
} interfaces__msg__ForceAngle;

// Struct for a sequence of interfaces__msg__ForceAngle.
typedef struct interfaces__msg__ForceAngle__Sequence
{
  interfaces__msg__ForceAngle * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} interfaces__msg__ForceAngle__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // INTERFACES__MSG__DETAIL__FORCE_ANGLE__STRUCT_H_
