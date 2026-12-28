# Crash Bandicoot 2 (Europe (PAL), SCES-00967): self-compile setup host on the kit framework.
# The game C comes from the player's own disc (psxrecomp_cli.py generate) and is never committed.
cmake_minimum_required(VERSION 3.20)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH "Path to psxrecomp")
if(NOT EXISTS "${PSXRECOMP_ROOT}/runtime/runtime.cmake")
    message(FATAL_ERROR "psxrecomp is missing. Run: git submodule update --init --recursive")
endif()

project(Crash_Bandicoot_2 LANGUAGES C CXX)

set(PSX_SETUP_WIZARD ON CACHE BOOL
    "First-run setup wizard + Generate & rebuild in the launcher" FORCE)
# Without this the launcher does not make an HD pack: the switch goes on and nothing happens. Every mod preparer of the game must do without
# window, OpenGL and main-thread services.
set(PSX_LAUNCHER_MOD_COMMIT_WORKER_SAFE ON CACHE BOOL
    "Run mod preparation on the launcher's worker, with progress" FORCE)
include("${PSXRECOMP_ROOT}/runtime/runtime.cmake")

# A program for players leaves out the engine's diagnostic recorders: they read the video memory back at each field and fill up to 600 MB (rule C50).
# Set after runtime.cmake, whose release mode wants every BIOS translated already, which a setup kit cannot have. For development: -DPSX_BUILD_MODE=quick.
if(NOT PSX_BUILD_MODE AND NOT PSX_DEBUG_TOOLS)
    set(PSX_BUILD_MODE release)
endif()

# Two programs from one project, one per edition of the disc: Europe (game.toml) and USA (its config is named after its program, which is how
# the runtime finds it). They share the build folder, the settings and the saves: psxrecomp docs/config_schema.md, "Several programs in one set".
# A player owns one disc: a program whose disc was not read is left out of the build (PSXRECOMP_REQUIRE_GAME_C). With no C at all, both stay, and
# the framework's own error says what is missing. Same way as the Cool Boarders 4 project's.
file(GLOB _crash2_read "${CMAKE_CURRENT_SOURCE_DIR}/generated*/*_dispatch.c")
find_package(Python3 COMPONENTS Interpreter)
# crash2_program(<edition> <target> <program name> <config> <generated folder> <boot program>)
function(crash2_program edition target exe config out boot)
    if(PSXRECOMP_REQUIRE_GAME_C AND _crash2_read AND NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${out}/${boot}_dispatch.c")
        message(STATUS "Crash Bandicoot 2: ${exe} is left out, its disc was not read yet")
        return()
    endif()
    psxrecomp_add_game_runtime(${target}
        PRELOADED_MODS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/mods/preloaded"
        ENABLE_SETUP_WIZARD
        TCP_DEBUG_RELEASE       # opens no port by itself: only PSX_DEBUG_SERVER=1 or the TCP Debug Server mod, for the tests of a kit
        WINDOW_TITLE "Crash Bandicoot 2 - ${edition}"
        EXE_NAME "${exe}"
        DEFAULT_GAME_CONFIG_PATH "${config}"
        MAX_PLAYERS 1
        APP_ICON "${CMAKE_CURRENT_SOURCE_DIR}/assets/psxrecomp.ico"
        GEN_MARKER "${out}/${boot}_dispatch.c"
        GEN_FULL_GLOB "${out}/${boot}_full_*.c"
        CODEGEN_SETUP_SOURCES "${CMAKE_CURRENT_SOURCE_DIR}/codegen_setup.c"
    )
    # what codegen_setup.c has to know of this edition
    target_compile_definitions(${target} PRIVATE "CRASH2_EDITION=\"${edition}\"" "CRASH2_EXE=\"${exe}\"" "CRASH2_CONFIG=\"${config}\""
        "CRASH2_TARGET=\"${target}\"" "CRASH2_MARKER=\"${out}/${boot}_dispatch.c\"")
    # HD textures made from the player's disc (crash2.hd-textures): it runs tools/assets/crash2_hdpack.py with the Python that builds the game.
    target_sources(${target} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/crash2_hd_textures.cpp")
    target_compile_definitions(${target} PRIVATE "CRASH2_PYTHON=\"${Python3_EXECUTABLE}\"" "CRASH2_SOURCE_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}\"")
    foreach(_cfg ${config} game_options.toml)
        add_custom_command(TARGET ${target} POST_BUILD
            COMMAND ${CMAKE_COMMAND} -E copy_if_different
                "${CMAKE_CURRENT_SOURCE_DIR}/${_cfg}" "$<TARGET_FILE_DIR:${target}>/${_cfg}"
            VERBATIM)
    endforeach()
endfunction()

# No code outside the start programs but what the level scripts hold, which no recipe lists (NOTES.md, "Code").
crash2_program(Europe psx-runtime     Crash_Bandicoot_2     game.toml                       generated       SCES_009.67)
crash2_program(USA    psx-runtime-usa Crash_Bandicoot_2_USA Crash_Bandicoot_2_USA.game.toml generated-disc2 SCUS_941.54)
