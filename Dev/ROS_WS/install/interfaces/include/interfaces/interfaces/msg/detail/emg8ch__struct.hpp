// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from interfaces:msg/Emg8ch.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/emg8ch.hpp"


#ifndef INTERFACES__MSG__DETAIL__EMG8CH__STRUCT_HPP_
#define INTERFACES__MSG__DETAIL__EMG8CH__STRUCT_HPP_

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
# define DEPRECATED__interfaces__msg__Emg8ch __attribute__((deprecated))
#else
# define DEPRECATED__interfaces__msg__Emg8ch __declspec(deprecated)
#endif

namespace interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct Emg8ch_
{
  using Type = Emg8ch_<ContainerAllocator>;

  explicit Emg8ch_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      std::fill<typename std::array<double, 8>::iterator, double>(this->emg_channels.begin(), this->emg_channels.end(), 0.0);
    }
  }

  explicit Emg8ch_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init),
    emg_channels(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      std::fill<typename std::array<double, 8>::iterator, double>(this->emg_channels.begin(), this->emg_channels.end(), 0.0);
    }
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _emg_channels_type =
    std::array<double, 8>;
  _emg_channels_type emg_channels;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__emg_channels(
    const std::array<double, 8> & _arg)
  {
    this->emg_channels = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    interfaces::msg::Emg8ch_<ContainerAllocator> *;
  using ConstRawPtr =
    const interfaces::msg::Emg8ch_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<interfaces::msg::Emg8ch_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<interfaces::msg::Emg8ch_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      interfaces::msg::Emg8ch_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<interfaces::msg::Emg8ch_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      interfaces::msg::Emg8ch_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<interfaces::msg::Emg8ch_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<interfaces::msg::Emg8ch_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<interfaces::msg::Emg8ch_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__interfaces__msg__Emg8ch
    std::shared_ptr<interfaces::msg::Emg8ch_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__interfaces__msg__Emg8ch
    std::shared_ptr<interfaces::msg::Emg8ch_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const Emg8ch_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->emg_channels != other.emg_channels) {
      return false;
    }
    return true;
  }
  bool operator!=(const Emg8ch_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct Emg8ch_

// alias to use template instance with default allocator
using Emg8ch =
  interfaces::msg::Emg8ch_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace interfaces

#endif  // INTERFACES__MSG__DETAIL__EMG8CH__STRUCT_HPP_
