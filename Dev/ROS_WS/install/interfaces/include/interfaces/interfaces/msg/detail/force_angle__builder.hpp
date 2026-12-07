// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from interfaces:msg/ForceAngle.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/force_angle.hpp"


#ifndef INTERFACES__MSG__DETAIL__FORCE_ANGLE__BUILDER_HPP_
#define INTERFACES__MSG__DETAIL__FORCE_ANGLE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "interfaces/msg/detail/force_angle__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace interfaces
{

namespace msg
{

namespace builder
{

class Init_ForceAngle_angle
{
public:
  explicit Init_ForceAngle_angle(::interfaces::msg::ForceAngle & msg)
  : msg_(msg)
  {}
  ::interfaces::msg::ForceAngle angle(::interfaces::msg::ForceAngle::_angle_type arg)
  {
    msg_.angle = std::move(arg);
    return std::move(msg_);
  }

private:
  ::interfaces::msg::ForceAngle msg_;
};

class Init_ForceAngle_force
{
public:
  explicit Init_ForceAngle_force(::interfaces::msg::ForceAngle & msg)
  : msg_(msg)
  {}
  Init_ForceAngle_angle force(::interfaces::msg::ForceAngle::_force_type arg)
  {
    msg_.force = std::move(arg);
    return Init_ForceAngle_angle(msg_);
  }

private:
  ::interfaces::msg::ForceAngle msg_;
};

class Init_ForceAngle_header
{
public:
  Init_ForceAngle_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ForceAngle_force header(::interfaces::msg::ForceAngle::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_ForceAngle_force(msg_);
  }

private:
  ::interfaces::msg::ForceAngle msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::interfaces::msg::ForceAngle>()
{
  return interfaces::msg::builder::Init_ForceAngle_header();
}

}  // namespace interfaces

#endif  // INTERFACES__MSG__DETAIL__FORCE_ANGLE__BUILDER_HPP_
