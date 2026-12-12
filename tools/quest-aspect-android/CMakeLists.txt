cmake_minimum_required(VERSION 3.20)
project(quest_aspect_android LANGUAGES CXX)
if(NOT ANDROID OR NOT ANDROID_ABI STREQUAL "arm64-v8a")
    message(FATAL_ERROR "Use the Android arm64-v8a NDK toolchain")
endif()

# Use the normal kit flags and ABI. Keep the prototype callback in the
# shared object itself, as the kit hides static archive symbols on Android.
set(RECOMP_MODULES eboot CACHE STRING "")
set(RECOMP_TESTS OFF CACHE BOOL "")
add_subdirectory(../../third_party/recomp/recomp kit)
target_sources(ssd_aot_eboot PRIVATE camera.cpp)
