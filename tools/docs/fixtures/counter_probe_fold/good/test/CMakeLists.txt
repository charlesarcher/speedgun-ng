add_test(
  NAME example_drift
  COMMAND ${RDCT_PYTHON} ${CMAKE_SOURCE_DIR}/tools/docs/example_drift.py
  ${CMAKE_SOURCE_DIR}
)
