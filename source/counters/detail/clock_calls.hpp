// ============================================================================
// The clock-call seam the shipped clock provider's raw read runs through
// (specs/055 convergence T079, specs/012 SG-CNT-COLLECTION-064.2).
//
// `clock_gettime` answers from the vDSO on Linux, so no test can see the
// read through a syscall-count surface. The seam is one function pointer
// whose default is the real call: a test installs a counting wrapper that
// delegates to `clock_gettime`, drives one sample, and holds the count
// against zero. The seam changes no behavior on a host: the default is
// the call the code issued before.
// ============================================================================

#ifndef SG_COUNTERS_DETAIL_CLOCK_CALLS_HPP
#define SG_COUNTERS_DETAIL_CLOCK_CALLS_HPP

#include <ctime>

namespace sg::counters::detail
{

using ClockReadFn = int (*)(clockid_t, timespec*);

/// The one slot the install and the call site read.
[[nodiscard]] inline auto clockReadSlot() noexcept -> ClockReadFn&
{
  static ClockReadFn read = &::clock_gettime;
  return read;
}

/// The installed clock read, the real `clock_gettime` by default.
[[nodiscard]] inline auto clockRead() noexcept -> ClockReadFn
{
  return clockReadSlot();
}

/// Installs `read` as the clock read; a null pointer restores the real
/// call, the clear shape the kernel-call seam uses.
inline auto installClockRead(const ClockReadFn read) noexcept -> void
{
  clockReadSlot() = read == nullptr ? &::clock_gettime : read;
}

}  // namespace sg::counters::detail

#endif
