# RDCT build and test integration (feature 055).
# RDCT_PYTHON is resolved by cmake/python.cmake from the uv environment.

if(NOT PROJECT_IS_TOP_LEVEL)
  return()
endif()

set(RDCT_DB "${CMAKE_BINARY_DIR}/generated/rdct/rdct.db")
add_custom_target(rdct_db ALL
  COMMAND ${CMAKE_COMMAND} -E env RDCT_BUILD_DIR=${CMAKE_BINARY_DIR} ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct" build
  WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
  COMMAND ${CMAKE_COMMAND} -E env RDCT_BUILD_DIR=${CMAKE_BINARY_DIR} ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct" matrix --format json
  COMMAND ${CMAKE_COMMAND} -E env RDCT_BUILD_DIR=${CMAKE_BINARY_DIR} ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct" matrix --format csv
  BYPRODUCTS "${RDCT_DB}"
  COMMENT "Build the RDCT SQLite knowledge base"
  VERBATIM
)

# The database build is the first step of every top-level operation. Every
# library and every developer target waits for rdct_db, and test and example
# binaries link a library, so the database exists before they build.
# Optional targets exist only in some configurations, so they keep the
# guard. Every required developer target must exist; a missing one stops
# the configure step.
foreach(_rdct_target coverage docs dbc_standalone_test)
  if(TARGET ${_rdct_target})
    add_dependencies(${_rdct_target} rdct_db)
  endif()
endforeach()
foreach(_rdct_target speedgun-ng_speedgun-ng speedgun-ng_harness dbc-gate
    validate format-check format-fix spell-check spell-fix prose-lint
    prose-lint-fixtures)
  if(NOT TARGET ${_rdct_target})
    message(FATAL_ERROR "required target ${_rdct_target} is absent; it must depend on rdct_db")
  endif()
  add_dependencies(${_rdct_target} rdct_db)
endforeach()

set(RDCT_REPORT_DIR "${CMAKE_BINARY_DIR}/generated/rdct")

function(rdct_report_target target format output)
  add_custom_target(${target}
    COMMAND ${CMAKE_COMMAND} -E env RDCT_BUILD_DIR=${CMAKE_BINARY_DIR}
      ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_categories.py"
      --format ${format} --out "${RDCT_REPORT_DIR}/${output}" ${ARGN}
    DEPENDS rdct_db
    WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
    BYPRODUCTS "${RDCT_REPORT_DIR}/${output}"
    COMMENT "List requirements by category as ${format} from the RDCT database"
    VERBATIM
  )
endfunction()

rdct_report_target(rdct-report markdown requirements-by-category.md)
rdct_report_target(rdct-report-text text requirements-by-category.txt)
rdct_report_target(rdct-report-brief brief requirements-by-category-brief.txt)
rdct_report_target(rdct-report-rich rich requirements-by-category-rich.ansi --color always)
rdct_report_target(rdct-report-html html requirements-by-category.html)
rdct_report_target(rdct-report-json json requirements-by-category.json)
rdct_report_target(rdct-report-csv csv requirements-by-category.csv)
add_dependencies(rdct-report
  rdct-report-text
  rdct-report-brief
  rdct-report-rich
  rdct-report-html
  rdct-report-json
  rdct-report-csv)

