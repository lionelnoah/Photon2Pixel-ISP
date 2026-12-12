cmake_minimum_required(VERSION 3.16)
project(Photon2PixelStage1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(p2p_stage1 STATIC
    src/mipi_unpack.cpp
    src/raw_preprocess.cpp
)

target_include_directories(p2p_stage1
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

if(MSVC)
    target_compile_options(p2p_stage1 PRIVATE /W4)
else()
    target_compile_options(p2p_stage1 PRIVATE -Wall -Wextra -Wpedantic)
endif()

enable_testing()

add_executable(test_stage1_raw
    tests/test_stage1_raw.cpp
)
target_link_libraries(test_stage1_raw PRIVATE p2p_stage1)

add_test(NAME Stage1RawTests COMMAND test_stage1_raw)
