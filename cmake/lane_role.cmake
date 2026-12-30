# CTest lane role partitioning (specs/059-ci-100x).
#
# SPEEDGUN_LANE_ROLE selects which CTest entries register in this build tree:
#   full              - every entry (default for local builds)
#   meta              - meta-portable, meta-toolchain, and meta halves of hybrids
#   runtime           - runtime entries and runtime halves of hybrids
#   runtime-toolchain - runtime entries plus meta-toolchain entries
set(
  SPEEDGUN_LANE_ROLE "full"
  CACHE STRING
  "CTest lane role: full, meta, runtime, or runtime-toolchain"
)
set_property(
  CACHE SPEEDGUN_LANE_ROLE
  PROPERTY STRINGS full meta runtime runtime-toolchain
)
if(NOT SPEEDGUN_LANE_ROLE MATCHES "^(full|meta|runtime|runtime-toolchain)$")
  message(
    FATAL_ERROR
    "Invalid SPEEDGUN_LANE_ROLE '${SPEEDGUN_LANE_ROLE}': expected full, meta, runtime, or runtime-toolchain"
  )
endif()

set(SPEEDGUN_REG_RUNTIME FALSE)
set(SPEEDGUN_REG_META_PORTABLE FALSE)
set(SPEEDGUN_REG_META_TOOLCHAIN FALSE)

if(SPEEDGUN_LANE_ROLE STREQUAL "full")
  set(SPEEDGUN_REG_RUNTIME TRUE)
  set(SPEEDGUN_REG_META_PORTABLE TRUE)
  set(SPEEDGUN_REG_META_TOOLCHAIN TRUE)
elseif(SPEEDGUN_LANE_ROLE STREQUAL "meta")
  set(SPEEDGUN_REG_META_PORTABLE TRUE)
  set(SPEEDGUN_REG_META_TOOLCHAIN TRUE)
elseif(SPEEDGUN_LANE_ROLE STREQUAL "runtime")
  set(SPEEDGUN_REG_RUNTIME TRUE)
elseif(SPEEDGUN_LANE_ROLE STREQUAL "runtime-toolchain")
  set(SPEEDGUN_REG_RUNTIME TRUE)
  set(SPEEDGUN_REG_META_TOOLCHAIN TRUE)
endif()
