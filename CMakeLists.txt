cmake_minimum_required(VERSION 3.20)

include(cmake/prelude.cmake)

project(
    speedgun-ng
    # specs/024-multipass-collection FR-031: the next free minor, past the
    # 0.15.0 the regression gate took on master (D-12).
    # specs/029-hunter-core FR-090: 0.17.0 is the minor specs/027 reserves
    # and 0.18.0 the minor specs/028 reserves on the master line, so this
    # feature takes 0.19.0. A rebase onto a tree that has since taken one of
    # these minors takes the next free minor in its place, and no other
    # number in this file moves for it (PD-20). specs/027 took 0.19.0 on
    # master first, so this feature takes 0.20.0.
    # specs/035-numa-placement FR-003: this feature takes 0.22.0, the
    # next free minor on the master line. No public type, function or
    # struct changes, so the harness SOVERSION stays 13 and the archive
    # SOVERSION stays 4 (D-6).
    # specs/036-osnoise-timerlat-tracers FR-004: this feature takes
    # 0.23.0, the next free minor; the ABI grows, so the harness
    # SOVERSION is 14 and the archive SOVERSION stays 4 (D-6).
    # specs/033-hunter-budgets FR-040 (R-15): a rebase onto the tree that
    # has taken 0.23.0 takes the next free minor, 0.24.0. The hunt
    # surface moves past specs/036, so the harness SOVERSION is 15 and
    # the archive SOVERSION stays 4 (D-6, PD-20).
    # specs/038-report-view-generators FR-002 (D-2): this feature takes
    # the next free minor, 0.25.0. The view functions join the exported
    # harness surface behind include/speedgun-ng/views.hpp, so the
    # harness SOVERSION is 16 and the archive SOVERSION stays 4.
    # specs/040-hunter-sensitivity FR-050 (PD-20): this feature takes
    # the next free minor, 0.26.0, the reservation rule of specs/029
    # FR-090. RankedEvent gains the rank fields and EntryHunt gains
    # toCompareRules, so the harness SOVERSION is 17 and the archive
    # SOVERSION stays 4.
    # specs/039-context-groups FR-005, FR-032 (D-2): this feature takes
    # the next free minor past specs/040, 0.27.0. The group name joins
    # the exported ContextDisclosure record in
    # include/speedgun-ng/benchmark.hpp, the public header that owns
    # the context disclosure, so the exported layouts move again and
    # the harness SOVERSION is 18.
    # specs/037-execution-graphs FR-003, FR-004 (R-13): a rebase onto
    # the tree that has taken 0.27.0 takes the next free minor, 0.28.0.
    # The graph record joins the public loaded-report struct, so the
    # harness SOVERSION is 19 and the archive SOVERSION stays 4 (D-8).
    # specs/043-fwq-ftq FR-005, FR-020 (D-8): this lane takes the next
    # free minor past 0.28.0, 0.29.0. Four public layouts move: the four
    # new fields of JitterProbeOptions, the series record of
    # JitterEntryFold, the series record of PrecheckCpuRecord, and the
    # run record of ReportData, so the harness SOVERSION is 20 and the
    # archive SOVERSION stays 5, the number PR #70 (T-LCOV) moved. The
    # schema check rides the commit that writes the 1.12 minor.
    # specs/042-topdown FR-032, FR-047 (D-4, D-17): this feature takes the
    # next free minor past 0.29.0, 0.30.0. The top-down record joins the
    # public entry in include/speedgun-ng/benchmark.hpp and the metric
    # carriers gain their threshold text. Both archive numbers stood where
    # the moves above put them: the 20 and the 5 covered the layouts of that
    # unreleased window, so no number moved twice. The schema check rides
    # the commit that writes the 1.13 minor.
    # specs/046-hunter-topdown FR-004, FR-008, FR-014, FR-019, FR-028
    # (D-8, D-16): this feature takes the next free minor past 0.30.1,
    # 0.31.0. The counters surface gains a record and its accessor, and the
    # hunt record gains its area text, so both hand-kept numbers move with
    # the layouts.
    # specs/041-counter-probe FR-040a, FR-053 (D-3, D-3a): this feature takes
    # the next free minor past 0.31.0, 0.32.0. The counters archive gains one
    # exported accessor over one new closed enumeration, so its hand-kept
    # number moves; the harness archive answers no new exported type, because
    # the source of a limit reaches the report as JSON text, so the harness
    # SOVERSION stays 21 (FR-051, FR-053).
    # specs/050-limit-table-lifecycle FR-010, FR-012 (D-5): this feature takes
    # the next free minor past 0.32.0, 0.33.0. The counters public header moves,
    # because the constructor and the destructor of System leave its private
    # section. Two exported symbols join that archive over no new type, and the
    # limit table moves into System::Impl as one table per System (FR-001,
    # FR-004). No exported layout moves. Hard rule 12 asks the hand-kept number
    # to move with a public header change, so the counters number goes to 8. The
    # harness header changes nothing, so the harness SOVERSION stays 21.
    # specs/048-hwlat-probe FR-004, FR-038 (D-5): this feature takes the next
    # free minor past 0.33.0, 0.34.0. JitterStats gains three figures, and the
    # pre-check tracer record gains three settings beside the three figures its
    # cpu record gains, so the exported layouts move again.
    # specs/051-raw-events FR-012 (D-6): under the reservation rule of
    # specs/029 FR-090 this feature takes the next free minor past 0.34.0,
    # 0.35.0. No public header moves and no exported layout moves, so the
    # counters number stays 8, the harness SOVERSION stays 22, and the
    # report schema stays 1.16.
    # specs/053-file-level-cleanup FR-012 (D-4): the stale template skeleton
    # leaves the tree (the public header is removed), so the project takes
    # the next free minor, 0.36.0, beside the SOVERSION move.
    VERSION 0.36.0
    DESCRIPTION "Speedgun Next Generation - a modern C++ benchmarking framework"
    HOMEPAGE_URL "https://github.com/charlesarcher/speedgun-ng"
    LANGUAGES CXX
)

include(cmake/project_is_top_level.cmake)
include(cmake/variables.cmake)
include(cmake/lane_role.cmake)

# The cache presets front the compiler with ccache, and a launcher the
# host cannot answer turns the build into an `Error 127` with no tool
# named in it. The configure names the missing tool instead, the way the
# developer-mode gates name a missing lcov or doxygen.
if(CMAKE_C_COMPILER_LAUNCHER MATCHES "ccache"
   OR CMAKE_CXX_COMPILER_LAUNCHER MATCHES "ccache")
  find_program(CCACHE_PROGRAM ccache NO_CACHE)
  if(NOT CCACHE_PROGRAM)
    message(
        FATAL_ERROR
        "a launcher of this configure names ccache and ccache answers "
        "nothing on this host: install ccache, or reconfigure without "
        "the ci-cache preset"
    )
  endif()
endif()

# ---- Declare library ----

add_library(speedgun-ng_speedgun-ng)
add_library(speedgun-ng::speedgun-ng ALIAS speedgun-ng_speedgun-ng)

include(GenerateExportHeader)
generate_export_header(
    speedgun-ng_speedgun-ng
    BASE_NAME speedgun-ng
    EXPORT_FILE_NAME export/speedgun-ng/speedgun-ng_export.hpp
    CUSTOM_CONTENT_FROM_VARIABLE pragma_suppress_c4251
)

if(NOT BUILD_SHARED_LIBS)
  target_compile_definitions(speedgun-ng_speedgun-ng PUBLIC SPEEDGUN_NG_STATIC_DEFINE)
