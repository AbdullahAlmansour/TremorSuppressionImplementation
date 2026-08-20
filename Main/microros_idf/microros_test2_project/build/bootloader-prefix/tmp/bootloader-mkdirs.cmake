# Distributed under the OSI-approved BSD 3-Clause License.  See accompanying
# file Copyright.txt or https://cmake.org/licensing for details.

cmake_minimum_required(VERSION 3.5)

file(MAKE_DIRECTORY
  "/home/abdullah/espressif/esp-idf/components/bootloader/subproject"
  "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader"
  "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix"
  "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix/tmp"
  "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix/src/bootloader-stamp"
  "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix/src"
  "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix/src/bootloader-stamp"
)

set(configSubDirs )
foreach(subDir IN LISTS configSubDirs)
    file(MAKE_DIRECTORY "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix/src/bootloader-stamp/${subDir}")
endforeach()
if(cfgdir)
  file(MAKE_DIRECTORY "/home/abdullah/Desktop/Implementation/Main/microros_idf/microros_test2_project/build/bootloader-prefix/src/bootloader-stamp${cfgdir}") # cfgdir has leading slash
endif()
