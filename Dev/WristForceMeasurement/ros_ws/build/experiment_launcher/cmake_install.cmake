# Install script for directory: /Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/src/experiment_launcher

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/install/experiment_launcher")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set path to fallback-tool for dependency-resolution.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/Library/Developer/CommandLineTools/usr/bin/objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher/" TYPE DIRECTORY FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/src/experiment_launcher/launch")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/package_run_dependencies" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_index/share/ament_index/resource_index/package_run_dependencies/experiment_launcher")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/parent_prefix_path" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_index/share/ament_index/resource_index/parent_prefix_path/experiment_launcher")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher/environment" TYPE FILE FILES "/Users/abdullah/micromamba/envs/ros_humble/share/ament_cmake_core/cmake/environment_hooks/environment/ament_prefix_path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher/environment" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/ament_prefix_path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher/environment" TYPE FILE FILES "/Users/abdullah/micromamba/envs/ros_humble/share/ament_cmake_core/cmake/environment_hooks/environment/path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher/environment" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/local_setup.bash")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/local_setup.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/local_setup.zsh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/local_setup.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_environment_hooks/package.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/packages" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_index/share/ament_index/resource_index/packages/experiment_launcher")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher/cmake" TYPE FILE FILES
    "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_core/experiment_launcherConfig.cmake"
    "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/ament_cmake_core/experiment_launcherConfig-version.cmake"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/experiment_launcher" TYPE FILE FILES "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/src/experiment_launcher/package.xml")
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
if(CMAKE_INSTALL_COMPONENT)
  if(CMAKE_INSTALL_COMPONENT MATCHES "^[a-zA-Z0-9_.+-]+$")
    set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INSTALL_COMPONENT}.txt")
  else()
    string(MD5 CMAKE_INST_COMP_HASH "${CMAKE_INSTALL_COMPONENT}")
    set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INST_COMP_HASH}.txt")
    unset(CMAKE_INST_COMP_HASH)
  endif()
else()
  set(CMAKE_INSTALL_MANIFEST "install_manifest.txt")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/build/experiment_launcher/${CMAKE_INSTALL_MANIFEST}"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
