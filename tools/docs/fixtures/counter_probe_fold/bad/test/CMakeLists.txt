add_test(
  NAME example_drift
  COMMAND ${RDCT_PYTHON} ${CMAKE_SOURCE_DIR}/tools/docs/example_drift.py
  ${CMAKE_SOURCE_DIR}
)
add_test(NAME report_shape_counter_probe COMMAND counter_probe)
