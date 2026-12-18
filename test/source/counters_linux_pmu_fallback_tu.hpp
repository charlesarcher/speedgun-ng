#pragma once

#include <cstdint>

#include <linux/perf_event.h>

namespace sg::counters::detail
{
auto setRawFixture(perf_event_mmap_page* page, int mode) -> void;
auto clearRawFixture() -> void;
auto rawCallCount() -> int;
}  // namespace sg::counters::detail