endif()

set_target_properties(
    speedgun-ng_speedgun-ng PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES
    VERSION "${PROJECT_VERSION}"
    # The 0.x rule, stated once and in full: while the major version is 0
    # the shared-object version carries the ABI number, which a consumer
    # links against. Deriving it from the major position yields 0 for every
    # 0.x release, so every release would claim the same ABI. The value is
    # stated here and the package config's compatibility tracks the minor
    # position (FR-020, FR-021, D-11).
    # specs/024 FR-031: ObjectSeed gains programmableCounters, Object
    # answers it, and FakeProvider gains the scripted limit fact, so the
    # exported layouts of this archive move and the hand-kept number goes
    # to 3 (D-12).
    # specs/029 FR-090: the exported FakeProvider gains the scripted
    # group-leaf refusal of T013, whose scripted member moves the layout of
    # the exported final class, so the hand-kept number goes to 4
    # (hard rule 12).
    # G-19 G-21 (T-LCOV): include/speedgun-ng/counters_system.hpp loses
    # two guards its catalog invariants rule out. No exported layout
    # moves and no symbol joins or leaves the surface, but the public
    # header changes and the rule the brief carries asks the number to
    # move with it, so the hand-kept number goes to 5.
    # specs/042-topdown FR-017, FR-047: MetricView and MetricListing gain
    # the threshold text of their row, so the exported layouts of this
    # archive move again. The hand-kept number stood at the 5 the comment
    # above landed, inside which the moves of that feature sat (spec D-9,
    # D-11, hard rule 12).
    # specs/046-hunter-topdown FR-004, FR-008 (D-16): TopdownEventGroup
    # joins the exported surface and topdownEventGroups answers its listing,
    # so the exported layouts of this archive move again and the hand-kept
    # number goes to 6 (hard rule 12).
    # specs/041-counter-probe FR-040a, FR-043, FR-053 (D-3, D-3a):
    # include/speedgun-ng/counters_system.hpp gains LimitSource and the
    # accessor objectLimitSource, the one exported entry this lane adds. No
    # existing layout moves and no existing symbol changes, and the rule the
    # comment above carries asks the number to move with a public header
    # change, so the hand-kept number goes to 7 (hard rule 12).
    # specs/050-limit-table-lifecycle FR-010, FR-012 (D-5): the public header
    # include/speedgun-ng/counters_system.hpp moves again, because two members of
    # System leave its private section and gain exported definitions. No existing
    # layout moves and no existing symbol changes, and hard rule 12 asks the
    # number to move with a public header change, so it goes to 8.
    # specs/051-raw-events FR-012 (D-6): the raw entry reaches the counters
    # core lookup where that lookup already stands, so this lane moves no
    # public header of this archive. The condition hard rule 12 names stays
    # unanswered, and the hand-kept number stays 8; a public header move
    # takes it to 9.
    # specs/053-file-level-cleanup FR-012 (D-4): the stale template skeleton
    # leaves the tree (the public header include/speedgun-ng/speedgun-ng.hpp
    # is removed), so hard rule 12 asks the number to move; it goes to 9.
    SOVERSION 9
    EXPORT_NAME speedgun-ng
    OUTPUT_NAME speedgun-ng
)

target_include_directories(
    speedgun-ng_speedgun-ng ${warning_guard}
    PUBLIC
    "\$<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>"
)

target_include_directories(
    speedgun-ng_speedgun-ng SYSTEM
    PUBLIC
    "\$<BUILD_INTERFACE:${PROJECT_BINARY_DIR}/export>"
)

target_compile_features(speedgun-ng_speedgun-ng PUBLIC cxx_std_23)

# Vendored hwloc ingestion. hwloc is a private internal dependency:
# the link below is PRIVATE and the imported target is never exported,
# so no consumer of speedgun-ng::speedgun-ng can observe it (FR-007).
# Re-pinning the submodule: follow the re-pinning section of README.md
# (checkout the new tag, commit the submodule pointer, bump the
# version assertion in source/hwloc/hwloc_gate.cpp) (FR-006).
list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_LIST_DIR}/cmake")
include(import_autotools_submodule)

target_sources(speedgun-ng_speedgun-ng PRIVATE source/hwloc/hwloc_gate.cpp)

import_autotools_submodule(
    NAME hwloc_vendor
    SUBMODULE_DIR external/hwloc
    BOOTSTRAP autogen.sh
    CONFIGURE_ARGS --enable-embedded-mode
        --with-hwloc-symbol-prefix=sg_
        --disable-libxml2 --disable-opencl --disable-cairo
        --disable-cuda --disable-levelzero --disable-nvml
        --disable-rsmi --disable-libudev --disable-pci --disable-gl
        --disable-plugin-dlopen --disable-plugin-ltdl
    ARCHIVE hwloc/libhwloc_embedded.a
    MERGE_INTO speedgun-ng_speedgun-ng
)

# BUILD_INTERFACE keeps the vendored target out of the exported
# package files: the merged members ship inside libspeedgun-ng.a, so
# consumers must never resolve the name hwloc_vendor (privacy A2).
target_link_libraries(speedgun-ng_speedgun-ng PRIVATE $<BUILD_INTERFACE:hwloc_vendor>)

# Vendored simdjson ingestion. simdjson is a private internal
# dependency with a native CMake build, ingested through
# add_subdirectory below. A CMake child inherits the parent's compile
# flags, sanitizer and coverage instrumentation, clang-tidy and
# cppcheck; an autotools ExternalProject child inherits none of them.
# The exemptions FR-009 and FR-010 are therefore set explicitly, and
# the function scope keeps them off the rest of the build
# (research R-006). The link added beside this bracket is PRIVATE and
# BUILD_INTERFACE only: consumers of speedgun-ng::speedgun-ng observe
# nothing of simdjson (FR-007). Re-pinning the submodule: follow the
# re-pinning section of README.md (checkout the new tag, commit the
# submodule pointer, bump the version assertion in
# source/simdjson/simdjson_gate.cpp) (FR-006).
function(import_simdjson)
  # FR-002: abort configure with the init command, no fallback path.
  if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/external/simdjson/CMakeLists.txt")
    message(
        FATAL_ERROR
        "external/simdjson is uninitialized; run: "
        "git submodule update --init external/simdjson"
    )
  endif()
  # FR-009/FR-010: the vendored compile carries no parent warning
  # set, no warnings-as-errors promotion, no sanitizer or coverage
  # instrumentation, no clang-tidy, no cppcheck. FR-016: hidden
  # symbols baked in at compile time (R-007). FR-007: a static
  # archive in every configuration (R-005). FR-014: simdjson defines
  # no install rule (R-004). SIMDJSON_DEVELOPER_MODE stays unset: a
  # subproject is library-only without it (R-004).
  set(CMAKE_CXX_FLAGS "")
  set(CMAKE_COMPILE_WARNING_AS_ERROR OFF)
  set(CMAKE_CXX_FLAGS_SANITIZE "")
  set(CMAKE_CXX_FLAGS_COVERAGE "")
  set(CMAKE_CXX_CLANG_TIDY "")
  set(CMAKE_CXX_CPPCHECK "")
  set(CMAKE_CXX_VISIBILITY_PRESET hidden)
  # The shared configuration absorbs the static vendored archive at
  # link time, so every vendored object must be position-independent
  # (SC-004); the property covers all vendored targets and is inert
  # for a static parent.
  set(CMAKE_POSITION_INDEPENDENT_CODE ON)
  set(BUILD_SHARED_LIBS OFF)
  set(SIMDJSON_INSTALL OFF)
  add_subdirectory(
      external/simdjson "${CMAKE_BINARY_DIR}/_simdjson" EXCLUDE_FROM_ALL
  )
  # FR-013/R-008: the wrapper compiles <simdjson.h> with -isystem, so
  # header diagnostics stay out of the strict set while the wrapper's
  # own lines stay gated.
  get_target_property(_simdjson_inc simdjson INTERFACE_INCLUDE_DIRECTORIES)
  set_target_properties(
      simdjson PROPERTIES
      INTERFACE_SYSTEM_INCLUDE_DIRECTORIES "${_simdjson_inc}"
  )
