# SPDX-License-Identifier: GPL-3.0-only
cmake_minimum_required(VERSION 3.16)
project(tsuanlo VERSION 0.2.0 LANGUAGES CXX)
include(GNUInstallDirs)
find_package(Fcitx5Core 5.1 REQUIRED)
add_library(tsuanlo MODULE tsuanlo.cpp decoder.cpp)
target_compile_features(tsuanlo PRIVATE cxx_std_20)
target_link_libraries(tsuanlo PRIVATE Fcitx5::Core)
install(TARGETS tsuanlo DESTINATION "${FCITX_INSTALL_ADDONDIR}")
install(FILES addon.conf DESTINATION "${FCITX_INSTALL_PKGDATADIR}/addon" RENAME tsuanlo.conf)
install(FILES inputmethod.conf DESTINATION "${FCITX_INSTALL_PKGDATADIR}/inputmethod" RENAME tsuanlo.conf)
install(FILES data/words.tsv data/syllables.tsv data/priority.tsv data/simplified.tsv
        data/OpenCC-LICENSE.txt NOTICE.md LICENSE
        DESTINATION "${FCITX_INSTALL_PKGDATADIR}/tsuanlo")

add_executable(tsuanlo-smoke EXCLUDE_FROM_ALL smoke.cpp)
target_compile_features(tsuanlo-smoke PRIVATE cxx_std_20)
target_link_libraries(tsuanlo-smoke PRIVATE Fcitx5::Core)
add_dependencies(tsuanlo-smoke tsuanlo)

add_executable(tsuanlo-evaluate EXCLUDE_FROM_ALL evaluate.cpp decoder.cpp)
target_compile_features(tsuanlo-evaluate PRIVATE cxx_std_20)
target_link_libraries(tsuanlo-evaluate PRIVATE Fcitx5::Utils)
