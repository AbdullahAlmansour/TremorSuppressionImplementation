// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from interfaces:msg/Mmg8ch.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "interfaces/msg/mmg8ch.hpp"


#ifndef INTERFACES__MSG__DETAIL__MMG8CH__BUILDER_HPP_
#define INTERFACES__MSG__DETAIL__MMG8CH__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "interfaces/msg/detail/mmg8ch__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace interfaces
{

namespace msg
{

namespace builder
{

class Init_Mmg8ch_mmg_channels
{
public:
  explicit Init_Mmg8ch_mmg_channels(::interfaces::msg::Mmg8ch & msg)
  : msg_(msg)
  {}
  ::interfaces::msg::Mmg8ch mmg_channels(::interfaces::msg::Mmg8ch::_mmg_channels_type arg)
  {
    msg_.mmg_channels = std::move(arg);
    return std::move(msg_);
  }

private:
  ::interfaces::msg::Mmg8ch msg_;
};

class Init_Mmg8ch_header
{
public:
  Init_Mmg8ch_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_Mmg8ch_mmg_channels header(::interfaces::msg::Mmg8ch::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_Mmg8ch_mmg_channels(msg_);
  }

private:
  ::interfaces::msg::Mmg8ch msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::interfaces::msg::Mmg8ch>()
{
  return interfaces::msg::builder::Init_Mmg8ch_header();
}

}  // namespace interfaces

#endif  // INTERFACES__MSG__DETAIL__MMG8CH__BUILDER_HPP_