if(PROJECT_IS_TOP_LEVEL)
  if(SPEEDGUN_REG_META_PORTABLE)
    add_test(NAME rdct_schema COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check --filter REQ-SCHEMA)
    add_test(NAME rdct_ears COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check --filter REQ-EARS)
    add_test(NAME rdct_ids COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check --filter REQ-ID)
    add_test(NAME rdct_hierarchy COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check --filter CHAIN)
    add_test(NAME rdct_usecases COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check --filter UC-)
    add_test(NAME rdct_design COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_design.py")
    add_test(NAME rdct_baseline COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check)
    add_test(NAME rdct_freshness COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct" freshness)
    set_tests_properties(rdct_freshness PROPERTIES DEPENDS rdct_matrix)
    add_test(NAME rdct_query COMMAND bash -c "${RDCT_PYTHON} \"${CMAKE_SOURCE_DIR}/tools/rdct/rdct\" query --q harness | grep -q \"SG-\"")
    add_test(NAME rdct_categories COMMAND bash -c "for f in text brief markdown json csv; do \"${RDCT_PYTHON}\" \"${CMAKE_SOURCE_DIR}/tools/rdct/rdct_categories.py\" --format \"$f\" | grep -q 'SG-' || exit 1; done; html=$(\"${RDCT_PYTHON}\" \"${CMAKE_SOURCE_DIR}/tools/rdct/rdct_categories.py\" --format html); printf '%s' \"$html\" | grep -q 'SG-' && printf '%s' \"$html\" | grep -q 'Requirement hierarchy' && \"${RDCT_PYTHON}\" \"${CMAKE_SOURCE_DIR}/tools/rdct/rdct_categories.py\" --format rich --color never | grep -q 'Requirements by category'")
    add_test(NAME rdct_matrix COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct" matrix --format json)
    add_test(NAME rdct_prose COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_baseline.py" --check --filter PROSE-)
    add_test(NAME rdct_cli_design COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct" design view:datamodel/views/harness/harness-flow.puml)
    add_test(NAME rdct_ears_form COMMAND ${CMAKE_COMMAND} -E chdir "${CMAKE_BINARY_DIR}" ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/check_ears.py" --store "${CMAKE_SOURCE_DIR}/datamodel/requirements" --schemas "${CMAKE_SOURCE_DIR}/datamodel/schemas")
    add_test(NAME rdct_deciding_static COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_deciding.py")
    add_test(NAME rdct_criteria COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_criteria.py" --check)
    add_test(NAME rdct_pins COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_pins.py")
    add_test(NAME rdct_sweep COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_sweep.py" --fail)
    add_test(NAME rdct_process COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_process.py")
    add_test(NAME rdct_obligations COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_obligations.py")
    add_test(NAME rdct_mutation_audit COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_mutation_audit.py")
    add_test(NAME vendored_cases COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/vendored_cases.py" "${CMAKE_BINARY_DIR}")
    add_test(NAME rdct_fixtures COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_fixtures.py")
    add_test(NAME rdct_verify_run_fixtures COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_verify_run_fixtures.py")
    add_test(NAME rdct_mutation_audit_fixtures COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_mutation_audit_fixtures.py")
    add_test(NAME rdct_obligation_fixtures COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_obligation_fixtures.py")
    add_test(NAME rdct_program_gate COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/test/rdct_program_gate.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
    add_test(NAME rdct_store_gate COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/test/rdct_store_gate.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
    add_test(NAME rdct_product_cases_meta COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/test/rdct_product_cases.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
    add_test(NAME rdct_migrated_cases COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/test/rdct_migrated_cases.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")

    set_tests_properties(
      rdct_schema
      rdct_ears
      rdct_ids
      rdct_hierarchy
      rdct_usecases
      rdct_design
      rdct_baseline
      rdct_freshness
      rdct_query
      rdct_categories
      rdct_matrix
      rdct_prose
      rdct_cli_design
      rdct_ears_form
      rdct_deciding_static
      rdct_criteria
      rdct_pins
      rdct_sweep
      rdct_process
      rdct_obligations
      rdct_mutation_audit
      rdct_fixtures
      rdct_verify_run_fixtures
      rdct_mutation_audit_fixtures
      rdct_obligation_fixtures
      rdct_program_gate
      rdct_store_gate
      PROPERTIES LABELS quick TIMEOUT 600 ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR}")

    set_tests_properties(
      vendored_cases
      rdct_product_cases_meta
      rdct_migrated_cases
      PROPERTIES LABELS quick TIMEOUT 600 ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR};RDCT_CASE_SET=meta")

    # Evidence: rdct_deciding_static passed in 597.26 s on attempt 1 and hit
    # the 600 s cap at 600.03 s on attempt 2 on the same code path. This
    # per-test cap gives the check wall time; the group limit stays at 600.
    set_tests_properties(rdct_deciding_static PROPERTIES TIMEOUT 900)
  endif()

  if(SPEEDGUN_REG_META_TOOLCHAIN)
    add_test(NAME counters_gate_cases COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/counters_gate_cases.py" "${CMAKE_BINARY_DIR}")
    set_tests_properties(counters_gate_cases PROPERTIES LABELS quick TIMEOUT 600 ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR}")
  endif()

  if(SPEEDGUN_REG_RUNTIME)
    add_test(NAME rdct_cpu_affinity_suite COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_cpu_affinity_suite.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
    set_tests_properties(rdct_cpu_affinity_suite PROPERTIES LABELS quick TIMEOUT 900 RUN_SERIAL TRUE ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR}")
    set(_rdct_product_deps rdct_cpu_affinity_suite)
    if(NOT CMAKE_CXX_FLAGS_RELEASE MATCHES "fsanitize=thread")
      add_test(NAME rdct_tsan_scratch COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/rdct_tsan_scratch.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
      set_tests_properties(rdct_tsan_scratch PROPERTIES LABELS quick TIMEOUT 900 ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR}")
      list(APPEND _rdct_product_deps rdct_tsan_scratch)
    endif()
    add_test(NAME rdct_product_cases COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/test/rdct_product_cases.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
    set_tests_properties(rdct_product_cases PROPERTIES LABELS quick TIMEOUT 900 DEPENDS "${_rdct_product_deps}" ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR};RDCT_CASE_SET=runtime")
    add_test(NAME vendored_cases_runtime COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/tools/rdct/vendored_cases.py" "${CMAKE_BINARY_DIR}")
    set_tests_properties(vendored_cases_runtime PROPERTIES LABELS quick TIMEOUT 600 ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR};RDCT_CASE_SET=runtime")
    add_test(NAME rdct_migrated_cases_runtime COMMAND ${RDCT_PYTHON} "${CMAKE_SOURCE_DIR}/test/rdct_migrated_cases.py" "${CMAKE_SOURCE_DIR}" "${CMAKE_BINARY_DIR}")
    set_tests_properties(rdct_migrated_cases_runtime PROPERTIES LABELS quick TIMEOUT 600 ENVIRONMENT "RDCT_BUILD_DIR=${CMAKE_BINARY_DIR};RDCT_CASE_SET=runtime")
  endif()
endif()
