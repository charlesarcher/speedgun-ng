# ---- Vendor prefix stamp key ----
#
# Contract: specs/003-vendor-hwloc/contracts/ingestion-module.md
# Research: specs/003-vendor-hwloc/research.md (R-006, FR-016, SC-008)
#
# The vendor prefix is keyed on the C compiler, its version output,
# CMAKE_BUILD_TYPE, the sanitizer-flag state, the submodule commit, and
# CONFIGURE_ARGS. A change in any field redirects to a fresh prefix, so
# no archive built from different inputs survives a rebuild.
#
# speedgun_vendor_stamp_prefix writes the first eight hex digits of the
# SHA1 of those fields to OUTVAR. It runs in project mode through
# import_autotools_submodule and in script mode (cmake -P) through the
# stamp cases, so the same expression decides both.

function(speedgun_vendor_stamp_prefix OUTVAR)
  cmake_parse_arguments(
      STAMP
      ""
      "COMPILER;COMPILER_VERSION;BUILD_TYPE;SANITIZER;SUBMODULE_SHA"
      "CONFIGURE_ARGS"
      ${ARGN}
  )
  foreach(_stamp_required
      COMPILER COMPILER_VERSION BUILD_TYPE SANITIZER SUBMODULE_SHA)
    if(NOT DEFINED STAMP_${_stamp_required})
      message(
          FATAL_ERROR
          "speedgun_vendor_stamp_prefix: ${_stamp_required} is required"
      )
    endif()
  endforeach()

  string(JOIN " " _stamp_args_joined ${STAMP_CONFIGURE_ARGS})
  string(JOIN "|" _stamp_input
      "${STAMP_COMPILER}" "${STAMP_COMPILER_VERSION}"
      "${STAMP_BUILD_TYPE}" "${STAMP_SANITIZER}"
      "${STAMP_SUBMODULE_SHA}" "${_stamp_args_joined}")
  string(SHA1 _stamp_hash "${_stamp_input}")
  string(SUBSTRING "${_stamp_hash}" 0 8 _stamp_hash8)
  set(${OUTVAR} "${_stamp_hash8}" PARENT_SCOPE)
endfunction()
