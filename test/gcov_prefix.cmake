# Coverage test environment: one GCOV_PREFIX per CTest entry.
macro(sg_assign_gcov_prefixes)
  if(ENABLE_COVERAGE)
    get_property(_sg_dir_tests DIRECTORY PROPERTY TESTS)
    foreach(_sg_test IN LISTS _sg_dir_tests)
      get_test_property(${_sg_test} ENVIRONMENT_MODIFICATION _sg_mods)
      if(_sg_mods STREQUAL "NOTFOUND")
        set(_sg_mods "")
      endif()
      list(APPEND _sg_mods
           "GCOV_PREFIX=set:${CMAKE_BINARY_DIR}/gcov-results/${_sg_test}")
      set_tests_properties(${_sg_test} PROPERTIES
                           ENVIRONMENT_MODIFICATION "${_sg_mods}")
    endforeach()
  endif()
endmacro()

