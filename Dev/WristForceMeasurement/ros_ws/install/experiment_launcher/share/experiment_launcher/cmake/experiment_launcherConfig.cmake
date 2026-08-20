# generated from ament/cmake/core/templates/nameConfig.cmake.in

# prevent multiple inclusion
if(_experiment_launcher_CONFIG_INCLUDED)
  # ensure to keep the found flag the same
  if(NOT DEFINED experiment_launcher_FOUND)
    # explicitly set it to FALSE, otherwise CMake will set it to TRUE
    set(experiment_launcher_FOUND FALSE)
  elseif(NOT experiment_launcher_FOUND)
    # use separate condition to avoid uninitialized variable warning
    set(experiment_launcher_FOUND FALSE)
  endif()
  return()
endif()
set(_experiment_launcher_CONFIG_INCLUDED TRUE)

# output package information
if(NOT experiment_launcher_FIND_QUIETLY)
  message(STATUS "Found experiment_launcher: 0.0.0 (${experiment_launcher_DIR})")
endif()

# warn when using a deprecated package
if(NOT "" STREQUAL "")
  set(_msg "Package 'experiment_launcher' is deprecated")
  # append custom deprecation text if available
  if(NOT "" STREQUAL "TRUE")
    set(_msg "${_msg} ()")
  endif()
  # optionally quiet the deprecation message
  if(NOT ${experiment_launcher_DEPRECATED_QUIET})
    message(DEPRECATION "${_msg}")
  endif()
endif()

# flag package as ament-based to distinguish it after being find_package()-ed
set(experiment_launcher_FOUND_AMENT_PACKAGE TRUE)

# include all config extra files
set(_extras "")
foreach(_extra ${_extras})
  include("${experiment_launcher_DIR}/${_extra}")
endforeach()