endfunction()

import_simdjson()

# The wrapper is the only TU that includes <simdjson.h> (FR-013); its
# static_assert is the version tripwire and its link-proof reference
# is the object-level proof (FR-003, FR-007). BUILD_INTERFACE keeps
# the vendored name out of the exported package files: the merged
# members ship inside libspeedgun-ng.a, so consumers must never
# resolve the name simdjson::simdjson (privacy A2).
target_sources(speedgun-ng_speedgun-ng PRIVATE source/simdjson/simdjson_gate.cpp)
target_link_libraries(speedgun-ng_speedgun-ng PRIVATE $<BUILD_INTERFACE:simdjson::simdjson>)

# Static builds merge the vendored members into libspeedgun-ng.a so
# the installed archive is self-contained and the gate reference
# resolves in-archive (R-009, SC-009); shared configurations absorb
# the private link at link time and skip the merge. The mechanism
# lives in the module: the archiver step belongs out of this call
# site (specs/003 SC-010).
include(cmake/simdjson_archive_merge.cmake)
simdjson_archive_merge(speedgun-ng_speedgun-ng)

include(cmake/dbc.cmake)

# ---- Harness library ----

# The benchmark harness builds as its own static archive beside the
# counters archive (specs/015 R-01). A suite links speedgun-ng::harness
# and becomes one speedgun executable (D-1, FR-033). The split keeps the
# counters surface free of harness terms (FR-049) and keeps getopt_long
# inside one implementation target (FR-050).
#
# No export header is generated for this target: its public headers reuse
# the counters export header and SPEEDGUN_NG_EXPORT, and the PUBLIC link
# below propagates the export-header directory together with
# SPEEDGUN_NG_STATIC_DEFINE (T002, FR-049).
#
# The target is declared ahead of the install rules because
# cmake/install_rules.cmake installs it, and that include sits where the
# specs/005 R-010 load order requires.
# specs/038 D-2: the view functions live under source/views/ and compile
# into this target beside the source/harness/ units.
file(
    GLOB_RECURSE speedgun-ng_harness_sources
    CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/source/harness/*.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/source/views/*.cpp"
)
add_library(speedgun-ng_harness ${speedgun-ng_harness_sources})
add_library(speedgun-ng::harness ALIAS speedgun-ng_harness)

target_link_libraries(speedgun-ng_harness PUBLIC speedgun-ng::speedgun-ng)

# specs/025 FR-031, R-01: the harness reads the machine through the same
# vendored hwloc the counters library carries, and topology.cpp is the
# one harness translation unit that includes <hwloc.h>. The link is
# PRIVATE and the imported target stays unexported, so no consumer of
# speedgun-ng::harness observes it; the extended nm proof of
# tools/hwloc/hwloc_nm_proof.sh is the covering check (T031).
target_link_libraries(speedgun-ng_harness
                      PRIVATE $<BUILD_INTERFACE:hwloc_vendor>)

# The report reader and the schema checker parse with the vendored parser,
# so the harness includes <simdjson.h> (specs/023 D-01). The link is
# PRIVATE and BUILD_INTERFACE: the public headers name nothing of it, and
# the purity scan of specs/004 A7/A8 stays clean.
target_link_libraries(
    speedgun-ng_harness
    PRIVATE $<BUILD_INTERFACE:simdjson::simdjson>
)

# specs/039 FR-016, R-3: the group layout reader parses a layout file with
# the vendored reader, so source/harness/group_layout.cpp includes
# <yaml-cpp/yaml.h> beside the gate unit. The link is PRIVATE and
# BUILD_INTERFACE: the public headers name nothing of it, and the purity
# scan and nm proof of specs/006 keep their readings.
target_link_libraries(
    speedgun-ng_harness
    PRIVATE $<BUILD_INTERFACE:yaml-cpp::yaml-cpp>
)

# The build type is a build fact the counters library publishes nowhere,
# so the build writes it and the report reads it as a literal (R-14).
# The project version travels the same way: the report prints it beside
# the build type (FR-035), and the counters library publishes no version
# string of its own.
target_compile_definitions(
    speedgun-ng_harness
    PRIVATE SG_BUILD_TYPE="${CMAKE_BUILD_TYPE}"
            SG_PROJECT_VERSION="${PROJECT_VERSION}"
)

set_target_properties(
    speedgun-ng_harness PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES
    VERSION "${PROJECT_VERSION}"
    # The 0.x rule of the counters archive applies unchanged here. This
    # minor moves the number to 6 for the same reason: State gains the
    # thread index and the context count, BenchmarkHandle gains the thread
    # surface, BenchmarkResult gains the contexts disclosure, and the
    # execution context ships in this archive with no new target, so the
    # exported layouts change and the hand-kept number moves (FR-043).
    # specs/021 FR-031: State gains the chunk fields and the chunk cadence,
    # ResultRow gains the percentile columns, and BenchmarkHandle gains the
    # percentile selector, so the exported layouts move again and the number
    # goes to 7 (FR-030, D-15).
    # specs/023 FR-044: BenchmarkResult gains the noise warning and the raw
    # capture types, and the harness gains the report writer, the loader and
    # the two report options, so the exported layouts move again and the
    # number goes to 8 (FR-043, D-16).
    # specs/026 FR-065: ReportData gains the document texts and the noise
    # warning column, the comparison types enter the public header, and the
    # harness gains the comparison surface, so the exported layouts move
    # again and the number goes to 9 (FR-065, spec D-17).
    # specs/024 FR-031: BenchmarkHandle gains the metricMethod selector,
    # BenchmarkResult gains metricMethod, passCount and passSpread, and
    # MetricValue gains pass, so the exported layouts move again and the
    # number goes to 10 (D-12).
    # specs/027 D-16: the exported layouts move again - JitterStats,
    # JitterEntryFold, JitterProbeMode, JitterProbeOptions and
    # runJitterProbe join the surface, BenchmarkResult gains jitterFolds,
    # ReportData gains runJitterStats, RawContent gains GAPS, and
    # BenchmarkHandle gains the jitterProbe member - so the number
    # rises to 11 (D-16, the ABI list the spec records).
    # specs/029 FR-090: the public surface gains speedgun-ng/hunt.hpp,
    # BenchmarkResult gains its hunt record and ReportData gains its hunt
    # record, so the exported layouts move again and the hand-kept number
    # goes to 12 past the 11 of specs/027 (hard rule 12).
    # specs/036 D-6: TracerEngine joins the public header, JitterProbeOptions
    # gains tracerEngine and tracerCpus, and PrecheckRecord gains the
    # optional tracer record, so the exported layouts move again and the
    # number rises to 14.
    # specs/033 FR-013, FR-040: EntryHunt gains toCounterSet and joins the
    # exported surface, and the record layouts move with it. HuntSampleState
    # is a new exported record type, HuntOptions gains sampleBudgetNs and
    # multiplexCap, and HuntPlan and RunHunt each gain sample and muxGroups.
    # The hand-kept number rises to 15 past the 14 specs/036 left. The
    # counters library surface moves nothing, so that archive keeps its
    # SOVERSION 4 (hard rule 12).
    # specs/038 FR-002, D-2: the view functions join the exported
    # surface behind include/speedgun-ng/views.hpp, so the exported
    # layouts move and the hand-kept number rises to 16 past the 15
    # specs/033 left. The counters library surface moves nothing, so
    # that archive keeps its SOVERSION 4 (hard rule 12).
    # specs/040 FR-024, D-1: RankedEvent gains the rank figures
    # sensitivityCorrelation, sensitivitySlope and delta, and EntryHunt
    # gains toCompareRules, so the exported layouts move and the
    # hand-kept number rises to 17 past the 16 specs/038 left. The
    # counters library surface moves nothing, so that archive keeps
    # its SOVERSION 4 (hard rule 12).
    # specs/039 FR-005, FR-032, D-2: ContextDisclosure gains the group
    # name, a member of the exported record behind
    # include/speedgun-ng/benchmark.hpp, so the exported layouts move
    # again and the hand-kept number rises to 18 past the 17 specs/040
    # landed.
    # specs/037 FR-004, FR-023, D-8: GraphRecord, GraphRunRecord,
    # GraphNodeRecord, GraphEdgeRecord and GraphHeldRecord join the
    # public header, and ReportData gains its graph member, so the
    # exported layouts move again and the hand-kept number rises to 19
    # past the 18 specs/039 left. The counters library surface moves
    # nothing, so that archive keeps its SOVERSION 4.
    # specs/043 FR-005, FR-020, D-8: JitterMethod, JitterPeriodRecord,
    # JitterSeriesStats and JitterRunRecord join the public header,
    # JitterProbeOptions gains four fields, JitterEntryFold and
    # PrecheckCpuRecord gain the series record, and ReportData gains its
    # run record, so the four exported layouts move again and the
    # hand-kept number rises to 20 past the 19 specs/037 landed. The
    # counters library surface moves nothing, so that archive keeps its
    # SOVERSION 5, the number PR #70 (T-LCOV) landed.
    # specs/046-hunter-topdown FR-014, FR-019 (D-8): RankedEvent gains its
    # topdownArea member, so the exported layouts move again and the
    # hand-kept number rises to 21 past the 20 specs/043 landed.
    # specs/048-hwlat-probe FR-004, FR-038 (D-5): JitterStats gains the three
    # attribution figures and the pre-check tracer record gains three settings
    # beside the three figures its cpu record gains, so the exported layouts
    # move again and the hand-kept number rises to 22 past the 21 specs/046
    # landed. JitterMethod and TracerEngine each gain a word, and a layout that
    # gained a field moved anyway. The counters library surface moves nothing,
    # and that archive keeps its SOVERSION 8 today — specs/053-file-level-cleanup
    # moves it to 9, its one public-surface change.
    SOVERSION 22
    EXPORT_NAME harness
    OUTPUT_NAME speedgun-ng-harness
)

target_compile_features(speedgun-ng_harness PUBLIC cxx_std_23)

# ---- Install rules ----

# Load order is load-bearing (specs/005 R-010): the HdrHistogram_c
# ingestion below defines an install() override, and a CMake command
# override is global and permanent from its point of definition
# (measured at implement: neither function scope nor a wrapper
# directory confines it). Every speedgun-ng install rule must be
# registered before that override exists. The install-tree audit of
# specs/005 quickstart section 6 and the downstream consumer test are
# the empirical guards of this ordering.

if(NOT CMAKE_SKIP_INSTALL_RULES)
  include(cmake/install_rules.cmake)
endif()

# Vendored zlib ingestion. zlib is the companion dependency that
# HdrHistogram_c's logging component requires (specs/005 Fixed
# decision 6), ingested through add_subdirectory below, ahead of the
# HdrHistogram_c bracket. It is a private internal dependency: the
# link added further down is PRIVATE and the imported target is
# never exported, so no consumer of speedgun-ng::speedgun-ng can
# observe it (FR-021). The inheritance asymmetry the simdjson
# bracket above records applies to this native-CMake child the same
# way (specs/005 R-011), so the exemptions FR-009 and FR-010 are set
# explicitly and the function scope keeps them off the rest of the
# build. Re-pinning the submodule: follow the re-pinning section of
# README.md (checkout the new tag, commit the submodule pointer,
# bump the version assertion in source/zlib/zlib_gate.cpp) (FR-006).
function(import_zlib)
  # FR-002: abort configure with the init command, no fallback path.
  if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/external/zlib/CMakeLists.txt")
    message(
        FATAL_ERROR
        "external/zlib is uninitialized; run: "
        "git submodule update --init external/zlib"
    )
  endif()
  # FR-009/FR-010: the vendored compile carries no parent warning
  # set, no warnings-as-errors promotion, no sanitizer or coverage
  # instrumentation, no clang-tidy, no cppcheck (R-011). FR-022:
  # hidden symbols baked in at compile time, plus the Z_PREFIX
  # rename of every public zlib symbol (R-009). FR-021: a static
  # archive in every configuration (R-007). FR-012: ZLIB_INSTALL
  # OFF removes every zlib install rule (R-010). FR-011: no test
  # subdirectory, no shared target (R-004).
  set(CMAKE_C_FLAGS "")
  set(CMAKE_CXX_FLAGS "")
  set(CMAKE_COMPILE_WARNING_AS_ERROR OFF)
  set(CMAKE_C_FLAGS_SANITIZE "")
  set(CMAKE_C_FLAGS_COVERAGE "")
  set(CMAKE_C_CLANG_TIDY "")
  set(CMAKE_C_CPPCHECK "")
  set(CMAKE_C_VISIBILITY_PRESET hidden)
  # The shared configuration absorbs the static vendored archive at
  # link time, so every vendored object must be position-independent
  # (SC-004); the property covers all vendored targets and is inert
  # for a static parent.
  set(CMAKE_POSITION_INDEPENDENT_CODE ON)
  set(BUILD_SHARED_LIBS OFF)
  set(ZLIB_BUILD_SHARED OFF)
  set(ZLIB_BUILD_STATIC ON)
  set(ZLIB_INSTALL OFF)
  # The v1.3.1-era subtree has no ZLIB_INSTALL gate: its install
  # rules check SKIP_INSTALL_ALL instead, and their DESTINATION
  # variables default to absolute /usr/local paths that abort a
  # modern configure with the install-absolute-destination developer
  # error (specs/005 R-010). Both gate spellings are set;
  # SKIP_INSTALL_ALL is unreferenced and harmless on v1.3.2.
  set(SKIP_INSTALL_ALL ON)
  set(ZLIB_BUILD_TESTING OFF)
  set(ZLIB_PREFIX ON)
  # The vendored tree sets the real Z_PREFIX variable from ZLIB_PREFIX
  # only on the first configure of a build directory (the
  # ZLIB_CONF_WRITTEN guard skips it later), so a plain ZLIB_PREFIX
  # ON silently drops to #undef in the generated zconf.h on every
  # reconfigure. Setting Z_PREFIX alongside it keeps the rename in
  # the generated header forever: the header itself propagates the
  # renamed prototypes to every consumer through the target's include
  # interface (R-009).
  set(Z_PREFIX ON)
  # Silence the warn-uninitialized dev diagnostics the vendored tree
  # raises: zlib_static_suffix initializes only on its WIN32 branch
  # (empty elsewhere, matching the libz.a the redirect records), and the
  # MSVC read in the target commands is undefined on a non-Windows
  # build. Initialize it only when the platform has not defined it, so a
  # Windows build keeps its real value. The ci-rocky preset promotes
  # developer warnings to errors, so this silence is a build fix.
  set(zlib_static_suffix "")
  if(NOT DEFINED MSVC)
    set(MSVC "")
  endif()
  add_subdirectory(
      external/zlib "${CMAKE_BINARY_DIR}/_zlib" EXCLUDE_FROM_ALL
  )
  # FR-014/R-012: the gate compiles <zlib.h> with -isystem, so
  # header diagnostics stay out of the strict set while the gate's
  # own lines stay gated.
  get_target_property(_zlib_inc zlibstatic INTERFACE_INCLUDE_DIRECTORIES)
  set_target_properties(
      zlibstatic PROPERTIES
      INTERFACE_SYSTEM_INCLUDE_DIRECTORIES "${_zlib_inc}"
  )
endfunction()

import_zlib()

# Publish the zlib redirect between the two brackets (specs/005
# R-008): HdrHistogram_c queries the ZLIB package through CMake's
# find module, unguarded, and the
# search must land on the vendored zlib with the host copy resolved
# zero times (FR-020). zlib's own ZLIB::ZLIB alias is insufficient:
# it is directory-scoped (invisible to the HdrHistogram_c sibling)
# and absent with ZLIB_BUILD_SHARED OFF, so the handle is a
# parent-scope IMPORTED GLOBAL interface carrying zlibstatic's usage
# requirements, the source zlib.h and the generated zconf.h among
# them. The cache pre-seed forces FindZLIB's find_path and
# find_library to the vendored values: both are no-ops when their
# cache variable is set, so FindZLIB never probes a host prefix. The
# paths are written out from the add_subdirectory call above;
# libz${CMAKE_STATIC_LIBRARY_SUFFIX} is zlibstatic's artifact name on
# the enforced platforms.
if(NOT TARGET ZLIB::ZLIB)
  add_library(ZLIB::ZLIB INTERFACE IMPORTED GLOBAL)
  set_target_properties(
      ZLIB::ZLIB PROPERTIES INTERFACE_LINK_LIBRARIES zlibstatic
  )
endif()
set(ZLIB_INCLUDE_DIR
    "${CMAKE_CURRENT_SOURCE_DIR}/external/zlib"
    CACHE PATH "" FORCE
)
set(ZLIB_LIBRARY
    "${CMAKE_BINARY_DIR}/_zlib/libz${CMAKE_STATIC_LIBRARY_SUFFIX}"
    CACHE FILEPATH "" FORCE
)
set(ZLIB_FOUND TRUE CACHE BOOL "" FORCE)

# Vendored HdrHistogram_c ingestion. HdrHistogram_c is a private
# internal dependency with a native CMake build, ingested through
# add_subdirectory below, after the zlib bracket and its redirect:
# the library's logging component resolves zlib through the redirect
# above (FR-020, R-008), and the ordering zlib-then-HdrHistogram_c is
# load-bearing. The inheritance asymmetry the simdjson bracket
# records applies the same way (specs/005 R-011). The link added
# beside this bracket is PRIVATE and BUILD_INTERFACE only: consumers
# of speedgun-ng::speedgun-ng observe nothing of HdrHistogram_c
# (FR-007). Re-pinning the submodule: follow the re-pinning section
# of README.md (checkout the new tag, commit the submodule pointer,
# bump the version assertion in
# source/hdrhistogram/hdrhistogram_gate.cpp) (FR-006).
function(import_hdrhistogram)
  # FR-002: abort configure with the init command, no fallback path.
  if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/external/hdrhistogram_c/CMakeLists.txt")
    message(
        FATAL_ERROR
        "external/hdrhistogram_c is uninitialized; run: "
        "git submodule update --init external/hdrhistogram_c"
    )
  endif()
  # FR-009/FR-010: the vendored compile carries no parent warning
  # set, no warnings-as-errors promotion, no sanitizer or coverage
  # instrumentation, no clang-tidy, no cppcheck (R-011). FR-017:
  # hidden symbols baked in at compile time; HdrHistogram_c has no
  # prefix mechanism, so hidden visibility plus the static absorption
  # close the export surface (R-009). FR-007: a static archive in
  # every configuration (R-007). FR-011: no shared target, no
  # install rule, no test or example programs (R-004).
  # HDR_LOG_REQUIRED stays at its ON default: logging is kept, and
  # its zlib requirement resolves to the redirect above (Fixed
  # decision 6).
  # The vendored subtree declares cmake_minimum_required(VERSION
  # 3.12), below CMP0077's 3.13 introduction: without the default,
  # its option() calls clear the normal variables below and the
  # policy warning escalates to a configure error. The default
  # forces NEW inside the subtree so its option() calls honor the
  # scoped exemptions (R-004).
  set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)
  # Silence the warn-uninitialized dev diagnostics: HDR_HISTOGRAM_PUBLIC_HEADERS
  # lives in the sibling include/ scope, invisible here, and expands empty
  # either way (those headers are never compiled); the WIN32 read in the
  # vendored target commands is undefined on a non-Windows build. Initialize
  # it only when the platform has not defined it, so a Windows build keeps
  # its real value. The ci-rocky preset promotes developer warnings to
  # errors; the unconditional include(CPack) re-include stays a benign
  # warning.
  set(HDR_HISTOGRAM_PUBLIC_HEADERS "")
  if(NOT DEFINED WIN32)
    set(WIN32 "")
  endif()
  # Z_PREFIX for the vendored compile of this subtree (R-009):
  # zlib.h includes <zconf.h> (the generated, renamed header) only
  # under its private ZLIB_BUILD switch; a consumer's quotes-include
  # lands on the vanilla source-tree zconf.h. Compiling these sources
  # with -DZ_PREFIX activates the rename macros there, so
  # hdr_histogram_log.c calls z_inflate and z_deflate, matching the
  # vendored zlibstatic archive symbols (the bare names never exist,
  # FR-022).
  set(CMAKE_C_FLAGS "-DZ_PREFIX")
  set(CMAKE_CXX_FLAGS "")
  set(CMAKE_COMPILE_WARNING_AS_ERROR OFF)
  set(CMAKE_C_FLAGS_SANITIZE "")
  set(CMAKE_C_FLAGS_COVERAGE "")
  set(CMAKE_C_CLANG_TIDY "")
  set(CMAKE_C_CPPCHECK "")
  set(CMAKE_C_VISIBILITY_PRESET hidden)
  # The shared configuration absorbs the static vendored archive at
  # link time, so every vendored object must be position-independent
  # (SC-004); the property covers all vendored targets and is inert
  # for a static parent.
  set(CMAKE_POSITION_INDEPENDENT_CODE ON)
  set(BUILD_SHARED_LIBS OFF)
  set(HDR_HISTOGRAM_BUILD_SHARED OFF)
  set(HDR_HISTOGRAM_BUILD_STATIC ON)
  set(HDR_HISTOGRAM_INSTALL_SHARED OFF)
  set(HDR_HISTOGRAM_INSTALL_STATIC OFF)
  set(HDR_HISTOGRAM_BUILD_PROGRAMS OFF)
  # FR-012/R-010: three HdrHistogram_c install rules are
  # unconditional, the package-config pair, the .pc file, and the
  # include/hdr headers; no option disables them. This override
  # neutralizes them. A CMake command override is global and
  # permanent from its point of definition (measured at implement),
  # so all speedgun-ng install rules are registered above this
  # function's call site (cmake/install_rules.cmake), and the
  # override swallows only the HdrHistogram_c rules: every install()
  # call names hdr_histogram files or the include/hdr destination
  # there. Any other install() call reaching this override aborts
  # configure loudly; no rule vanishes silently.
  macro(install)
    set(_hdr_ingest_rule "${ARGV};${ARGN}")
    if(NOT _hdr_ingest_rule MATCHES "[/_]hdr")
      message(
          FATAL_ERROR
          "install() rule reached the HdrHistogram_c ingestion "
          "override (specs/005 R-010): the override is global from "
          "its definition point; register new speedgun-ng install "
          "rules above the import_hdrhistogram() call site"
      )
    endif()
  endmacro()
  add_subdirectory(
      external/hdrhistogram_c
      "${CMAKE_BINARY_DIR}/_hdrhistogram" EXCLUDE_FROM_ALL
  )
  # FR-014/R-012: the wrapper compiles <hdr/hdr_histogram.h> with
  # -isystem, so header diagnostics stay out of the strict set while
  # the wrapper's own lines stay gated.
  get_target_property(
      _hdr_inc hdr_histogram_static INTERFACE_INCLUDE_DIRECTORIES
  )
  set_target_properties(
      hdr_histogram_static PROPERTIES
      INTERFACE_SYSTEM_INCLUDE_DIRECTORIES "${_hdr_inc}"
  )
endfunction()

import_hdrhistogram()

# The two gate translation units are the only TUs that include
# <hdr/hdr_histogram.h> and <zlib.h> (FR-014); each static_assert is
# the version tripwire and each link-proof reference is the
# object-level proof (FR-003, FR-007, FR-021). BUILD_INTERFACE keeps
# the vendored names out of the exported package files: the merged
# members ship inside libspeedgun-ng.a, so consumers must never
# resolve the names hdr_histogram_static or zlibstatic (privacy
# A2).
target_sources(
    speedgun-ng_speedgun-ng PRIVATE source/hdrhistogram/hdrhistogram_gate.cpp
)
target_link_libraries(
    speedgun-ng_speedgun-ng PRIVATE $<BUILD_INTERFACE:hdr_histogram_static>
)
target_sources(speedgun-ng_speedgun-ng PRIVATE source/zlib/zlib_gate.cpp)
target_link_libraries(
    speedgun-ng_speedgun-ng PRIVATE $<BUILD_INTERFACE:zlibstatic>
)
# The gate TU compiles <zlib.h> outside the vendored tree, where the
# quotes-include lands on the vanilla source-tree zconf.h: activating
# Z_PREFIX at this TU applies the header's documented rename, so the
# proof reference is the archive symbol z_zlibVersion (R-009). The
# define is confined to this file; the rest of the library carries no
# zlib macros.
set_property(
    SOURCE source/zlib/zlib_gate.cpp
    PROPERTY COMPILE_DEFINITIONS Z_PREFIX
)

# Vendored yaml-cpp ingestion. yaml-cpp is a private internal
# dependency with a native CMake build, ingested through
# add_subdirectory below, after the HdrHistogram_c bracket: the
# install() override defined inside import_hdrhistogram() is global
# from its definition point, so it stands guard over this bracket too:
# a yaml-cpp install rule escaping YAML_CPP_INSTALL would abort
# configure loudly (specs/006 R-006). The inheritance asymmetry the
# simdjson bracket above records applies to this native-CMake child
# the same way (specs/006 R-001), so the exemptions FR-009 and FR-010
# are set explicitly and the function scope keeps them off the rest of
# the build. The link added beside this bracket is PRIVATE and
# BUILD_INTERFACE only: consumers of speedgun-ng::speedgun-ng observe
# nothing of yaml-cpp (FR-007). Re-pinning the submodule: follow the
# re-pinning section of README.md (checkout the new tag, commit the
# submodule pointer, bump the expected-version constant below)
# (FR-006).
function(import_yaml_cpp)
  # FR-002: abort configure with the init command, no fallback path.
  if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/external/yaml-cpp/CMakeLists.txt")
    message(
        FATAL_ERROR
        "external/yaml-cpp is uninitialized; run: "
        "git submodule update --init external/yaml-cpp"
    )
  endif()
  # FR-003/R-002: the version tripwire. The pinned tree exposes no
  # version macro in any header, so the check reads the version
  # declaration in the submodule's own build files: the
  # project(YAML_CPP VERSION ...) line. Version-string granularity per
  # the Clarifications (2026-09-25): a revision that still declares
  # the expected version passes; no git metadata is consulted, so a
  # configure from a source archive without git history works.
  # Re-pinning bumps the expected-version constant beside the
  # README re-pinning steps (FR-006).
  set(_yaml_cpp_expected_version 0.9.0)
  file(
      READ "${CMAKE_CURRENT_SOURCE_DIR}/external/yaml-cpp/CMakeLists.txt"
      _yaml_cpp_declaration
  )
  if(NOT _yaml_cpp_declaration MATCHES "project\\( *YAML_CPP[^\\)]*VERSION ([0-9.]+)")
    message(
        FATAL_ERROR
        "cannot read the yaml-cpp version declaration from "
        "external/yaml-cpp/CMakeLists.txt: the project(YAML_CPP "
        "VERSION ...) line is missing or moved; expected "
        "${_yaml_cpp_expected_version}"
    )
  endif()
  if(NOT CMAKE_MATCH_1 STREQUAL _yaml_cpp_expected_version)
    message(
        FATAL_ERROR
        "vendored yaml-cpp declares version ${CMAKE_MATCH_1}; "
        "expected ${_yaml_cpp_expected_version}: re-pin "
        "external/yaml-cpp (README re-pinning) or bump the constant "
        "in the import_yaml_cpp bracket"
    )
  endif()
  # FR-009/FR-010: the vendored compile carries no parent warning
  # set, no warnings-as-errors promotion, no sanitizer or coverage
  # instrumentation, no clang-tidy, no cppcheck (R-008; yaml-cpp is
  # LANGUAGES CXX, so no C-family resets). FR-017: hidden symbols
  # baked in at compile time, and yaml-cpp's static target propagates
  # YAML_CPP_STATIC_DEFINE PUBLIC, resolving YAML_CPP_API to nothing
  # on every declaration, so the hidden presets reach every symbol
  # including the heavily instantiated templates (R-007). FR-011: a
  # static archive in every configuration, no contrib, no tools, no
  # tests (R-004, R-005). FR-012: YAML_CPP_INSTALL OFF removes every
  # upstream install rule, export set, package-config file, .pc file,
  # and the uninstall target (R-006).
  # The vendored subtree declares cmake_minimum_required(VERSION
  # 3.5...3.30), below CMP0077's 3.13 introduction: without the
  # default, its option() calls clear the normal variables below and
  # the exemptions silently evaporate, the same trap the HdrHistogram_c
  # bracket documents (R-004).
  set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)
  # Silence the warn-uninitialized dev diagnostic: the CMAKE_HOST_WIN32
  # read in the vendored genex composition is undefined on a
  # non-Windows host. Initialize it only when the platform has not
  # defined it, so a Windows build keeps its real value. The ci-rocky
  # preset promotes developer warnings to errors, so this silence is a
  # build fix (the same class the zlib and HdrHistogram_c brackets
  # document).
  if(NOT DEFINED CMAKE_HOST_WIN32)
    set(CMAKE_HOST_WIN32 "")
  endif()
  set(CMAKE_CXX_FLAGS "")
  set(CMAKE_COMPILE_WARNING_AS_ERROR OFF)
  set(CMAKE_CXX_FLAGS_SANITIZE "")
  set(CMAKE_CXX_FLAGS_COVERAGE "")
  set(CMAKE_CXX_CLANG_TIDY "")
  set(CMAKE_CXX_CPPCHECK "")
  set(CMAKE_CXX_VISIBILITY_PRESET hidden)
  set(CMAKE_VISIBILITY_INLINES_HIDDEN ON)
  # The shared configuration absorbs the static vendored archive at
  # link time, so every vendored object must be position-independent
  # (SC-004); the property covers all vendored targets and is inert
  # for a static parent.
  set(CMAKE_POSITION_INDEPENDENT_CODE ON)
  set(BUILD_SHARED_LIBS OFF)
  # Upstream's shared switch defaults to ${BUILD_SHARED_LIBS}: a
  # shared-parent build would build yaml-cpp shared, the exact state
  # FR-011 forbids (R-005). Forcing it OFF under the CMP0077 NEW
  # default selects the static library type.
  set(YAML_BUILD_SHARED_LIBS OFF)
  set(YAML_CPP_BUILD_CONTRIB OFF)
  set(YAML_CPP_BUILD_TOOLS OFF)
  set(YAML_CPP_BUILD_TESTS OFF)
  set(YAML_CPP_INSTALL OFF)
  set(YAML_CPP_FORMAT_SOURCE OFF)
  # CMAKE_CXX_STANDARD stays untouched: the presets define 23 in the
  # cache, so upstream's C++11 fallback never fires and the vendored
  # sources inherit the project standard (R-008).
  add_subdirectory(
      external/yaml-cpp "${CMAKE_BINARY_DIR}/_yaml-cpp" EXCLUDE_FROM_ALL
  )
  # FR-014/R-009: the gate compiles <yaml-cpp/yaml.h> with -isystem,
  # so header diagnostics stay out of the strict set while the gate's
  # own lines stay gated.
  get_target_property(_yaml_cpp_inc yaml-cpp INTERFACE_INCLUDE_DIRECTORIES)
  set_target_properties(
      yaml-cpp PROPERTIES
      INTERFACE_SYSTEM_INCLUDE_DIRECTORIES "${_yaml_cpp_inc}"
  )
endfunction()

import_yaml_cpp()

# Two translation units include <yaml-cpp/yaml.h>: the gate TU here, and
# source/harness/group_layout.cpp on the harness target (specs/039 FR-016,
# R-3). The gate's link-proof reference is the object-level proof
# (FR-007, SC-009).
# The version tripwire lives at configure time in the bracket above
# (R-002). BUILD_INTERFACE keeps the vendored name out of the exported
# package files: the merged members ship inside libspeedgun-ng.a, so
# consumers must never resolve the name yaml-cpp::yaml-cpp (privacy
# A2).
target_sources(speedgun-ng_speedgun-ng PRIVATE source/yaml/yaml_gate.cpp)
target_link_libraries(
    speedgun-ng_speedgun-ng PRIVATE $<BUILD_INTERFACE:yaml-cpp::yaml-cpp>
)

# Vendored quill ingestion. quill is a private internal dependency with
# a native CMake build, ingested through add_subdirectory below, after
# the yaml-cpp bracket, so the install() override defined inside
# import_hdrhistogram() stands guard over this bracket too.
#
# quill breaks the pattern the five compiled brackets follow in three
# ways, each recorded with its measurement in specs/009 research.md:
#
#   R-001 quill's build defines an interface-only target and compiles
#        nothing. EXCLUDE_FROM_ALL and the out-of-tree binary directory
#        carry no weight here. There is no vendored archive to merge
#        below.
#   R-003 quill declares 22 options. Consumed as a subdirectory they
#        would land in this project's cache, where a command-line flag
#        could switch on upstream's tests, examples, documentation, or
#        sanitizers: exactly the switches FR-011 and FR-012 require off.
#        Every option is therefore defined at its upstream default in
#        this bracket's own scope, and the policy pin below makes those
#        declarations inert. The whole set is pinned, which means a
#        future upstream option defaults to off with no change here.
#   R-006 quill compiles no target, so the flag-clearing block the five
#        compiled brackets use to exclude vendored diagnostics reaches
#        no compilation at all (FR-010b). The single translation unit
#        that includes quill's headers is compiled in this project's
#        own scope under this project's strict flags. The system
#        include promotion below is the mechanism that does reach them
#        (FR-010a), and it is what the five compiled brackets already
#        use as their second step.
#
# The interface target is linked PRIVATE and BUILD_INTERFACE only, so a
# consumer of speedgun-ng::speedgun-ng resolves nothing named quill
# (FR-008, FR-017, privacy A2). Re-pinning the submodule: follow the
# re-pinning section of README.md (checkout the new tag, commit the
# submodule pointer, bump the version assertions in
# source/quill/quill_gate.cpp) (FR-007).
function(import_quill)
  # FR-004: abort configure with the init command, no fallback path.
  if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/external/quill/CMakeLists.txt")
    message(
        FATAL_ERROR
        "external/quill is uninitialized; run: "
        "git submodule update --init external/quill"
    )
  endif()
  # R-003: every upstream option at its upstream default, defined before
  # the subtree so upstream's option() declarations cannot change them.
  # The list mirrors specs/009 contracts/build-integration.md section 3.
  set(QUILL_NO_EXCEPTIONS OFF)
  set(QUILL_NO_THREAD_NAME_SUPPORT OFF)
  set(QUILL_USE_SEQUENTIAL_THREAD_ID OFF)
  set(QUILL_DISABLE_NON_PREFIXED_MACROS OFF)
  set(QUILL_DISABLE_FUNCTION_NAME OFF)
  set(QUILL_DETAILED_FUNCTION_NAME OFF)
  set(QUILL_DISABLE_FILE_INFO OFF)
  set(QUILL_ENABLE_ASSERTIONS OFF)
  # FR-011: both install gates off. They are independent switches
  # guarding two separate install paths, and the main block does not
  # check the examples switch even though the option's own documentation
  # claims the examples are installed. EXCLUDE_FROM_ALL suppresses
  # neither.
  set(QUILL_BUILD_EXAMPLES OFF)
  set(QUILL_ENABLE_INSTALL OFF)
  set(QUILL_BUILD_MODULE OFF)
  set(QUILL_BUILD_EXAMPLE_PROMETHEUS OFF)
  set(QUILL_BUILD_TESTS OFF)
  set(QUILL_ENABLE_EXTENSIVE_TESTS OFF)
  set(QUILL_BUILD_BENCHMARKS OFF)
  set(QUILL_BUILD_FUZZING OFF)
  set(QUILL_SANITIZE_ADDRESS OFF)
  set(QUILL_SANITIZE_THREAD OFF)
  set(QUILL_CODE_COVERAGE OFF)
  set(QUILL_USE_VALGRIND OFF)
  set(QUILL_DOCS_GEN OFF)
  set(QUILL_ENABLE_TIME_TRACE OFF)
  # The vendored subtree declares cmake_minimum_required(VERSION
  # 3.12...4.0), below CMP0077's 3.13 introduction: without the default,
  # upstream's option() calls clear the values above and the pins
  # silently evaporate, the same trap the yaml-cpp bracket documents.
  set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)
  # R-004: upstream force-writes the global CMAKE_BUILD_TYPE cache
  # variable to Release when none is set. CMAKE_BUILD_TYPE is global
  # rather than directory-scoped, so a configuration without one would
  # silently become an optimized build. Every preset sets it, which
  # makes the line inert today and inert-until-remembered otherwise.
  # Capture it and fail loudly if it moves. Re-setting it here would
  # hide the symptom and lose the report.
  set(_quill_build_type_before "${CMAKE_BUILD_TYPE}")
  add_subdirectory(
      external/quill "${CMAKE_BINARY_DIR}/_quill" EXCLUDE_FROM_ALL
  )
  if(NOT "${CMAKE_BUILD_TYPE}" STREQUAL "${_quill_build_type_before}")
    message(
        FATAL_ERROR
        "vendored quill changed CMAKE_BUILD_TYPE from "
        "'${_quill_build_type_before}' to '${CMAKE_BUILD_TYPE}'; the "
        "presets are the authority and must stay outside a "
        "dependency's bracket (FR-012, specs/009 R-004)"
    )
  endif()
  # FR-010a: the gate compiles quill's headers with -isystem, so header
  # diagnostics stay out of the strict set while the gate's own lines
  # stay gated. The property goes on the real target: quill::quill is an
  # ALIAS and CMake rejects set_target_properties on one.
  get_target_property(_quill_inc quill INTERFACE_INCLUDE_DIRECTORIES)
  set_target_properties(
      quill PROPERTIES
      INTERFACE_SYSTEM_INCLUDE_DIRECTORIES "${_quill_inc}"
  )
endfunction()

import_quill()

# The gate TU is the only TU that includes a quill header (FR-014). It
# holds the compile-time version tripwire and nothing else: quill
# defines every symbol it declares in the same unit that declares it,
# so a symbol reference emits the whole inline call graph as weak
# definitions and produces no undefined reference for an archive proof
# to find. Measured, that reference costs roughly 600 KB at -O2 and
# 2.7 MB at -O0 of never-called code in the shipped archive, against
# roughly 4 KB for the version constants alone (FR-008, SC-009a, R-008,
# R-009). The dependency is proven at run time instead, by the
# quill_dependency_check test. No vendored archive is merged here
# because quill compiles none (R-007).
target_sources(speedgun-ng_speedgun-ng PRIVATE source/quill/quill_gate.cpp)
target_link_libraries(
    speedgun-ng_speedgun-ng PRIVATE $<BUILD_INTERFACE:quill::quill>
)

# Static builds merge the three vendored archives into
# libspeedgun-ng.a beside the simdjson merge: the module steps
# compose, each rebuilding the archive from the target's current
# members plus its own vendored ones (specs/005 R-006, specs/006
# R-010, SC-009, SC-010). Shared configurations skip the merges; the
# PRIVATE links plus the hidden objects absorb the archives at link
# time.
include(cmake/vendored_archive_merge.cmake)
vendored_archive_merge(
    speedgun-ng_speedgun-ng hdr_histogram_static zlibstatic yaml-cpp
)

# Vendored pmu-events data (T044; FR-043, FR-044, R-012): the kernel
# x86 PMU event tables and mapfile.csv, byte-exact path snapshots of
# tools/perf/pmu-events/arch/x86, pinned with per-file sha256 in the
# RECORD manifest. The tree is data alone, so no ingestion bracket
# applies: the configure-time tripwire follows the yaml-cpp
# precedent, the
# recorded gate constant versus the ref line at the head of RECORD,
# with no git metadata consulted so a configure from a source
# archive works. Re-pinning runs the upgrade tool
# tools/pmu_events/update_pmu_events.py (FR-045), which rewrites
# RECORD; the constant is bumped alongside it per the README
# re-pinning section (FR-006 kin).
set(_pmu_events_expected_ref linux-7.2.4)
if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/external/pmu-events/RECORD")
  message(
      FATAL_ERROR
      "external/pmu-events/RECORD is missing; the vendored pmu-events "
      "data tree is incomplete (specs/007 FR-044)"
  )
endif()
file(READ "${CMAKE_CURRENT_SOURCE_DIR}/external/pmu-events/RECORD"
     _pmu_events_record
)
if(NOT _pmu_events_record MATCHES "^ref: +([^ \n]+)")
  message(
      FATAL_ERROR
      "cannot read the ref line from external/pmu-events/RECORD: the "
      "'ref:' header line is missing or moved; expected "
      "${_pmu_events_expected_ref}"
  )
endif()
if(NOT CMAKE_MATCH_1 STREQUAL _pmu_events_expected_ref)
  message(
      FATAL_ERROR
      "vendored pmu-events RECORD pins ${CMAKE_MATCH_1}; expected "
      "${_pmu_events_expected_ref}: re-pin via "
      "tools/pmu_events/update_pmu_events.py or bump the constant in "
      "the pmu-events bracket (specs/007 FR-044)"
  )
endif()

# Counters library sources (specs/007-counters-and-timers, T003). The
# tree grows one translation unit per story task: GLOB with
# CONFIGURE_DEPENDS keeps the bracket current as files land, and the
# guarded call tolerates the empty tree at setup time. GLOB_RECURSE
# reaches every subtree, so a source/counters/detail/ or
# source/counters/linux_pmu/ translation unit cannot be dropped by a
# non-recursive pattern. Public surface is flat in
# include/speedgun-ng/counters*.hpp; everything compiled here is
# PRIVATE. The format glob in cmake/lint.cmake (source/*.cpp,
# recursive) already reaches this subtree. Every Linux PMU TU (T045..
# T048) carries its own __linux__ guard, so the reduced-catalog build
# off Linux compiles from the same list (FR-042).
file(
    GLOB_RECURSE speedgun-ng_counters_sources
    CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/source/counters/*.cpp"
)
if(speedgun-ng_counters_sources)
  target_sources(speedgun-ng_speedgun-ng PRIVATE ${speedgun-ng_counters_sources})
endif()

# The trace-start marker unit sits outside source/counters/, so the glob
# above cannot reach it (specs/011 FR-012, T003).
target_sources(speedgun-ng_speedgun-ng PRIVATE source/simulation/marker.cpp)

# The vendored event tables are compiled into the library as static
# data, so an installed package carries them and the provider reads no
# path to find them (specs/012 US5, FR-036, T042).
include(cmake/embed_pmu_events.cmake)
speedgun_embed_pmu_events(speedgun-ng_speedgun-ng
                          "${CMAKE_CURRENT_SOURCE_DIR}/external/pmu-events")

# ---- Examples ----

if(PROJECT_IS_TOP_LEVEL)
  option(BUILD_EXAMPLES "Build examples tree." "${speedgun-ng_DEVELOPER_MODE}")
  if(BUILD_EXAMPLES)
    add_subdirectory(example)
  endif()
endif()

# ---- Tools ----

# The driver programs a user runs beside the library (specs/038 FR-014,
# D-2): report_view links the harness and renders one view of one
# report document. A consumer of the package builds no tool, so the
# directory joins the top-level project alone, the way the examples do.
if(PROJECT_IS_TOP_LEVEL)
  add_subdirectory(tools)
endif()

# ---- Developer mode ----

if(NOT speedgun-ng_DEVELOPER_MODE)
  return()
elseif(NOT PROJECT_IS_TOP_LEVEL)
  message(
      AUTHOR_WARNING
      "Developer mode is intended for developers of speedgun-ng"
  )
endif()

include(cmake/python.cmake)
include(cmake/dbc_gate.cmake)
include(test/gcov_prefix.cmake)
include(cmake/dev_mode.cmake)
include(cmake/rdct.cmake)
sg_assign_gcov_prefixes()
