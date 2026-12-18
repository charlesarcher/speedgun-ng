// Test-only translation unit: compiles the shipped fast_read.cpp and
// group_io.cpp with no fastContextRead rename. Only the hardware rdpmc
// instruction is replaced by testRawRead(), which drives a fixture page
// sequence and returns a known value; shipped files stay unchanged.
#include <cerrno>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <memory>
#include <string>
#include <thread>
#include <utility>

#include "counters_linux_pmu_fallback_tu.hpp"

#include <linux/perf_event.h>
#include <sched.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <x86intrin.h>

#include "../source/counters/detail/pmu.hpp"
#include "../source/counters/linux_pmu/kernel_calls.hpp"
#include "speedgun-ng/counters_provider.hpp"
#include "speedgun-ng/dbc.hpp"

namespace sg::counters::detail
{
namespace
{
perf_event_mmap_page* rawPage = nullptr;
int rawMode = 0;
int rawCalls = 0;

auto testRawRead() -> std::uint64_t
{
  ++rawCalls;
  if (rawPage == nullptr) {
    return 0ULL;
  }
  if (rawMode == 1 || (rawMode == 0 && rawCalls == 1)) {
    rawPage->lock += 1;
  }
  return 0x1234ULL;
}
}  // namespace

auto setRawFixture(perf_event_mmap_page* page, int mode) -> void
{
  rawPage = page;
  rawMode = mode;
  rawCalls = 0;
}

auto clearRawFixture() -> void
{
  rawPage = nullptr;
  rawMode = 0;
}

auto rawCallCount() -> int
{
  return rawCalls;
}

}  // namespace sg::counters::detail

#define SG_RDPMC_READ(x) testRawRead()

#if defined(__GNUC__) && !defined(__clang__)
#  pragma GCC diagnostic push
#  pragma GCC diagnostic ignored "-Wsubobject-linkage"
#endif
#include "../source/counters/linux_pmu/fast_read.cpp"
#include "../source/counters/linux_pmu/group_io.cpp"
#if defined(__GNUC__) && !defined(__clang__)
#  pragma GCC diagnostic pop
#endif

#undef SG_RDPMC_READ
