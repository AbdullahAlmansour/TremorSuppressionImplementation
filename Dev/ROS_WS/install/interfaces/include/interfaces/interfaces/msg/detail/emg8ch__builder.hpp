// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from interfaces:msg/Emg8ch.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/emg8ch.hpp"


#ifndef INTERFACES__MSG__DETAIL__EMG8CH__BUILDER_HPP_
#define INTERFACES__MSG__DETAIL__EMG8CH__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "interfaces/msg/detail/emg8ch__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace interfaces
{

namespace msg
{

namespace builder
{

class Init_Emg8ch_emg_channels
{
public:
  explicit Init_Emg8ch_emg_channels(::interfaces::msg::Emg8ch & msg)
  : msg_(msg)
  {}
  ::interfaces::msg::Emg8ch emg_channels(::interfaces::msg::Emg8ch::_emg_channels_type arg)
  {
    msg_.emg_channels = std::move(arg);
    return std::move(msg_);
  }

private:
  ::interfaces::msg::Emg8ch msg_;
};

class Init_Emg8ch_header
{
public:
  Init_Emg8ch_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_Emg8ch_emg_channels header(::interfaces::msg::Emg8ch::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_Emg8ch_emg_channels(msg_);
  }

private:
  ::interfaces::msg::Emg8ch msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::interfaces::msg::Emg8ch>()
{
  return interfaces::msg::builder::Init_Emg8ch_header();
}

}  // namespace interfaces

#endif  // INTERFACES__MSG__DETAIL__EMG8CH__BUILDER_HPP_
