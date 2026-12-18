# Resolve the Python interpreter for build-time tools and the RDCT registry.
#
# The cache variable wins. Without it, the uv-managed virtual environment in
# the source tree is the only accepted interpreter. A missing environment or
# a missing dependency stops configure with the action that fixes it.

if(PROJECT_IS_TOP_LEVEL)
  if(RDCT_PYTHON)
    # The cache or a caller-provided value wins.
  elseif(EXISTS "${CMAKE_SOURCE_DIR}/.venv/bin/python")
    set(RDCT_PYTHON "${CMAKE_SOURCE_DIR}/.venv/bin/python" CACHE FILEPATH
        "Python interpreter for build-time tools")
  else()
    message(FATAL_ERROR "Python tooling needs the uv environment; run uv sync")
  endif()

  set(Python3_EXECUTABLE "${RDCT_PYTHON}" CACHE FILEPATH "Python interpreter" FORCE)

  if(NOT EXISTS "${RDCT_PYTHON}")
    message(FATAL_ERROR "RDCT_PYTHON is absent; run uv sync")
  endif()

  execute_process(
    COMMAND "${RDCT_PYTHON}" -c "import yaml, jsonschema"
    RESULT_VARIABLE SPEEDGUN_PYTHON_IMPORT
    OUTPUT_QUIET
    ERROR_QUIET
  )
  if(NOT SPEEDGUN_PYTHON_IMPORT EQUAL 0)
    message(FATAL_ERROR "The Python environment lacks PyYAML or jsonschema; run uv sync")
  endif()
endif()
