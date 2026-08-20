// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from interfaces:msg/ForceAngle.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/force_angle.hpp"


#ifndef INTERFACES__MSG__DETAIL__FORCE_ANGLE__STRUCT_HPP_
#define INTERFACES__MSG__DETAIL__FORCE_ANGLE__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__interfaces__msg__ForceAngle __attribute__((deprecated))
#else
# define DEPRECATED__interfaces__msg__ForceAngle __declspec(deprecated)
#endif

namespace interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ForceAngle_
{
  using Type = ForceAngle_<ContainerAllocator>;

  explicit ForceAngle_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->force = 0.0f;
      this->angle = 0.0f;
    }
  }

  explicit ForceAngle_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->force = 0.0f;
      this->angle = 0.0f;
    }
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _force_type =
    float;
  _force_type force;
  using _angle_type =
    float;
  _angle_type angle;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__force(
    const float & _arg)
  {
    this->force = _arg;
    return *this;
  }
  Type & set__angle(
    const float & _arg)
  {
    this->angle = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    interfaces::msg::ForceAngle_<ContainerAllocator> *;
  using ConstRawPtr =
    const interfaces::msg::ForceAngle_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<interfaces::msg::ForceAngle_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<interfaces::msg::ForceAngle_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      interfaces::msg::ForceAngle_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<interfaces::msg::ForceAngle_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      interfaces::msg::ForceAngle_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<interfaces::msg::ForceAngle_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<interfaces::msg::ForceAngle_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<interfaces::msg::ForceAngle_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__interfaces__msg__ForceAngle
    std::shared_ptr<interfaces::msg::ForceAngle_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__interfaces__msg__ForceAngle
    std::shared_ptr<interfaces::msg::ForceAngle_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ForceAngle_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->force != other.force) {
      return false;
    }
    if (this->angle != other.angle) {
      return false;
    }
    return true;
  }
  bool operator!=(const ForceAngle_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ForceAngle_

// alias to use template instance with default allocator
using ForceAngle =
  interfaces::msg::ForceAngle_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace interfaces

#endif  // INTERFACES__MSG__DETAIL__FORCE_ANGLE__STRUCT_HPP_
