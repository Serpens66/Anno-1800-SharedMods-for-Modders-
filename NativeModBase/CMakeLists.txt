cmake_minimum_required(VERSION 3.24)
project(NativeModBase LANGUAGES C CXX ASM_MASM)

if(NOT MSVC OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8 OR NOT CMAKE_VS_PLATFORM_NAME STREQUAL "x64")
    message(FATAL_ERROR "Use the Visual Studio generator with -A x64.")
endif()

include(FetchContent)
set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)
set(BUILD_SHARED_LIBS OFF)
FetchContent_Declare(minhook
    URL https://codeload.github.com/TsudaKageyu/minhook/zip/c3fcafdc10146beb5919319d0683e44e3c30d537
    URL_HASH SHA256=cdcb160f734d81bd4d235dfea79e3f5a661c8ef0ab74fa814272aa5449069034
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
)
FetchContent_MakeAvailable(minhook)

add_library(NativeModBase MODULE host.cpp hooks.asm)
target_compile_features(NativeModBase PRIVATE cxx_std_20)
target_compile_options(NativeModBase PRIVATE $<$<COMPILE_LANGUAGE:CXX>:/W4>)
target_compile_definitions(NativeModBase PRIVATE WIN32_LEAN_AND_MEAN NOMINMAX)
target_link_libraries(NativeModBase PRIVATE minhook bcrypt)
set_target_properties(NativeModBase PROPERTIES SUFFIX ".asi")
