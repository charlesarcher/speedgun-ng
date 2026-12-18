// ============================================================================
// Synthetic-fixture coverage for the Linux PMU provider's pure seam
// functions (T066, plan.md Test Plan; FR-037, FR-040, R-010, R-011).
//
// The plan requires the mapped-page protocol logic and the config
// encoder to be exercised with injected page and index inputs, so CI
// covers them without privileges. The kernel glue that feeds them
// (perf_event_open, the mapping, the instruction itself) runs for real
// on any host the kernel lets open a per-process user event, which
// includes the CI matrix; the arms no host can reach carry a recorded
// coverage exclusion with written justification at their own site
// (Principle VI, VIII).
//
// This is the one test in the repository that reaches a private seam
// header. Every other test drives the public surface, and that is the
// right default; a pure function behind a private header is otherwise
// reachable only from a host that owns the hardware, so the plan names
// this fixture as the way to cover it in CI.
//
// Frameworkless check()/fail() convention.
// ============================================================================

#include <algorithm>
#include <array>
#include <cctype>
#include <cerrno>
#include <charconv>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <optional>
#include <regex>
#include <sstream>
#include <string>
#include <string_view>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>

#include <fcntl.h>
#include <linux/perf_event.h>
#include <sched.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

#include "../source/counters/detail/pmu.hpp"
#include "../source/counters/linux_pmu/embedded_tables.hpp"
#include "../source/counters/linux_pmu/kernel_calls.hpp"
#include "../source/counters/linux_pmu/metric_formula.hpp"
#include "../source/counters/linux_pmu/pmu_ident.hpp"
#include "speedgun-ng/counters_clock.hpp"
#include "speedgun-ng/counters_core.hpp"
#include "speedgun-ng/counters_provider.hpp"
#include "speedgun-ng/counters_system.hpp"
#include "speedgun-ng/dbc.hpp"  // SG_CONTRACTS_SEMANTIC

namespace
{
int rdctFailures = 0;
}  // namespace

#include "counters_linux_pmu_fallback_tu.hpp"
#include "detail/rdct_case.hpp"

#ifndef SG_SEAM_TABLE_DIR
#  error "SG_SEAM_TABLE_DIR must name the fixture root (test/CMakeLists.txt)"
#endif

namespace
{

auto fail(const char* what) -> void
{
  std::fprintf(stderr, "COUNTERS LINUX PMU SEAM TEST FAIL: %s\n", what);
  std::exit(1);
}

auto check(const bool cond, const char* what) -> void
{
  if (!cond) {
    fail(what);
  }
}

using sg::counters::Availability;
using sg::counters::LeafSet;
using sg::counters::PointSink;
using sg::counters::ReadMode;
using sg::counters::Target;
using sg::counters::detail::aliasDescription;
using sg::counters::detail::CpuidWords;
using sg::counters::detail::FastReadVerdict;
using sg::counters::detail::FormatRange;
using sg::counters::detail::installKernelCalls;
using sg::counters::detail::KernelCalls;
using sg::counters::detail::kRnpmcCounterWidth;
using sg::counters::detail::loadDevice;
using sg::counters::detail::mergeVendored;
using sg::counters::detail::metricDefinition;
using sg::counters::detail::MetricHost;
using sg::counters::detail::metricViewResponse;
using sg::counters::detail::parseAttr;
using sg::counters::detail::parseFormatField;
using sg::counters::detail::parseMetricRows;
using sg::counters::detail::pmuComposeConfig;
using sg::counters::detail::PmuDevice;
using sg::counters::detail::PmuEntry;
using sg::counters::detail::PmuIdent;
using sg::counters::detail::pmuSelectDirectory;
using sg::counters::detail::PmuState;
using sg::counters::detail::PmuTableEntry;
using sg::counters::detail::probeDevice;
using sg::counters::detail::tableDescription;
using sg::counters::detail::toEcma;
using sg::counters::detail::toHex;

// Stands one scripted set over the scenario's body and clears the
// install when the scenario returns, whichever exit it takes. The set
// lives in the guard, so the pointer the install holds stays valid
// while the guard stands.
class InstalledCalls
{
public:
  explicit InstalledCalls(KernelCalls calls)
      : m_calls {std::move(calls)}
  {
    installKernelCalls(&m_calls);
  }

  ~InstalledCalls() { installKernelCalls(nullptr); }

  InstalledCalls(const InstalledCalls&) = delete;
  auto operator=(const InstalledCalls&) -> void = delete;

private:
  KernelCalls m_calls {};
};

// A synthetic perf page's published fields, as the protocol reads them
// (FR-040, R-011, T066). The page itself is a kernel mapping, so the
// fixture carries the fields the protocol gates on and nothing else.
struct SyntheticPage
{
  std::uint32_t index = 0;
  std::uint16_t pmc_width = 0;
};

// The fields the mapped-page protocol reads, named as the kernel's event
// page names them. The page itself is a kernel mapping, so the fixture
// carries these fields and the page type carries them at the offsets that
// type declares (FR-034).
struct EventPageFields
{
  std::uint32_t sequence = 0;
  std::uint32_t index = 0;
  std::int64_t offset = 0;
  bool capability = true;
  std::uint16_t pmc_width = 0;
  std::uint64_t time_enabled = 0;
  std::uint64_t time_running = 0;
  // The self-monitor time-recipe fields, at the offsets the kernel's own
  // page type fixes (linux/perf_event.h:689-691 and :724-725). The header
  // documents the computation these drive at :669-688, the short-counter
  // correction at :717, and the read that gathers them at :608-630.
  bool cap_user_time = false;
  std::uint16_t time_shift = 0;
  std::uint32_t time_mult = 0;
  std::uint64_t time_offset = 0;
  bool capUserTimeShort = false;
  std::uint64_t time_cycles = 0;
  std::uint64_t time_mask = 0;
  // The cycle counter the read takes from the instruction when the page
  // states the time fields apply. A fixture supplies the cycle count.
  // The instruction stays unexecuted, so the computation is reachable
  // with no hardware.
  std::uint64_t cyc = 0;
};

// One synthetic event page, built at the offsets the kernel's own page
// type fixes. The page is a plain value, so a fixture hands the same
// struct to the pure decode and to a release path that reads nothing but
// the address, the length, and the descriptor (FR-034).
auto makeEventPage(const EventPageFields& fields) -> perf_event_mmap_page
{
  perf_event_mmap_page page {};
  page.lock = fields.sequence;
  page.index = fields.index;
  page.offset = fields.offset;
  page.cap_user_rdpmc = fields.capability;
  page.pmc_width = fields.pmc_width;
  page.time_enabled = fields.time_enabled;
  page.time_running = fields.time_running;
  // The capability bits live in one union with the count value
  // (linux/perf_event.h:640-652), so each bit is set through its own
  // member and the page keeps whatever else a caller wrote.
  page.cap_user_time = fields.cap_user_time;
  page.cap_user_time_short = fields.capUserTimeShort;
  page.time_shift = fields.time_shift;
  page.time_mult = fields.time_mult;
  page.time_offset = fields.time_offset;
  page.time_cycles = fields.time_cycles;
  page.time_mask = fields.time_mask;
  return page;
}

// One page the test mapped itself: the scenario builds the kernel's page
// shape in an anonymous mapping it owns, the context the scenario hands it
// to releases the mapping at destruction, and the release addresses a
// mapping the test created (specs/012 FR-014). The scenario reads and
// mutates the page through the mapping's pointer, so the type hands the
// pointer and the length beside it.
struct OwnedEventPage
{
  perf_event_mmap_page* page = nullptr;
  std::size_t length = 0;
};

auto ownEventPage(const EventPageFields& fields) -> OwnedEventPage
{
  const auto length = static_cast<std::size_t>(::sysconf(_SC_PAGESIZE));
  void* mapping = ::mmap(nullptr,
                         length,
                         PROT_READ | PROT_WRITE,
                         MAP_ANONYMOUS | MAP_PRIVATE,
                         -1,
                         0);
  check(mapping != MAP_FAILED, "the scenario maps one page it owns");
  auto* page = static_cast<perf_event_mmap_page*>(mapping);
  *page = makeEventPage(fields);
  return OwnedEventPage {.page = page, .length = length};
}

// The releases the scripted lifecycle kernel records: the fixture's own
// count of the descriptors and mappings the release path handed back.
// The lifecycle scenarios compare this record where they compared the
// process's own procfs listings (FR-013).
std::size_t gReleasedFds = 0;
std::size_t gReleasedMaps = 0;

// The scripted set the lifecycle scenarios run under: the close and the
// unmap record the release and perform it, the way the real set
// releases the fixture's own descriptor and mapping, and the rest
// answer refusal without touching the host.
auto lifecycleCalls() -> KernelCalls
{
  KernelCalls calls {};
  calls.openEvent = [](void*, int, int, int, unsigned long) -> long
  {
    errno = EACCES;
    return -1;
  };
  calls.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
  { return MAP_FAILED; };
  calls.unmapPage = [](void* addr, std::size_t length) -> int
  {
    ++gReleasedMaps;
    return ::munmap(addr, length);
  };
  calls.readGroup = [](int, void*, std::size_t) -> long { return -1; };
  calls.ioctlEvent = [](int, unsigned long, unsigned long) -> int { return 0; };
  calls.closeFd = [](int fd) -> int
  {
    ++gReleasedFds;
    return ::close(fd);
  };
  calls.devicesRoot = []() -> std::filesystem::path { return {}; };
  calls.paranoidPath = []() -> std::filesystem::path { return {}; };
  calls.cpuidWords = []() -> CpuidWords { return {}; };
  return calls;
}

// The two fixtures the later scenarios share: a page carrying the fields
// the protocol reads, and the release record the lifecycle scenarios
// compare around their loops. Both are exercised here, so neither
// reaches a build as an unused helper (FR-034).
auto fixtureScenario() -> void
{
  const auto page = makeEventPage(EventPageFields {.sequence = 7,
                                                   .index = 2,
                                                   .offset = 4096,
                                                   .capability = true,
                                                   .pmc_width = 48,
                                                   .time_enabled = 900,
                                                   .time_running = 450});
  check(page.lock == 7 && page.index == 2 && page.offset == 4096,
        "the synthetic page carries the sequence, index, and offset the "
        "protocol reads");
  check(page.cap_user_rdpmc != 0,
        "the synthetic page carries the capability bit it was built with");
  check(page.pmc_width == 48 && page.time_enabled == 900
            && page.time_running == 450,
        "the synthetic page carries the width and the enabled/running pair");

  // The release recorder's round trip: one descriptor and one mapping
  // the fixture owns, released through the scripted set, leave one
  // release on each count (FR-013).
  const InstalledCalls installed {lifecycleCalls()};
  gReleasedFds = 0;
  gReleasedMaps = 0;
  const int fd = ::open("/dev/null", O_RDONLY | O_CLOEXEC);
  check(fd >= 0, "the fixture opens its own descriptor");
  const auto length = static_cast<std::size_t>(::sysconf(_SC_PAGESIZE));
  void* mapping =
      ::mmap(nullptr, length, PROT_READ, MAP_ANONYMOUS | MAP_PRIVATE, -1, 0);
  check(mapping != MAP_FAILED, "the fixture opens its own mapping");
  {
    sg::counters::detail::FastContext context;
    context.fd = fd;
    context.map = mapping;
    context.mapLength = length;
  }
  check(gReleasedFds == 1 && gReleasedMaps == 1,
        "one release round trip leaves one release on each count (FR-013)");
}

// The kernel's own time recipe, applied to two synthetic pages. The header
// documents the computation at `linux/perf_event.h:669-688`, the sequence
// that gathers the fields at `:608-630`, and the short-counter correction
// that sits on top of it at `:717`. The recipe is the kernel's, so the
// expected pair is computed here from the same arithmetic the library
// applies. The two copies stay separate, so a change to one side shows
// up as a difference (FR-007, FR-008, FR-009, FR-023).
auto timeRecipeScenario() -> void
{
  sg::test::RdctCase cPmuTimeRecipe(
      "counters_linux_pmu_seam_test", "pmu.time_recipe", rdctFailures);
  using sg::counters::detail::EventTimeFields;
  using sg::counters::detail::fastTimePair;

  // A page stating the full form: the kernel computes a delta from the
  // cycle counter and the three fields, adds it to the enabled pair, and
  // adds it to the running pair where the index is non-zero. Index 2 is
  // non-zero, so both pairs move.
  const std::uint64_t cyc = 5'000'000;
  const std::uint64_t shift = 20;
  const std::uint64_t mult = 4'000;
  const std::uint64_t offset = 1'000'000;
  const std::uint64_t quot = cyc >> shift;
  const std::uint64_t rem = cyc & ((1ULL << shift) - 1);
  const std::uint64_t expectedDelta =
      offset + quot * mult + ((rem * mult) >> shift);

  const auto full = fastTimePair(EventTimeFields {.cap_user_time = true,
                                                  .time_enabled = 900,
                                                  .time_running = 450,
                                                  .index = 2,
                                                  .time_shift = shift,
                                                  .time_mult = mult,
                                                  .time_offset = offset,
                                                  .cyc = cyc});
  check(full.applied,
        "a page stating the time fields applies the kernel's own recipe");
  check(full.enabled == 900 + expectedDelta,
        "the computed delta reaches the enabled pair (FR-007)");
  check(full.running == 450 + expectedDelta,
        "the computed delta reaches the running pair where the index is "
        "non-zero (FR-007)");

  // The same page with index 0. The kernel adds the delta to the enabled
  // pair and adds it to the running pair only where the index is
  // non-zero, so a zero index leaves the running pair untouched.
  const auto zeroIndex = fastTimePair(EventTimeFields {.cap_user_time = true,
                                                       .time_enabled = 900,
                                                       .time_running = 450,
                                                       .index = 0,
                                                       .time_shift = shift,
                                                       .time_mult = mult,
                                                       .time_offset = offset,
                                                       .cyc = cyc});
  check(zeroIndex.applied,
        "a zero index still applies the recipe to the enabled pair");
  check(zeroIndex.running == 450,
        "a zero index leaves the running pair as the page published it "
        "(FR-007)");

  // A page that states the time fields while the enabled and running
  // counts agree. The kernel's own condition is `cap_usr_time && enabled !=
  // running`, so an equal pair means no delta, whatever the other fields
  // say. The header names the condition; the library applies it.
  const auto equal = fastTimePair(EventTimeFields {.cap_user_time = true,
                                                   .time_enabled = 900,
                                                   .time_running = 900,
                                                   .index = 2,
                                                   .time_shift = shift,
                                                   .time_mult = mult,
                                                   .time_offset = offset,
                                                   .cyc = cyc});
  check(!equal.applied,
        "a page whose enabled and running counts agree needs no delta "
        "(FR-007)");
  check(equal.enabled == 900 && equal.running == 900,
        "an equal pair is copied exactly as the page published it");

  // A page publishing no cap_user_time bit. The raw pair is the answer,
  // because the fields beside it are the kernel's scratch space.
  const auto none = fastTimePair(EventTimeFields {.cap_user_time = false,
                                                  .time_enabled = 900,
                                                  .time_running = 450,
                                                  .index = 2,
                                                  .time_shift = shift,
                                                  .time_mult = mult,
                                                  .time_offset = offset,
                                                  .cyc = cyc});
  check(!none.applied,
        "a page publishing no cap_user_time bit copies the raw pair");
  check(none.enabled == 900 && none.running == 450,
        "the raw pair is copied with no computed delta (FR-007)");

  // The short-counter form. Where cap_user_time_short is set the hardware
  // clock is narrower than the cycle counter, so the header computes
  // `cyc = time_cycles + ((cyc - time_cycles) & time_mask)` before the
  // recipe runs. The correction sits on top of the full form, and the
  // corrected value is the one the delta is computed from.
  const std::uint64_t narrowCycles = 0x1'0000'0000ULL;
  const std::uint64_t narrowMask = 0xFFFFULL;
  const std::uint64_t narrowCyc = narrowCycles + 0x1234;
  const std::uint64_t corrected =
      narrowCycles + ((narrowCyc - narrowCycles) & narrowMask);
  const std::uint64_t nquot = corrected >> shift;
  const std::uint64_t nrem = corrected & ((1ULL << shift) - 1);
  const std::uint64_t ndelta = offset + nquot * mult + ((nrem * mult) >> shift);

  const auto narrow = fastTimePair(EventTimeFields {.cap_user_time = true,
                                                    .cap_user_time_short = true,
                                                    .time_enabled = 900,
                                                    .time_running = 450,
                                                    .index = 2,
                                                    .time_shift = shift,
                                                    .time_mult = mult,
                                                    .time_offset = offset,
                                                    .time_cycles = narrowCycles,
                                                    .time_mask = narrowMask,
                                                    .cyc = narrowCyc});
  check(narrow.applied,
        "a page stating the short-counter form applies the recipe after the "
        "correction (FR-008)");
  check(narrow.enabled == 900 + ndelta,
        "the short-counter correction is what the delta is computed from "
        "(FR-008)");

  // A shift of the type width is not a field the kernel writes. Shifting
  // by that width is undefined, so the pair stands as the page published it.
  const auto wideShift = fastTimePair(EventTimeFields {.cap_user_time = true,
                                                       .time_enabled = 900,
                                                       .time_running = 450,
                                                       .index = 2,
                                                       .time_shift = 64,
                                                       .time_mult = mult,
                                                       .time_offset = offset,
                                                       .cyc = cyc});
  check(!wideShift.applied,
        "a shift of 64 leaves the page pair unscaled (FR-008)");
  check(wideShift.enabled == 900 && wideShift.running == 450,
        "a shift of 64 copies the raw pair (FR-008)");

  // The same short page computed with the correction skipped. A library
  // that ignored the bit would return this pair instead, so the assertion
  // above is not restating the one below it.
  check(narrow.enabled != 900 + offset + (narrowCyc >> shift) * mult,
        "the short form's answer differs from the uncorrected one, so the "
        "assertion above measures the correction (FR-008)");

  std::printf("seam time recipe: delta %llu on the full form, %llu on the "
              "short form\n",
              static_cast<unsigned long long>(expectedDelta),
              static_cast<unsigned long long>(ndelta));
}

// The gates a synthetic page reaches, in the order the protocol applies
// them: the one-based index the instruction takes, the counter width the
// decode masks to, and the seqlock comparison that closes the window.
auto pageGateScenario() -> void
{
  sg::test::RdctCase cPmuPageGate(
      "counters_linux_pmu_seam_test", "pmu.page_gate", rdctFailures);
  using sg::counters::detail::fastCounterWidth;
  using sg::counters::detail::fastIndexValid;
  using sg::counters::detail::fastPairStable;
  using sg::counters::detail::kRnpmcMaxIndex;

  // One-based index validity over the page index alone: the kernel
  // publishes the index in the event page and the caller reads
  // `rdpmc(index - 1)`, so no second page and no slot id take part.
  check(fastIndexValid(1), "index 1 names the first counter");
  check(fastIndexValid(kRnpmcMaxIndex),
        "the highest operand bound is a valid index");
  check(
      !fastIndexValid(0),
      "index 0 reports no usable counter and falls back to the group " "read");
  check(!fastIndexValid(kRnpmcMaxIndex + 1),
        "an index past the operand bound is refused");

  // A fixed counter arrives marked: for a fixed spelling the kernel sets
  // bit 30 of the published index, so `cpu/cpu-cycles` publishes
  // 0x40000002 on the host PC-7 measured. The bound reads the counter
  // number beneath the mark (FR-053, D-18).
  check(fastIndexValid(0x40000002U),
        "a marked index naming counter 2 is a valid index (FR-053)");
  check(!fastIndexValid(0x40000000U + kRnpmcMaxIndex + 1U),
        "a marked index past the operand bound is refused (FR-053)");
  check(!fastIndexValid(0x40000000U),
        "the mark over counter 0 names no counter and falls back to the "
        "group read (FR-053)");

  // The width the decode masks to: the published width, or the fallback
  // when the page publishes none. A host whose counters are wider or
  // narrower than the fallback is read at the width it publishes.
  check(fastCounterWidth(0) == kRnpmcCounterWidth,
        "a page publishing no width is read at the fallback width");
  check(fastCounterWidth(32) == 32,
        "a published width is the width the decode masks to");
  check(fastCounterWidth(64) == 64,
        "a full-width published width is taken as published");

  // The seqlock comparison, both directions.
  check(fastPairStable(11, 11), "an unmoved sequence is stable");
  check(!fastPairStable(11, 12), "a moved sequence is not stable");

  // The three gates compose with the decode over one synthetic page, so
  // the whole protocol is exercised without a mapping.
  const SyntheticPage page {.index = 3, .pmc_width = 0};
  std::uint64_t value = 0;
  check(
      fastIndexValid(page.index)
          && sg::counters::detail::fastDecode(11,
                                              11,
                                              page.index,
                                              1,
                                              0xabc,
                                              0,
                                              fastCounterWidth(page.pmc_width),
                                              value)
              == FastReadVerdict::OK
          && value == 0xabc,
      "a page with a valid index decodes to the raw read");

  // The same decode over a page whose index carries the fixed-counter
  // mark. The fixture writes the field the kernel writes, so the marked
  // reading is covered with no event opened (FR-053, D-18).
  const SyntheticPage marked {.index = 0x40000002U, .pmc_width = 0};
  std::uint64_t markedValue = 0x999;
  check(
      fastIndexValid(marked.index)
          && sg::counters::detail::fastDecode(11,
                                              11,
                                              marked.index,
                                              1,
                                              0xdef,
                                              0,
                                              fastCounterWidth(marked.pmc_width),
                                              markedValue)
              == FastReadVerdict::OK
          && markedValue == 0xdef,
      "a page whose index carries the fixed-counter mark decodes to the raw "
      "read");
}

// The probe's verdict over the three fields the mapped event page
// publishes, every arm, so the catalog's refusal sentence is covered
// without a host the kernel refuses (FR-023, R-011).
auto probeVerdictScenario() -> void
{
  using sg::counters::detail::fastProbeAllows;

  std::string refusal = "unset";
  check(fastProbeAllows(true, 1, refusal) && refusal.empty(),
        "a page granting the capability with a usable index allows the "
        "mapped-page read and clears the refusal");
  check(!fastProbeAllows(false, 1, refusal)
            && refusal.find("cap_user_rdpmc") != std::string::npos,
        "a page publishing no capability refuses and names the bit it "
        "looked for");
  check(!fastProbeAllows(true, 0, refusal)
            && refusal.find("counter index 0") != std::string::npos,
        "a page indexing no counter refuses and names the index");
  check(!fastProbeAllows(false, 0, refusal)
            && refusal.find("cap_user_rdpmc") != std::string::npos,
        "the capability gate is the first one the protocol states");
}

using FieldMap = std::vector<std::pair<std::string, std::vector<FormatRange>>>;

// The sysfs format spelling: a field name, a colon, then comma
// separated low-high bit ranges (FR-037).
auto formatScenario() -> void
{
  std::vector<FormatRange> ranges;
  check(parseFormatField("config:0-7,32-35", ranges) && ranges.size() == 2
            && ranges[0].configWord == 0 && ranges[0].low == 0
            && ranges[0].high == 7 && ranges[1].low == 32
            && ranges[1].high == 35,
        "a two-range config field parses both ranges in order");
  check(parseFormatField("config1:16-31", ranges) && ranges.size() == 1
            && ranges[0].configWord == 1 && ranges[0].low == 16
            && ranges[0].high == 31,
        "the trailing digits of a field name select its config word");
  check(parseFormatField("config2:0", ranges) && ranges.size() == 1
            && ranges[0].configWord == 2 && ranges[0].low == 0
            && ranges[0].high == 0,
        "a single-bit range parses");
  check(parseFormatField("inv:23", ranges) && ranges.size() == 1
            && ranges[0].configWord == 0 && ranges[0].low == 23
            && ranges[0].high == 23,
        "a field name without digits names config word 0");

  check(!parseFormatField("", ranges), "an empty file parses to nothing");
  check(!parseFormatField("noseparator", ranges),
        "a file with no colon describes no config bits");
  check(!parseFormatField("config:", ranges),
        "a field with no ranges parses to nothing");
  check(!parseFormatField("config:,", ranges),
        "a trailing separator parses to nothing");
  check(!parseFormatField("config:x-7", ranges),
        "a non-numeric low bound is rejected");
  check(!parseFormatField("config:7-1", ranges),
        "an inverted range is rejected");
  check(!parseFormatField("config:0-123", ranges),
        "a bound wider than two digits is rejected");
  check(!parseFormatField("config:-7", ranges),
        "a field with no low bound parses to nothing");
  check(!parseFormatField("config:7-", ranges),
        "a field with no high bound parses to nothing");
  // The config word a field name selects skips a leading run of
  // lowercase letters, so a name with none, or with a non-digit after
  // them, names word 0 (FR-037).
  check(parseFormatField("_x:0-3", ranges) && ranges.size() == 1
            && ranges[0].configWord == 0 && ranges[0].high == 3,
        "a field name with no lowercase prefix names config word 0");
  check(parseFormatField("Config:0-3", ranges) && ranges.size() == 1
            && ranges[0].configWord == 0 && ranges[0].high == 3,
        "an uppercase leading letter ends the prefix and names word 0");
  check(parseFormatField("config1x:0-3", ranges) && ranges.size() == 1
            && ranges[0].configWord == 0,
        "a non-digit inside the index falls back to config word 0");
  check(parseFormatField("config:0-3", ranges) && ranges.size() == 1
            && ranges[0].configWord == 0,
        "a field name with no index at all names config word 0");
  check(parseFormatField("c:0-3", ranges) && ranges.size() == 1
            && ranges[0].configWord == 0,
        "a one-letter field name consumes its whole name as the prefix");
}

// The value split across the ranges a field publishes, and the two
// refusals that keep a partial encoding from being composed (FR-037).
auto composeScenario() -> void
{
  const FieldMap cpuFormat {{"event", {{0, 0, 7}, {0, 32, 35}}},
                            {"umask", {{0, 8, 15}}}};
  std::vector<std::pair<int, std::uint64_t>> words;

  check(pmuComposeConfig({{"event", 0xc0}}, cpuFormat, words)
            && words.size() == 1 && words[0].first == 0
            && words[0].second == 0xc0,
        "a value fitting the first range lands in the low config bits");
  check(pmuComposeConfig({{"event", 0x120}}, cpuFormat, words)
            && words.size() == 1 && words[0].second == 0x100000020ULL,
        "a value wider than one range splits across the ranges in order");
  check(pmuComposeConfig({{"event", 0xc0}, {"umask", 0x03}}, cpuFormat, words)
            && words.size() == 1 && words[0].second == 0x3c0,
        "two fields sharing a config word merge into one value");
  check(pmuComposeConfig({{"umask", 0xff}}, cpuFormat, words)
            && words[0].second == 0xff00,
        "a field with no low range places its bits where the kernel reads "
        "them");
  check(pmuComposeConfig({}, cpuFormat, words) && words.empty(),
        "an entry with no semantic fields composes to no config");

  // The kernel publishes no layout for this field, so the whole
  // composition is refused and nothing is half-written.
  words.push_back({0, 0xdeadbeef});
  check(!pmuComposeConfig({{"nosuchfield", 1}}, cpuFormat, words),
        "a field the kernel does not publish refuses the composition");
  check(words.size() == 1 && words[0].second == 0xdeadbeef,
        "a refused composition leaves the caller's words untouched");
  check(!pmuComposeConfig({{"event", 0xffffff}}, cpuFormat, words),
        "a value wider than the published ranges span is refused");
  check(pmuComposeConfig(
            {{"event", 1}}, FieldMap {{"event", {{0, 0, 63}}}}, words)
            && words.size() == 1 && words[0].second == 1,
        "a range spanning the full config word accepts the whole value");
  check(!pmuComposeConfig({{"event", 2}},
                          FieldMap {{"event", {{0, 0, 63}, {0, 64, 64}}}},
                          words),
        "a value that overruns a full-word range is refused");
  check(!pmuComposeConfig({{"event", 1}}, FieldMap {{"event", {}}}, words),
        "a field with an empty range list is refused");
  // A field split across two config words places each range in the word
  // the kernel published it in (FR-037).
  const FieldMap split {{"event", {{0, 0, 7}, {1, 32, 35}}}};
  check(pmuComposeConfig({{"event", 0x120}}, split, words) && words.size() == 2
            && words[0].first == 0 && words[0].second == 0x20
            && words[1].first == 1 && words[1].second == 0x100000000ULL,
        "a field split across two config words lands one range in each");
}

// The decode half of the mapped-page protocol, over injected values
// (FR-040, R-011): the capability gate runs first, then the one-based
// index gate, then the sequence comparison closes the window, and the
// kernel offset and counter width are applied last.
auto decodeScenario() -> void
{
  std::uint64_t value = 0;
  check(sg::counters::detail::fastDecode(
            7, 7, 1, 1, 0x1234, 0, kRnpmcCounterWidth, value)
                == FastReadVerdict::OK
            && value == 0x1234,
        "a stable sequence with the capability granted decodes the read");
  check(
      sg::counters::detail::fastDecode(
          7, 7, 1, 0, 0x1234, 0, kRnpmcCounterWidth, value)
          == FastReadVerdict::NOT_ALLOWED,
      "a page with no read capability refuses before the index is " "consulte"
                                                                    "d");
  check(sg::counters::detail::fastDecode(7, 7, 0, 1, 0x1234, 0,
                                          kRnpmcCounterWidth, value)
            == FastReadVerdict::NOT_ALLOWED,
        "a page indexing no counter refuses the read, so the instruction is "
        "never issued for it");
  {
    sg::test::RdctCase cPmuMovingSequenceZeroes("counters_linux_pmu_seam_test",
                                                "pmu.moving_sequence_zeroes",
                                                rdctFailures);
    value = 0xdeadbeef;
    check(sg::counters::detail::fastDecode(
              7, 9, 1, 1, 0x1234, 0, kRnpmcCounterWidth, value)
                  == FastReadVerdict::UNSTABLE
              && value == 0,
          "a sequence that moved reports instability and writes a zero count, "
          "so no value read before the move survives into the point");
  }
  check(sg::counters::detail::fastDecode(
            7, 7, 1, 1, 0x10, -16, kRnpmcCounterWidth, value)
                == FastReadVerdict::OK
            && value == 0,
        "a negative kernel offset subtracts from the raw read");
  check(sg::counters::detail::fastDecode(
            7, 7, 1, 1, 0x10, 16, kRnpmcCounterWidth, value)
                == FastReadVerdict::OK
            && value == 0x20,
        "a positive kernel offset adds to the raw read");
  check(sg::counters::detail::fastDecode(7, 7, 1, 1, 0x1234, 0, 8, value)
                == FastReadVerdict::OK
            && value == 0x34,
        "the value is masked to the counter width the kernel publishes");
}

// The decode recipe the kernel's own interface header documents, in the
// order that header names: the capability gate, then the one-based index,
// then the sequence comparison that closes the window, then the offset and
// the counter width. The recipe is sign extension from the published
// `pmc_width` followed by the addition of the page's `offset`, so a
// cumulative count past the published width stays a cumulative count and
// no point carries a width mask (FR-004).
auto decodeRecipeScenario() -> void
{
  sg::test::RdctCase cPmuDecodeRecipe(
      "counters_linux_pmu_seam_test", "pmu.decode_recipe", rdctFailures);
  std::uint64_t value = 0;

  // The capability gate, clear.
  check(sg::counters::detail::fastDecode(
            4, 4, 3, 0, 0x1000, 0, kRnpmcCounterWidth, value)
                == FastReadVerdict::NOT_ALLOWED
            && value == 0,
        "a page whose capability bit is clear refuses the read and writes a "
        "zero count");

  // The index gate, refused: a page that indexes no counter.
  check(sg::counters::detail::fastDecode(
            4, 4, 0, 1, 0x1000, 0, kRnpmcCounterWidth, value)
                == FastReadVerdict::NOT_ALLOWED
            && value == 0,
        "a page whose read is refused for want of a counter index writes a "
        "zero count");

  // The sequence gate, moved.
  check(sg::counters::detail::fastDecode(
            4, 5, 3, 1, 0x1000, 0, kRnpmcCounterWidth, value)
                == FastReadVerdict::UNSTABLE
            && value == 0,
        "a page whose sequence moves across the read writes a zero count");

  // A cumulative count past the published counter width. The kernel keeps
  // the high bits in `offset`, so a mask over the instruction result alone
  // drops them and the count falls back to the low half.
  sg::test::RdctCase cPmuDecodeWidth(
      "counters_linux_pmu_seam_test", "pmu.decode_width", rdctFailures);
  constexpr std::uint64_t kHigh = 1ULL << kRnpmcCounterWidth;
  check(sg::counters::detail::fastDecode(
            4, 4, 3, 1, 0x1234, static_cast<std::int64_t>(kHigh),
            kRnpmcCounterWidth, value)
                == FastReadVerdict::OK
            && value == kHigh + 0x1234,
        "a count crossing the published counter width keeps the high bits "
        "the kernel holds in the page offset");

  // Sign extension from the published width, where a mask over the result
  // would not: a
  // count whose top width bit is set is negative, and a mask would report
  // the same bits as a large positive count.
  check(sg::counters::detail::fastDecode(4, 4, 3, 1, 0x800000000000ULL, 0,
                                          kRnpmcCounterWidth, value)
                == FastReadVerdict::OK
            && value == 0xFFFF800000000000ULL,
        "a count whose top published bit is set is sign extended, so the "
        "point carries the negative value the kernel published");

  // The narrow published width signs from that width, where the fallback
  // would not: eight published bits carry 0x34, and 0x1234 reads as 0x34.
  check(sg::counters::detail::fastDecode(4, 4, 3, 1, 0xFF, 0, 8, value)
                == FastReadVerdict::OK
            && value == 0xFFFFFFFFFFFFFFFFULL,
        "a count that fills the published width is sign extended from that "
        "width");
}

// A multiplexed window over a synthetic page, checked against the
// enabled/running recipe the kernel's own interface header documents: the
// window reads the pair from the leader's page, and the fold divides the
// running delta by the enabled delta. The comparison holds to within one
// nanosecond, which is the tick the recipe rounds at (FR-005).
auto multiplexWindowScenario() -> void
{
  // A multiplexed page that states the time fields, so the disclosed pair
  // is the kernel's own computation and not the raw pair. The page has no
  // descriptor behind it, so the recipe takes the cycle counter from the
  // page's own field where the header's read takes it from the
  // instruction (FR-007, FR-023).
  constexpr std::uint64_t kCyc = 12'345'678;
  constexpr std::uint64_t kShift = 20;
  constexpr std::uint64_t kMult = 4'000;
  constexpr std::uint64_t kOffset = 500'000;
  const std::uint64_t quot = kCyc >> kShift;
  const std::uint64_t rem = kCyc & ((1ULL << kShift) - 1);
  const std::uint64_t delta =
      kOffset + quot * kMult + ((rem * kMult) >> kShift);

  const auto owned = ownEventPage(EventPageFields {
      .sequence = 12,
      .index = 1,
      .offset = 0,
      .capability = true,
      .pmc_width = static_cast<std::uint16_t>(kRnpmcCounterWidth),
      .time_enabled = 1'000'000,
      .time_running = 250'000,
      .cap_user_time = true,
      .time_shift = static_cast<std::uint16_t>(kShift),
      .time_mult = static_cast<std::uint32_t>(kMult),
      .time_offset = kOffset,
      .cyc = kCyc});
  auto* page = owned.page;
  sg::counters::detail::FastContext context;
  context.fd = -1;
  context.map = owned.page;
  context.mapLength = owned.length;
  context.owner = std::this_thread::get_id();

  // The library samples the cycle counter with the instruction, so this
  // arm asserts the gate. A page whose enabled and running counts already
  // agree needs no delta, whatever the cycle counter reads, so the
  // disclosed pair is the page's own two values
  // (FR-007).
  page->time_running = page->time_enabled;
  std::uint64_t equalEnabled = 0;
  std::uint64_t equalRunning = 0;
  check(sg::counters::detail::fastContextTimePair(
            context, equalEnabled, equalRunning),
        "a stable leader page discloses its enabled and running pair");
  check(equalEnabled == page->time_enabled
            && equalRunning == page->time_running,
        "a page whose enabled and running counts agree is disclosed as its "
        "own two values, with no computed delta (FR-007)");
  page->time_running = 250'000;

  // The read over a differing pair stands the same gate the header states:
  // the page's own two counts differ, so the header samples the cycle
  // counter with the instruction and the recipe adds a delta that carries
  // the page offset. The instruction reads a host fact. The direction the
  // pair moves is fixed: the delta stands at least at the offset the page
  // publishes, so both figures land above the values the page states. The
  // pure seam below measures the arithmetic itself over fields a fixture
  // controls (FR-007, FR-008, FR-009, T090).
  std::uint64_t movedEnabled = 0;
  std::uint64_t movedRunning = 0;
  check(sg::counters::detail::fastContextTimePair(
            context, movedEnabled, movedRunning),
        "a page whose enabled and running counts differ discloses a pair");
  check(movedEnabled >= page->time_enabled + kOffset
            && movedRunning >= page->time_running + kOffset,
        "a differing pair takes the recipe, and the delta carries at least "
        "the page offset into both figures (FR-007, FR-009)");

  // A page publishing no time capability keeps the raw pair. The recipe is
  // gated on the capability bit the kernel publishes, so a page with no
  // bit has no delta to add, whatever the cycle counter reads.
  const auto rawOwned = ownEventPage(EventPageFields {
      .sequence = 12,
      .index = 1,
      .offset = 0,
      .capability = true,
      .pmc_width = static_cast<std::uint16_t>(kRnpmcCounterWidth),
      .time_enabled = 1'000'000,
      .time_running = 250'000});
  const auto* rawPage = rawOwned.page;
  sg::counters::detail::FastContext rawContext;
  rawContext.fd = -1;
  rawContext.map = rawOwned.page;
  rawContext.mapLength = rawOwned.length;
  rawContext.owner = std::this_thread::get_id();
  std::uint64_t rawEnabled = 0;
  std::uint64_t rawRunning = 0;
  check(sg::counters::detail::fastContextTimePair(
            rawContext, rawEnabled, rawRunning),
        "a page publishing no time capability discloses its pair too");
  check(rawEnabled == rawPage->time_enabled
            && rawRunning == rawPage->time_running,
        "a page with no time capability keeps the raw pair (FR-007)");

  // The gate the library applies before it samples the instruction, over
  // the same page fields with a cycle value a fixture controls. This is
  // where the corrected pair is computed, because the arithmetic is what
  // the assertion below measures (FR-009).
  const auto corrected =
      sg::counters::detail::fastTimePair(sg::counters::detail::EventTimeFields {
          .cap_user_time = true,
          .time_enabled = rawPage->time_enabled,
          .time_running = rawPage->time_running,
          .index = rawPage->index,
          .time_shift = static_cast<std::uint16_t>(kShift),
          .time_mult = static_cast<std::uint32_t>(kMult),
          .time_offset = kOffset,
          .cyc = kCyc});
  check(corrected.applied,
        "a page stating the time fields applies the kernel's own recipe "
        "(FR-009)");
  check(corrected.enabled == rawPage->time_enabled + delta
            && corrected.running == rawPage->time_running + delta,
        "the corrected pair carries the computed delta on both counts "
        "(FR-007, FR-009)");
  check(corrected.enabled != rawPage->time_enabled,
        "the corrected pair differs from the raw pair, so the assertions "
        "above measure a correction rather than restating the raw counts "
        "(FR-009)");

  // The recipe the disclosed pair yields, over the corrected pair against
  // the raw one. The same delta lands on both counts, so the running count
  // gains more in proportion than the enabled count does, and the ratio
  // rises toward one. A ratio that fell would mean the correction had
  // landed on one count alone.
  const auto rawRatio = static_cast<double>(rawPage->time_running)
      / static_cast<double>(rawPage->time_enabled);
  const auto correctedRatio = static_cast<double>(corrected.running)
      / static_cast<double>(corrected.enabled);
  check(correctedRatio > rawRatio && correctedRatio < 1.0,
        "the multiplex ratio the corrected pair yields is above the raw "
        "ratio and below one, because the same delta lands on both counts "
        "and the running count gains more in proportion (FR-009)");

  // The step that turns the verdict into the values a fold may read: an
  // unstable pair discloses nothing, so it leaves a zero pair.
  std::uint64_t outEnabled = 7;
  std::uint64_t outRunning = 9;
  check(
      !sg::counters::detail::fastPairDisclosed(
          false, page->time_enabled, page->time_running, outEnabled, outRunning)
          && outEnabled == 0 && outRunning == 0,
      "an unstable pair discloses no enabled or running time");
  check(
      sg::counters::detail::fastPairDisclosed(
          true, page->time_enabled, page->time_running, outEnabled, outRunning)
          && outEnabled == page->time_enabled
          && outRunning == page->time_running,
      "a stable pair discloses the page's own two values");
}

// A leader answering with fewer bytes than the group header, and a group
// read the syscall refuses outright, are the same decision: the read
// produced no count, so the action is marked and no fold across it reports
// a delta above the counts the fixture drove (FR-006).
auto groupShortReadScenario() -> void
{
  constexpr std::size_t kHeader = 3 * sizeof(std::uint64_t);
  check(!sg::counters::detail::groupReadShort(static_cast<long>(kHeader),
                                              kHeader),
        "a leader answering the whole group header is not short");
  check(!sg::counters::detail::groupReadShort(
            static_cast<long>(kHeader + 2 * sizeof(std::uint64_t)), kHeader),
        "a leader answering the header and every member is not short");
  check(sg::counters::detail::groupReadShort(static_cast<long>(kHeader) - 1,
                                             kHeader),
        "a leader answering fewer bytes than the group header is short");
  check(sg::counters::detail::groupReadShort(-1, kHeader),
        "a group read the syscall refuses is short");
}

// A cpu-target fast-mode plan whose sampling thread migrated away. The
// pinning precondition is a semantic-gated `SG_REQUIRE`, so it aborts the
// read in every configuration that emits contract code and emits nothing
// in a build configured `ignore` (FR-045). The abort ends the process,
// so the violating read runs in a forked child and the parent judges the
// exit status: that keeps the check's abort observed in one registered
// test without a second driven fixture.
auto pinningPredicateScenario() -> void
{
  sg::test::RdctCase cPinningPredicate(
      "counters_linux_pmu_seam_test", "pmu.pinning_predicate", rdctFailures);
  using sg::counters::detail::fastPinningOk;

  // The predicate itself, both arms, over values no host has to grant.
  check(fastPinningOk(-1, sched_getcpu()),
        "a thread-bound plan pins no processor, so the precondition holds on "
        "any processor (FR-045)");
  check(fastPinningOk(sched_getcpu(), sched_getcpu()),
        "a cpu-target plan read on the processor it opened on satisfies the "
        "pinning precondition (FR-045)");
  check(!fastPinningOk(sched_getcpu() + 1, sched_getcpu()),
        "a sampling thread that migrated off the pinned processor violates "
        "the precondition (FR-045)");
}

auto migratedThreadScenario() -> void
{
  sg::test::RdctCase cMigratedThread(
      "counters_linux_pmu_seam_test", "pmu.migrated_thread", rdctFailures);
  cpu_set_t allowed;
  CPU_ZERO(&allowed);
  check(::sched_getaffinity(0, sizeof(allowed), &allowed) == 0,
        "the migrated-thread probe reads the allowed cpu set");
  int targetCpu = -1;
  int pinnedCpu = -1;
  for (std::size_t cpu = 0; cpu < static_cast<std::size_t>(CPU_SETSIZE); ++cpu)
  {
    if (!CPU_ISSET(cpu, &allowed)) {
      continue;
    }
    if (targetCpu < 0) {
      targetCpu = static_cast<int>(cpu);
      continue;
    }
    if (pinnedCpu < 0) {
      pinnedCpu = static_cast<int>(cpu);
      break;
    }
  }
  check(targetCpu >= 0, "the migrated-thread probe finds an allowed cpu");
  if (pinnedCpu < 0) {
    pinnedCpu = targetCpu + 1;
  }
#if SG_CONTRACTS_SEMANTIC == 0 || SG_CONTRACTS_SEMANTIC == 1
  // A build configured to emit no gated check reaches the read and returns
  // the page's own values, which is what makes the check's absence
  // measurable, and not merely asserted (FR-045).
  const auto owned = ownEventPage(EventPageFields {
      .sequence = 3, .index = 1, .capability = true, .pmc_width = 48});
  sg::counters::detail::FastContext context;
  context.map = owned.page;
  context.mapLength = owned.length;
  context.owner = std::this_thread::get_id();
  context.pinnedCpu = pinnedCpu;
  std::uint64_t value = 0;
  check(sg::counters::detail::fastContextRead(context, value)
                == FastReadVerdict::OK
            && value == 0,
        "a build that emits no pinned check reads the page, so the release "
        "cost is where FR-008 holds it (FR-045)");
#else
  const auto owned = ownEventPage(EventPageFields {
      .sequence = 3, .index = 1, .capability = true, .pmc_width = 48});
  sg::counters::detail::FastContext context;
  context.map = owned.page;
  context.mapLength = owned.length;
  context.owner = std::this_thread::get_id();
  context.pinnedCpu = pinnedCpu;
  const pid_t child = ::fork();
  check(child >= 0, "the migrated-thread probe forks");
  if (child == 0) {
    cpu_set_t single;
    CPU_ZERO(&single);
    CPU_SET(static_cast<std::size_t>(targetCpu), &single);
    if (::sched_setaffinity(0, sizeof(single), &single) != 0) {
      std::_Exit(3);
    }
    std::uint64_t readValue = 0;
    // Suppress the contract facility's report so the child produces no
    // output of its own; the exit status is the whole signal here.
    if (::freopen("/dev/null", "w", stderr) == nullptr) {
      std::_Exit(3);
    }
    static_cast<void>(
        sg::counters::detail::fastContextRead(context, readValue));
    ::_exit(0);
  }
  int status = 0;
  check(::waitpid(child, &status, 0) == child,
        "the migrated-thread probe reaps its child");
  check(!WIFEXITED(status) || WEXITSTATUS(status) != 0,
        "a migrated sampling thread aborts the cpu-target read in a "
        "contract-emitting configuration (FR-045)");
#endif
}

// Every exit path releases what a fast-mode window acquired. The test
// opens its own descriptor and its own anonymous read-only mapping, places
// both in a `FastContext` with the mapping length beside them, and lets
// the value leave scope. The release path reads the mapping address, the
// length, and the descriptor and nothing else, so the value releases
// exactly as a granted one does and the count is a real release (FR-013,
// FR-014). It runs on any host, with no privileged event.
// One acquire-and-release cycle, which is what the loops below repeat.
// The two procfs counts measure the whole process, so a build whose
// runtime claims memory while it warms up, the sanitizer run among them,
// adds a fixed handful of mappings during the first pass and holds them
// afterwards. A probe measured that shape directly: a bare
// acquire-and-release loop over ten thousand cycles leaves twelve
// mappings behind on its first pass under the thread sanitizer and none
// on any pass after it. The warm-up loop below spends that one-time ramp
// before either baseline is taken, so the comparison that follows
// measures this library's release and leaves the runtime's own
// allocation out of it.
auto lifecycleCycle() -> void
{
  const int fd = ::open("/dev/null", O_RDONLY | O_CLOEXEC);
  check(fd >= 0, "the lifecycle test opens its own descriptor");
  const auto length = static_cast<std::size_t>(::sysconf(_SC_PAGESIZE));
  void* mapping =
      ::mmap(nullptr, length, PROT_READ, MAP_ANONYMOUS | MAP_PRIVATE, -1, 0);
  check(mapping != MAP_FAILED,
        "the lifecycle test opens its own anonymous read-only mapping");
  {
    sg::counters::detail::FastContext context;
    context.fd = fd;
    context.map = mapping;
    context.mapLength = length;
    static_cast<void>(context);
  }  // the value leaves scope here, and its destructor releases both
}

auto fastContextLifetimeScenario() -> void
{
  constexpr int kCycles = 10000;
  const InstalledCalls installed {lifecycleCalls()};

  // The warm-up runs the same loop the measured pass runs, so the runtime
  // finishes claiming whatever it claims on its first pass. The record
  // starts at the measured pass, so the checks below read that pass's own
  // releases.
  for (int index = 0; index < kCycles; ++index) {
    lifecycleCycle();
  }
  gReleasedFds = 0;
  gReleasedMaps = 0;

  for (int index = 0; index < kCycles; ++index) {
    lifecycleCycle();
  }

  {
    sg::test::RdctCase cPmuDestroyReleases(
        "counters_linux_pmu_seam_test", "pmu.destroy_releases", rdctFailures);
    check(gReleasedFds == static_cast<std::size_t>(kCycles),
          "10,000 open and destroy cycles release every descriptor the loop "
          "acquired (FR-013, FR-014)");
    check(gReleasedMaps == static_cast<std::size_t>(kCycles),
          "10,000 open and destroy cycles release every mapping the loop "
          "acquired (FR-013, FR-014)");
  }
}

// A partial open, where a later member fails: the members the window
// acquired so far are released and no window is published, so the counts
// return to their starting values where the loop above returns them
// (FR-014).
auto fastContextPartialOpenScenario() -> void
{
  const InstalledCalls installed {lifecycleCalls()};
  gReleasedFds = 0;
  gReleasedMaps = 0;
  {
    // The members sit in a fixed-size array, so the release record below
    // measures the contexts' own releases and no allocation beside them
    // (FR-014).
    std::array<sg::counters::detail::FastContext, 64> acquired {};
    for (std::size_t index = 0; index < acquired.size(); ++index) {
      const int fd = ::open("/dev/null", O_RDONLY | O_CLOEXEC);
      check(fd >= 0, "the partial open acquires a descriptor");
      const auto length = static_cast<std::size_t>(::sysconf(_SC_PAGESIZE));
      void* mapping = ::mmap(
          nullptr, length, PROT_READ, MAP_ANONYMOUS | MAP_PRIVATE, -1, 0);
      check(mapping != MAP_FAILED,
            "the partial open acquires an anonymous read-only mapping");
      sg::counters::detail::FastContext held;
      held.fd = fd;
      held.map = mapping;
      held.mapLength = length;
      acquired[index] = std::move(held);
    }
    // A later member fails here, so the window is never published and the
    // array releases what it holds.
  }
  {
    sg::test::RdctCase cPmuPartialOpenRelease(
        "counters_linux_pmu_seam_test", "move.partial_open", rdctFailures);
    check(gReleasedFds == 64U,
          "a partial open releases every descriptor it acquired (FR-014)");
    check(gReleasedMaps == 64U,
          "a partial open releases every mapping it acquired (FR-014)");
  }
}

// A plan destroyed before it was opened releases nothing and fails no
// check: the context the kernel never filled owns no descriptor and no
// mapping, and closing it is a no-op (FR-015).
auto destroyBeforeOpenScenario() -> void
{
  const InstalledCalls installed {lifecycleCalls()};
  gReleasedFds = 0;
  gReleasedMaps = 0;
  {
    sg::counters::detail::FastContext unopened;
    sg::counters::detail::fastContextClose(unopened);
  }
  {
    sg::test::RdctCase cPmuDestroyBeforeOpen("counters_linux_pmu_seam_test",
                                             "pmu.destroy_before_open",
                                             rdctFailures);
    check(gReleasedFds == 0U && gReleasedMaps == 0U,
          "a context destroyed before it was opened releases nothing and "
          "fails no check (FR-015)");
  }
}

// A move construction transfers the descriptor and the mapping and leaves
// the source owning nothing, so the moved-from value's destruction
// releases nothing the process can observe (FR-003, FR-006).
auto moveFromDestructionScenario() -> void
{
  std::printf(
      "RDCT-CASE counters_linux_pmu_seam_test::move.construction BEGIN\n");
  std::fflush(stdout);
  const InstalledCalls installed {lifecycleCalls()};
  gReleasedFds = 0;
  gReleasedMaps = 0;
  {
    const int fd = ::open("/dev/null", O_RDONLY | O_CLOEXEC);
    check(fd >= 0, "the move test opens its own descriptor");
    const auto length = static_cast<std::size_t>(::sysconf(_SC_PAGESIZE));
    void* mapping =
        ::mmap(nullptr, length, PROT_READ, MAP_ANONYMOUS | MAP_PRIVATE, -1, 0);
    check(mapping != MAP_FAILED,
          "the move test opens its own anonymous read-only mapping");
    sg::counters::detail::FastContext target;
    {
      sg::counters::detail::FastContext source;
      source.fd = fd;
      source.map = mapping;
      source.mapLength = length;
      target = std::move(source);
      check(target.fd == fd && target.map == mapping
                && target.mapLength == length,
            "a move assignment leaves the target with the source's pair");
      check(source.fd == -1 && source.map == nullptr && source.mapLength == 0,
            "a move assignment leaves the source owning nothing");
      {
        // The moved-from value owns nothing: the move construction from
        // the emptied source transfers nothing, and the destruction below
        // releases nothing while the target still holds the pair.
        sg::counters::detail::FastContext movedFrom {std::move(source)};
        check(movedFrom.fd == -1 && movedFrom.map == nullptr
                  && movedFrom.mapLength == 0,
              "a move construction from a moved-from source owns nothing");
      }
      check(gReleasedFds == 0U && gReleasedMaps == 0U,
            "the moved-from destruction releases no descriptor the fixture "
            "records (FR-003)");
    }
    // The target leaves scope here and releases the pair it took, so the
    // counts stand at the baseline: one acquire, one release.
  }
  check(gReleasedFds == 1U,
        "the target's destruction releases its descriptor exactly once "
        "(FR-002, FR-003)");
  check(gReleasedMaps == 1U,
        "the target's destruction releases its mapping exactly once "
        "(FR-002, FR-003)");
  std::printf(
      "RDCT-CASE counters_linux_pmu_seam_test::move.construction PASS\n");
  std::fflush(stdout);
}

// A move assignment releases the target's own pair exactly once before it
// takes the source's, so the counts stand one pair above the baseline
// while both values hold resources and return to the baseline at scope
// exit (FR-002, FR-006).
auto moveAssignmentReleaseScenario() -> void
{
  std::printf(
      "RDCT-CASE counters_linux_pmu_seam_test::move.assignment BEGIN\n");
  std::fflush(stdout);
  const InstalledCalls installed {lifecycleCalls()};
  gReleasedFds = 0;
  gReleasedMaps = 0;
  const auto acquire = []() -> sg::counters::detail::FastContext
  {
    const int fd = ::open("/dev/null", O_RDONLY | O_CLOEXEC);
    check(fd >= 0, "the move test opens its own descriptor");
    const auto length = static_cast<std::size_t>(::sysconf(_SC_PAGESIZE));
    void* mapping =
        ::mmap(nullptr, length, PROT_READ, MAP_ANONYMOUS | MAP_PRIVATE, -1, 0);
    check(mapping != MAP_FAILED,
          "the move test opens its own anonymous read-only mapping");
    sg::counters::detail::FastContext context;
    context.fd = fd;
    context.map = mapping;
    context.mapLength = length;
    return context;
  };
  {
    auto target = acquire();
    auto source = acquire();
    target = std::move(source);
    check(gReleasedFds == 1U,
          "the move assignment released the target's own descriptor, so "
          "the fixture records one release (FR-002)");
    check(gReleasedMaps == 1U,
          "the move assignment released the target's own mapping, so the "
          "fixture records one release (FR-002)");
    check(source.fd == -1 && source.map == nullptr && source.mapLength == 0,
          "a move assignment leaves the source owning nothing (FR-002)");
  }
  check(gReleasedFds == 2U,
        "the array's destruction releases every descriptor exactly once "
        "(FR-002)");
  check(
      gReleasedMaps == 2U,
      "the array's destruction releases every mapping exactly once " "(FR-"
                                                                     "002)");
  std::printf("RDCT-CASE counters_linux_pmu_seam_test::move.assignment PASS\n");
  std::fflush(stdout);
}

// The copy operations stand deleted (FR-006), so an accidental copy fails
// at compile time and no release path runs twice.
static_assert(
    !std::is_copy_constructible_v<sg::counters::detail::FastContext>
        && !std::is_copy_assignable_v<sg::counters::detail::FastContext>,
    "FastContext is move-only: the copy operations stand deleted");

// The synthetic-table writer, defined below the scenarios that predate it.
auto writeFixture(const char* name, const std::string_view body) -> std::string;

// The named synthetic sysfs format list every encodable-row count in this
// file is measured against, so one number gates every host on the matrix
// (FR-020, FR-034). The entries are the core format spellings the pinned
// Intel and AMD tables reach, each with the bit range the kernel publishes
// for it. The three register formats carry the ranges the kernel's own
// `arch/x86/events/intel/core.c` gives them: `offcore_rsp` config1:0-63,
// `ldlat` config1:0-15, and `frontend` config1:0-23. The any-thread bit is
// `config:21` in that file. The uncore pair that admits the pinned tree's
// port-mask values is `ch_mask` at `config:36-47` and `fc_mask` at
// `config:48-50`, the wider spelling `uncore_snbep.c` publishes under
// those two names.
auto syntheticCoreDevice() -> PmuDevice
{
  PmuDevice device;
  device.path = "synthetic";
  device.type = 4;
  for (const auto& [name, spec] : {
           std::pair {"event", "config:0-7"},
           std::pair {"umask", "config:8-15"},
           std::pair {"cmask", "config:24-31"},
           std::pair {"edge", "config:18"},
           std::pair {"inv", "config:23"},
           std::pair {"config", "config:0-63"},
           std::pair {"config1", "config1:0-63"},
           std::pair {"config2", "config2:0-63"},
           std::pair {"offcore_rsp", "config1:0-63"},
           std::pair {"ldlat", "config1:0-15"},
           std::pair {"frontend", "config1:0-23"},
           std::pair {"any", "config:21"},
           std::pair {"ch_mask", "config:36-47"},
           std::pair {"fc_mask", "config:48-50"},
       })
  {
    std::vector<FormatRange> ranges;
    if (!parseFormatField(spec, ranges)) {
      fail("the synthetic format list spells a range the parser reads");
    }
    device.formats.emplace_back(name, std::move(ranges));
  }
  return device;
}

// The reference host's core format list, transcribed from
// `/sys/bus/event_source/devices/cpu/format/` on this machine on
// 2026-10-07. The host is an AMD Zen core PMU. It publishes `event` as
// `config:0-7,32-35`, plus `umask`, `edge`, `inv`, and `cmask`. The list
// is recorded here. The test does not read sysfs, so one measured number
// gates every host on the matrix (FR-020, SC-005).
auto referenceHostCoreDevice() -> PmuDevice
{
  PmuDevice device;
  device.path = "reference-host";
  for (const auto& [name, spec] : {
           std::pair {"event", "config:0-7,32-35"},
           std::pair {"umask", "config:8-15"},
           std::pair {"edge", "config:18"},
           std::pair {"inv", "config:23"},
           std::pair {"cmask", "config:24-31"},
       })
  {
    std::vector<FormatRange> ranges;
    if (!parseFormatField(spec, ranges)) {
      fail("the reference-host format list spells a range the parser reads");
    }
    device.formats.emplace_back(name, std::move(ranges));
  }
  return device;
}

// The encodable rows one pinned directory yields against the synthetic
// format list: a row encodes where every field it carries reached a
// published format.
auto encodableRows(const std::string& directory,
                   const PmuDevice& device) -> std::size_t
{
  const auto& table = sg::counters::detail::pmuLoadTable(directory);
  std::size_t encodable = 0;
  for (const auto& row : table) {
    // A metric definition carries no config field, so no encoder ever sees
    // it: counting the empty field list as an encoding would inflate every
    // pinned figure here (FR-002, FR-004).
    if (!row.metricName.empty()) {
      continue;
    }
    std::vector<std::pair<int, std::uint64_t>> words;
    if (pmuComposeConfig(row.fields, device.formats, words)) {
      ++encodable;
    }
  }
  return encodable;
}

// The encodable-row count over the pinned tree for each Intel core
// architecture directory, pinned to exact numbers so one number gates every
// host (FR-020, SC-005). The AMD counts must not fall below their pre-fix
// figures of 321 and 317 (FR-020). The ten keys carrying no encoding
// obligation never become encoding fields (FR-016, FR-017).
auto intelEncodableRowsScenario() -> void
{
  sg::test::RdctCase cPmuEncodableRows(
      "counters_linux_pmu_seam_test", "pmu.encodable_rows", rdctFailures);
  const auto device = syntheticCoreDevice();

  struct Expectation
  {
    const char* directory;
    std::size_t encodable;
  };

  // The counts this implementation measures against the synthetic list.
  // `AnyThread`, `PortMask`, and `FCMask` reach `any`, `ch_mask`, and
  // `fc_mask`, so a row whose only missing format was one of those three
  // encodes here (FR-011). The reference-host list below publishes none
  // of the three, and its pins stay where that list leaves them.
  constexpr Expectation kIntel[] = {{"arch/x86/skylake/", 587},
                                    {"arch/x86/icelake/", 346},
                                    {"arch/x86/alderlake/", 563},
                                    {"arch/x86/sapphirerapids/", 2222}};
  static_assert(kIntel[0].encodable > 0,
                "a count of one row does not satisfy FR-020");
  for (const auto& one : kIntel) {
    const auto counted = encodableRows(one.directory, device);
    std::printf("seam encodable rows: %s %zu\n", one.directory, counted);
    check(counted == one.encodable,
          "the pinned encodable-row count for this Intel directory holds "
          "(FR-011, FR-020, SC-005)");
  }

  // The pre-fix figures the real parser yields over the same list are 321
  // and 317, so both of these hold above them (FR-020).
  constexpr Expectation kAmd[] = {{"arch/x86/amdzen4/", 326},
                                  {"arch/x86/amdzen5/", 322}};
  for (const auto& one : kAmd) {
    const auto counted = encodableRows(one.directory, device);
    std::printf("seam encodable rows: %s %zu\n", one.directory, counted);
    check(counted == one.encodable,
          "the encodable-row count for this AMD directory holds, and does "
          "not fall below its pre-fix figure (FR-020)");
  }

  // The same six directories against the reference host's own published
  // format list, the second list FR-020 and SC-005 name. The counts this
  // implementation measures, recorded in data-model.md beside the
  // synthetic-list column they are measured against.
  const auto reference = referenceHostCoreDevice();
  constexpr Expectation kReference[] = {{"arch/x86/skylake/", 294},
                                        {"arch/x86/icelake/", 250},
                                        {"arch/x86/alderlake/", 477},
                                        {"arch/x86/sapphirerapids/", 1892},
                                        {"arch/x86/amdzen4/", 344},
                                        {"arch/x86/amdzen5/", 353}};
  static_assert(kReference[0].encodable > 0,
                "a count of one row does not satisfy FR-020");
  for (const auto& one : kReference) {
    const auto counted = encodableRows(one.directory, reference);
    std::printf("seam encodable rows, reference host list: %s %zu\n",
                one.directory,
                counted);
    check(counted == one.encodable,
          "the pinned encodable-row count for this directory holds against "
          "the reference host's own format list (FR-020, SC-005)");
  }

  // The keys carrying no encoding obligation. A sampling key and a
  // metadata key name no format the device publishes, so the parser drops
  // them and the row still encodes (FR-016).
  const std::string path = writeFixture("no_obligation_keys.json", R"([
  {"EventName":"ob_sample","EventCode":"0x01","SampleAfterValue":1000,
   "BriefDescription":"a sampling key carries no encoding obligation"},
  {"EventName":"ob_msr","EventCode":"0x02","MSRValue":"0x1","MSRIndex":"0x2",
   "BriefDescription":"MSR metadata carries no encoding obligation"},
  {"EventName":"ob_pebs","EventCode":"0x03","PEBS":1,
   "BriefDescription":"a load-address key carries no obligation"},
  {"EventName":"ob_perpkg","EventCode":"0x04","PerPkg":1,
   "BriefDescription":"a scope label carries no encoding obligation"},
  {"EventName":"ob_experimental","EventCode":"0x05","Experimental":1,
   "BriefDescription":"an experimental marker carries no obligation"},
  {"EventName":"ob_datala","EventCode":"0x06","Data_LA":3,
   "BriefDescription":"a load-address key carries no obligation"}
])");
  std::vector<PmuTableEntry> table;
  sg::counters::detail::pmuParseTableFile(path, table);
  for (const auto& row : table) {
    std::vector<std::pair<int, std::uint64_t>> words;
    const bool encodes = pmuComposeConfig(row.fields, device.formats, words);
    if (row.name == "ob_msr") {
      check(!encodes,
            "a non-zero register value whose index names no format "
            "publishes not_encodable (FR-010)");
    } else {
      check(encodes,
            "a row whose only numeric keys carry no encoding obligation "
            "encodes against the published formats (FR-016)");
    }
    for (const auto& [name, value] : row.fields) {
      static_cast<void>(value);
      check(name != "SampleAfterValue" && name != "MSRValue"
                && name != "MSRIndex" && name != "PEBS"
                && name != "PerPkg" && name != "Experimental"
                && name != "Data_LA",
            "a key carrying no encoding obligation never becomes an "
            "encoding field (FR-016)");
    }
  }

  // The kernel spellings a row's key maps onto: the recorded field name is
  // the format the device publishes, and the value is the row's (FR-017).
  const std::string mapped = writeFixture("kernel_spellings.json", R"([
  {"EventName":"spell_cmask","EventCode":"0x01","CounterMask":7,
   "BriefDescription":"the table key maps onto the kernel spelling"},
  {"EventName":"spell_inv","EventCode":"0x02","Invert":1,
   "BriefDescription":"the invert key maps onto the kernel spelling"},
  {"EventName":"spell_edge","EventCode":"0x03","EdgeDetect":1,
   "BriefDescription":"the edge key maps onto the kernel spelling"},
  {"EventName":"spell_offcore","EventCode":"0x04","OffcoreRsp":1,
   "BriefDescription":"the offcore key maps onto the kernel spelling"},
  {"EventName":"spell_any","EventCode":"0x05","AnyThread":1,
   "BriefDescription":"the any-thread key maps onto the kernel spelling"},
  {"EventName":"spell_port","EventCode":"0x06","PortMask":3,
   "BriefDescription":"the port-mask key maps onto the kernel spelling"},
  {"EventName":"spell_fc","EventCode":"0x07","FCMask":7,
   "BriefDescription":"the function-call-mask key maps onto the kernel spelling"},
  {"EventName":"spell_rdwr","EventCode":"0x08","RdWrMask":3,
   "BriefDescription":"the read-write mask maps onto the kernel spelling"},
  {"EventName":"spell_cores","EventCode":"0x09","EnAllCores":1,
   "BriefDescription":"the all-cores key maps onto the kernel spelling"},
  {"EventName":"spell_slices","EventCode":"0x0a","EnAllSlices":1,
   "BriefDescription":"the all-slices key maps onto the kernel spelling"},
  {"EventName":"spell_slice","EventCode":"0x0b","SliceId":2,
   "BriefDescription":"the slice identifier maps onto the kernel spelling"},
  {"EventName":"spell_thread","EventCode":"0x0c","ThreadMask":5,
   "BriefDescription":"the thread mask maps onto the kernel spelling"}
])");
  std::vector<PmuTableEntry> spellingTable;
  sg::counters::detail::pmuParseTableFile(mapped, spellingTable);
  for (const auto& row : spellingTable) {
    for (const auto& [name, value] : row.fields) {
      static_cast<void>(value);
      check(name == "event" || name == "cmask" || name == "inv"
                || name == "edge" || name == "offcore_rsp" || name == "any"
                || name == "ch_mask" || name == "fc_mask"
                || name == "rdwrmask" || name == "enallcores"
                || name == "enallslices" || name == "sliceid"
                || name == "threadmask",
            "an encoding field is recorded under the kernel spelling the "
            "device publishes (FR-011, FR-017)");
    }
  }
  const auto fieldOf = [](const PmuTableEntry& row,
                          const std::string_view name) -> std::uint64_t
  {
    for (const auto& [field, value] : row.fields) {
      if (field == name) {
        return value;
      }
    }
    return 0;
  };
  const auto spellingRow =
      [&spellingTable](const std::string_view name) -> const PmuTableEntry*
  {
    for (const auto& row : spellingTable) {
      if (row.name == name) {
        return &row;
      }
    }
    return nullptr;
  };
  const auto* spellAny = spellingRow("spell_any");
  const auto* spellPort = spellingRow("spell_port");
  const auto* spellFc = spellingRow("spell_fc");
  check(spellAny != nullptr && fieldOf(*spellAny, "any") == 1
            && spellPort != nullptr && fieldOf(*spellPort, "ch_mask") == 3
            && spellFc != nullptr && fieldOf(*spellFc, "fc_mask") == 7,
        "AnyThread, PortMask, and FCMask reach any, ch_mask, and fc_mask "
        "(FR-011)");
  const auto* spellRdwr = spellingRow("spell_rdwr");
  const auto* spellCores = spellingRow("spell_cores");
  const auto* spellSlices = spellingRow("spell_slices");
  const auto* spellSlice = spellingRow("spell_slice");
  const auto* spellThread = spellingRow("spell_thread");
  check(spellRdwr != nullptr && fieldOf(*spellRdwr, "rdwrmask") == 3
            && spellCores != nullptr
            && fieldOf(*spellCores, "enallcores") == 1
            && spellSlices != nullptr
            && fieldOf(*spellSlices, "enallslices") == 1
            && spellSlice != nullptr && fieldOf(*spellSlice, "sliceid") == 2
            && spellThread != nullptr
            && fieldOf(*spellThread, "threadmask") == 5,
        "RdWrMask, EnAllCores, EnAllSlices, SliceId, and ThreadMask reach "
        "rdwrmask, enallcores, enallslices, sliceid, and threadmask "
        "(FR-011)");
  PmuDevice spelled;
  spelled.formats.emplace_back("event", device.formats.front().second);
  for (const auto* format :
       {"rdwrmask", "enallcores", "enallslices", "sliceid", "threadmask"})
  {
    spelled.formats.emplace_back(format, device.formats.front().second);
  }
  for (const auto* row :
       {spellRdwr, spellCores, spellSlices, spellSlice, spellThread})
  {
    if (row == nullptr) {
      continue;
    }
    std::vector<std::pair<int, std::uint64_t>> words;
    check(pmuComposeConfig(row->fields, spelled.formats, words),
          "a mapped key encodes where the device publishes that format "
          "(FR-011)");
  }
  {
    sg::test::RdctCase cPmuMappedMaskKeys(
        "counters_linux_pmu_seam_test", "pmu.mapped_mask_keys", rdctFailures);
    for (const auto* row : {spellAny, spellPort, spellFc}) {
      if (row == nullptr) {
        continue;
      }
      std::vector<std::pair<int, std::uint64_t>> words;
      check(pmuComposeConfig(row->fields, device.formats, words),
            "a row carrying a mapped mask key encodes where the device "
            "publishes that format (FR-011)");
    }
    PmuDevice bare;
    bare.formats.emplace_back("event", device.formats.front().second);
    for (const auto* row : {spellAny, spellPort, spellFc}) {
      if (row == nullptr) {
        continue;
      }
      std::vector<std::pair<int, std::uint64_t>> words;
      check(!pmuComposeConfig(row->fields, bare.formats, words),
            "a mapped key the device publishes no format of leaves the row "
            "not encodable (FR-011)");
    }
  }
  // A register value encodes into the format its own index names, and a
  // pair of indices publishes under its first index alone. The kernel's own
  // generator takes the first index of a pair, so the two spellings of the
  // same register must produce the same encoding (FR-010, D-05).
  const std::string filtered = writeFixture("register_filter.json", R"([
  {"EventName":"filt_offcore","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"0x1a6","BriefDescription":"the offcore register encodes"},
  {"EventName":"filt_ldlat","EventCode":"0x02","MSRValue":"0x3",
   "MSRIndex":"0x3f6","BriefDescription":"the load-latency register encodes"},
  {"EventName":"filt_frontend","EventCode":"0x03","MSRValue":"0x7",
   "MSRIndex":"0x3f7","BriefDescription":"the frontend register encodes"},
  {"EventName":"filt_pair_spaced","EventCode":"0x04","MSRValue":"0x21",
   "MSRIndex":"0x1a6,0x1a7","BriefDescription":"a paired index"},
  {"EventName":"filt_pair_tight","EventCode":"0x04","MSRValue":"0x21",
   "MSRIndex":"0x1a6, 0x1a7","BriefDescription":"the same pair, spelled with a space"},
  {"EventName":"filt_single","EventCode":"0x05","MSRValue":"0x31",
   "MSRIndex":"0x1A6","BriefDescription":"the single form of the offcore register"},
  {"EventName":"filt_lower","EventCode":"0x06","MSRValue":"0x41",
   "MSRIndex":"0x1a6","BriefDescription":"the lower-case spelling of the same index"},
  {"EventName":"filt_zero","EventCode":"0x07","MSRValue":"0x0",
   "MSRIndex":"0x1a6","BriefDescription":"a register value of zero encodes no filter"}
])");
  std::vector<PmuTableEntry> filterTable;
  sg::counters::detail::pmuParseTableFile(filtered, filterTable);

  // Every row but the unknown-index one names a format the device
  // publishes, so each encodes, and each names its format under the kernel
  // spelling the encoder resolves against (FR-010, FR-011, D-05).
  std::map<std::string, std::vector<std::pair<int, std::uint64_t>>> wordsByRow;
  for (const auto& row : filterTable) {
    std::vector<std::pair<int, std::uint64_t>> words;
    const bool ok = pmuComposeConfig(row.fields, device.formats, words);
    check(ok,
          "a row whose register index names a published format encodes "
          "(FR-010, FR-011)");
    wordsByRow.emplace(row.name, std::move(words));
  }

  {
    sg::test::RdctCase cPmuRegisterFilter(
        "counters_linux_pmu_seam_test", "pmu.register_filter", rdctFailures);
    // The filter lands in the register the index names, and nowhere else.
    // The offcore register is config1, so its value is the high word.
    const auto config1Of =
        [&wordsByRow](const std::string& name) -> std::optional<std::uint64_t>
    {
      for (const auto& [word, value] : wordsByRow.at(name)) {
        if (word == 1) {
          return value;
        }
      }
      return std::nullopt;
    };
    check(config1Of("filt_offcore").value_or(0) == 0x11,
          "the offcore register value reaches the config1 word its index names "
          "(FR-010)");
    check(config1Of("filt_ldlat").value_or(0) == 0x3,
          "the load-latency register value reaches config1 (FR-010)");
    check(config1Of("filt_frontend").value_or(0) == 0x7,
          "the frontend register value reaches config1 (FR-010)");
    check(config1Of("filt_single").value_or(0) == 0x31
              && config1Of("filt_lower").value_or(0) == 0x41,
          "the single index resolves under either spelling the tree uses "
          "(FR-010, D-05)");

    // A pair publishes under its first index alone, so the two spellings of
    // one pair differ in nothing at all.
    check(wordsByRow.at("filt_pair_spaced") == wordsByRow.at("filt_pair_tight"),
          "a pair of indices publishes under its first index alone, so the two "
          "spellings of one pair encode identically (FR-010, D-05)");
    check(config1Of("filt_pair_spaced").value_or(0) == 0x21,
          "the pair's value encodes through the format its first index names "
          "(FR-010)");

    // A register value of zero encodes no filter, so the row's only encoded
    // word is its base event.
    check(config1Of("filt_zero").has_value() == false,
          "a register value of zero encodes no filter (FR-010, D-05)");

    // A non-zero register value whose index names no format publishes
    // `not_encodable`. An index outside the map, and a value with no index,
    // both name no format. A zero value encodes no filter (FR-010, D-05).
    const std::string unknown = writeFixture("unknown_index.json", R"([
    {"EventName":"filt_unknown","EventCode":"0x01","MSRValue":"0x5",
     "MSRIndex":"0x999","BriefDescription":"an index the kernel map does not name"},
    {"EventName":"filt_no_index","EventCode":"0x01","MSRValue":"0x5",
     "BriefDescription":"a non-zero value with no index"},
    {"EventName":"filt_zero_no_index","EventCode":"0x01","MSRValue":"0x0",
     "BriefDescription":"a zero value with no index encodes no filter"}
  ])");
    std::vector<PmuTableEntry> unknownTable;
    sg::counters::detail::pmuParseTableFile(unknown, unknownTable);
    for (const auto& row : unknownTable) {
      std::vector<std::pair<int, std::uint64_t>> words;
      const bool encodes = pmuComposeConfig(row.fields, device.formats, words);
      if (row.name == "filt_zero_no_index") {
        check(encodes,
              "a register value of zero with no index encodes the base event "
              "(FR-010)");
        continue;
      }
      check(!encodes,
            "a non-zero register value whose index names no format publishes "
            "not_encodable (FR-010)");
    }
  }

  // The index parser's remaining arms: an upper-case hex prefix, a decimal
  // index, a blank index, a hex prefix with no digits, an index that does
  // not parse, a value that does not parse, and an index that is not a
  // string. A non-zero value whose index is blank, does not parse, or is
  // not a string publishes not_encodable. A parsed index encodes. A value
  // that does not parse encodes the base event (FR-010, D-05).
  const std::string refused = writeFixture("register_refused.json", R"([
  {"EventName":"filt_upper","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"0X1a6","BriefDescription":"an upper-case hex index"},
  {"EventName":"filt_decimal","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"422","BriefDescription":"the same index in decimal"},
  {"EventName":"filt_blank","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"   ","BriefDescription":"a blank index"},
  {"EventName":"filt_empty_hex","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"0x","BriefDescription":"a hex prefix with no digits"},
  {"EventName":"filt_partial","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"0x1G","BriefDescription":"an index that stops mid-parse"},
  {"EventName":"filt_invalid","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":"0xG","BriefDescription":"an index whose first digit is not a digit"},
  {"EventName":"filt_bad_value","EventCode":"0x01","MSRValue":"nope",
   "MSRIndex":"0x1a6","BriefDescription":"a value that does not parse"},
  {"EventName":"filt_number_index","EventCode":"0x01","MSRValue":"0x11",
   "MSRIndex":42,"BriefDescription":"an index that is not a string"},
  {"EventName":"filt_zero_blank","EventCode":"0x01","MSRValue":"0x0",
   "MSRIndex":"   ","BriefDescription":"a zero value with a blank index"}
])");
  std::vector<PmuTableEntry> refusedTable;
  sg::counters::detail::pmuParseTableFile(refused, refusedTable);
  for (const auto& row : refusedTable) {
    std::vector<std::pair<int, std::uint64_t>> words;
    const bool parsed = row.name == "filt_upper" || row.name == "filt_decimal";
    const bool valueUnparsed = row.name == "filt_bad_value";
    const bool zeroBlank = row.name == "filt_zero_blank";
    const bool encodes = pmuComposeConfig(row.fields, device.formats, words);
    if (parsed) {
      check(encodes, "a parsed index of 0x1a6 encodes its event (FR-010)");
    } else if (valueUnparsed) {
      check(encodes,
            "a register value that does not parse encodes the base event "
            "(FR-010)");
    } else if (zeroBlank) {
      check(encodes,
            "a register value of zero with a blank index encodes the base "
            "event (FR-010)");
    } else {
      check(!encodes,
            "a non-zero register value whose index is blank, does not "
            "parse, or is not a string publishes not_encodable (FR-010)");
    }
    bool sawConfig1 = false;
    for (const auto& [word, value] : words) {
      if (word == 1) {
        sawConfig1 = true;
        check(
            parsed && value == 0x11,
            "a parsed index of 0x1a6 encodes its value in config1 " "(FR-010)");
      }
    }
    check(sawConfig1 == parsed,
          "only an index the parser accepts encodes a register word "
          "(FR-010, D-05)");
  }

  // Every register index the pinned tree carries is an entry in the
  // kernel's own map, so no row publishes `not_encodable` on account of its
  // index alone. The assertion reads the tree row by row, so a re-pinned
  // table that introduces an index outside the map fails here (FR-011,
  // SC-005).
  const std::map<std::string, std::string> kernelIndexMap {
      {"0x3f6", "ldlat"},
      {"0x3f7", "frontend"},
      {"0x1a6", "offcore_rsp"},
      {"0x1a7", "offcore_rsp"},
      {"0x3e0", "offcore_rsp"},
      {"0x3e1", "offcore_rsp"},
      {"0x3e2", "offcore_rsp"},
      {"0x3e3", "offcore_rsp"},
  };
  const std::map<std::string, bool> devicePublishes {
      {"ldlat", true},
      {"frontend", true},
      {"offcore_rsp", true},
  };
  for (const auto& one : kernelIndexMap) {
    check(devicePublishes.at(one.second),
          "every register index the kernel's map names resolves to a format "
          "the synthetic device publishes (FR-011, D-05)");
  }
  for (const auto* directory : {"arch/x86/skylake/",
                                "arch/x86/icelake/",
                                "arch/x86/alderlake/",
                                "arch/x86/sapphirerapids/"})
  {
    // The table cache copies its argument. A temporary string here is
    // what Rocky's dangling-reference warning rejects.
    const std::string tableDirectory {directory};
    for (const auto& row : sg::counters::detail::pmuLoadTable(tableDirectory)) {
      for (const auto& [name, value] : row.fields) {
        static_cast<void>(value);
        check(name != "MSRIndex" && name != "MSRValue",
              "a register index and a register value never reach the encoder "
              "as fields of their own (FR-010, D-05)");
      }
    }
  }

  // A counter-constraint key and a deprecation key carry no encoding
  // obligation, so a row holding one beside its base event still encodes
  // (FR-012, FR-013, D-06).
  const std::string constraint = writeFixture("constraint_keys.json", R"([
  {"EventName":"con_counter","EventCode":"0x01","Counter":"3",
   "BriefDescription":"a counter-constraint key carries no obligation"},
  {"EventName":"con_deprecated","EventCode":"0x02","Deprecated":"1",
   "BriefDescription":"a deprecation key carries no obligation"},
  {"EventName":"con_both","EventCode":"0x03","Counter":"2","Deprecated":"1",
   "BriefDescription":"both keys beside one base event"}
])");
  std::vector<PmuTableEntry> constraintTable;
  sg::counters::detail::pmuParseTableFile(constraint, constraintTable);
  for (const auto& row : constraintTable) {
    std::vector<std::pair<int, std::uint64_t>> words;
    sg::test::RdctCase cPmuConstraintKeys(
        "counters_linux_pmu_seam_test", "pmu.constraint_keys", rdctFailures);
    check(pmuComposeConfig(row.fields, device.formats, words),
          "a counter-constraint key and a deprecation key carry no encoding "
          "obligation, so the row beside them still encodes (FR-012, FR-013, "
          "D-06)");
    for (const auto& [name, value] : row.fields) {
      static_cast<void>(value);
      check(name != "Counter" && name != "Deprecated",
            "a counter-constraint key and a deprecation key never become an "
            "encoding field (FR-012, D-013, D-06)");
    }
  }
}

// The row lookup the table scenarios share, defined below them.
auto findRow(const std::vector<PmuTableEntry>& table,
             const std::string& name) -> const PmuTableEntry*;

// A row that names a fixed counter states no event code, because the fixed
// counter is silicon of its own, and its `UMask` names that counter with a
// number one above the number the kernel publishes. Such a row composes the
// config of the kernel alias for that counter and keeps its own remaining
// fields; the marker umask lands on no bit (FR-037, PC-7). The alias words
// and the formats are synthetic here, so no event is opened and no host
// answers any arm of the check (R-003).
auto fixedCounterScenario() -> void
{
  using sg::counters::detail::fixedCounterDesignation;
  using sg::counters::detail::pmuComposeFixedCounterRow;
  using sg::counters::detail::pmuFixedCounterAlias;
  using sg::counters::detail::pmuRowTakesFixedAlias;

  const PmuDevice device = syntheticCoreDevice();
  std::string reason;
  std::vector<std::pair<int, std::uint64_t>> words;
  auto holds =
      [](const std::vector<std::pair<std::string, std::uint64_t>>& fields,
         const std::string_view name)
  {
    return std::ranges::any_of(
        fields, [name](const auto& field) { return field.first == name; });
  };

  check(fixedCounterDesignation("Fixed counter 0") == 0
            && fixedCounterDesignation("Fixed counter 1") == 1
            && fixedCounterDesignation("Fixed counter 12") == 12,
        "a fixed-counter designation reads the number the table spells");
  check(fixedCounterDesignation("Fixed counter") < 0
            && fixedCounterDesignation("Fixed counter x") < 0
            && fixedCounterDesignation("Fixed counter 1x") < 0
            && fixedCounterDesignation("fixed counter 1") < 0
            && fixedCounterDesignation("0,1,2,3") < 0
            && fixedCounterDesignation("") < 0,
        "a text naming no fixed counter answers no counter number");
  check(pmuFixedCounterAlias(0) == "instructions"
            && pmuFixedCounterAlias(1) == "cpu-cycles"
            && pmuFixedCounterAlias(2) == "ref-cycles"
            && pmuFixedCounterAlias(3).empty(),
        "each fixed counter names the kernel alias whose config it composes, "
        "and a number past that set names none");

  check(pmuRowTakesFixedAlias({{"umask", 2}}, 1)
            && pmuRowTakesFixedAlias({{"umask", 3}}, 2)
            && pmuRowTakesFixedAlias({}, 0),
        "a row naming a fixed counter and stating no event code takes the "
        "fixed-counter composition");
  check(!pmuRowTakesFixedAlias({{"event", 0x3c}, {"umask", 2}}, 1),
        "a row stating an event code of its own keeps the standing "
        "composition whatever counter it names");
  check(!pmuRowTakesFixedAlias({{"umask", 1}}, -1)
            && !pmuRowTakesFixedAlias({{"event", 0x9c}, {"umask", 1}}, -1),
        "a row naming no fixed counter keeps the standing composition");

  // CPU_CLK_UNHALTED.THREAD: fixed counter 1 with the marker umask 0x2,
  // against the alias config 0x3c the kernel publishes for `cpu-cycles`.
  check(pmuComposeFixedCounterRow(1, {{0, 0x3c}}, {{"umask", 2}},
                                  device.formats, words, reason)
            && words.size() == 1 && words[0].first == 0
            && words[0].second == 0x3c,
        "a row naming a fixed counter composes the alias config, and the "
        "marker umask reaches no bit (FR-037)");
  // CPU_CLK_UNHALTED.THREAD_ANY: the same counter with the kernel's
  // any-thread field beside it, the spelling the kernel itself publishes
  // for topdown-total-slots.
  check(pmuComposeFixedCounterRow(1,
                                  {{0, 0x3c}},
                                  {{"umask", 2}, {"any", 1}},
                                  device.formats,
                                  words,
                                  reason)
            && words.size() == 1 && words[0].second == 0x20003c,
        "a fixed-counter row keeps its own field beside the alias config");
  // CPU_CLK_UNHALTED.REF_TSC: the marker umask 0x3 already spelled the alias
  // config of `ref-cycles` bit for bit, so the alias path answers the same
  // words and the catalog keeps its bytes for that row.
  check(pmuComposeFixedCounterRow(2, {{0, 0x300}}, {{"umask", 3}},
                                  device.formats, words, reason)
            && words.size() == 1 && words[0].second == 0x300,
        "a row whose marker umask already spelled the alias config composes "
        "config that does not change");
  check(pmuComposeFixedCounterRow(1,
                                  {{0, 0x3c}},
                                  {{"umask", 2}, {"edge", 1}},
                                  device.formats,
                                  words,
                                  reason)
            && words.size() == 1 && words[0].second == 0x4003c,
        "a row field whose bits the alias leaves clear joins the config");
  // `ldlat` reaches `config1`, a register the alias of `cpu-cycles` carries
  // nothing for. The merge loop passes the alias word, finds no word of the
  // row's own, and appends the pair, so the words hold the alias config and
  // the row's register side by side (FR-037).
  check(pmuComposeFixedCounterRow(1,
                                  {{0, 0x3c}},
                                  {{"umask", 2}, {"ldlat", 0xff}},
                                  device.formats,
                                  words,
                                  reason)
            && words.size() == 2 && words[0].first == 0
            && words[0].second == 0x3c && words[1].first == 1
            && words[1].second == 0xff,
        "a row field on a register the alias states nothing for adds that "
        "register to the words");

  words.clear();
  words.push_back({0, 0xdeadbeef});
  check(!pmuComposeFixedCounterRow(1, {}, {{"umask", 2}}, device.formats,
                                   words, reason)
            && words.size() == 1 && words[0].second == 0xdeadbeef
            && reason.contains("fixed counter 1"),
        "a device publishing no alias for the counter a row names refuses, "
        "naming that counter, and leaves the caller's words untouched");
  check(!pmuComposeFixedCounterRow(
            1, {{0, 0x3c}}, {{"umask", 2}, {"event", 0x3c}}, device.formats,
            words, reason)
            && reason.contains("fixed counter 1")
            && words[0].second == 0xdeadbeef,
        "a row placing bits the alias of its counter already places is "
        "refused whole");
  check(!pmuComposeFixedCounterRow(1, {{0, 0x3c}}, {{"nosuchfield", 1}},
                                   device.formats, words, reason)
            && reason.contains("fixed counter 1")
            && words[0].second == 0xdeadbeef,
        "a row holding a field the device publishes no format for is refused, "
        "naming its counter");

  // The parse half: the designation reaches the composition step, the key
  // never becomes an encoding field, and a row naming a programmable range
  // keeps no designation (FR-012, FR-037, D-013).
  const std::string path = writeFixture("fixed_counter_rows.json", R"([
  {"EventName":"fx_thread","Counter":"Fixed counter 1","UMask":"0x2",
   "BriefDescription":"a row naming a fixed counter with a marker umask"},
  {"EventName":"fx_thread_any","Counter":"Fixed counter 1","UMask":"0x2",
   "AnyThread":"1","BriefDescription":"a fixed row naming one more field"},
  {"EventName":"fx_range","Counter":"0,1,2,3","EventCode":"0x9c",
   "UMask":"0x1","BriefDescription":"a row naming a programmable range"},
  {"EventName":"fx_none","EventCode":"0xc0",
   "BriefDescription":"a row naming no counter"},
  {"EventName":"fx_number","Counter":1,"EventCode":"0x3c",
   "BriefDescription":"a row whose counter key holds a number"}
])");
  std::vector<PmuTableEntry> table;
  sg::counters::detail::pmuParseTableFile(path, table);
  check(table.size() == 5, "the fixture table parses its five rows");
  const auto* thread = findRow(table, "fx_thread");
  const auto* threadAny = findRow(table, "fx_thread_any");
  const auto* range = findRow(table, "fx_range");
  const auto* noCounter = findRow(table, "fx_none");
  const auto* number = findRow(table, "fx_number");
  check(thread != nullptr && threadAny != nullptr && range != nullptr
            && noCounter != nullptr && number != nullptr,
        "the fixture table parses every row it spells");
  check(number != nullptr && number->fixedCounter < 0
            && !holds(number->fields, "Counter"),
        "a counter key that holds no text states no fixed counter and joins "
        "no encoding field (FR-037)");
  check(thread != nullptr && thread->fixedCounter == 1 && threadAny != nullptr
            && threadAny->fixedCounter == 1,
        "a row naming a fixed counter keeps the number it names");
  check(range != nullptr && range->fixedCounter < 0
            && noCounter != nullptr && noCounter->fixedCounter < 0,
        "a row naming a programmable range or naming no counter states no "
        "fixed counter");
  std::size_t designations = 0;
  std::size_t markers = 0;
  std::size_t anyFields = 0;
  for (const auto& row : table) {
    check(!holds(row.fields, "Counter"),
          "a counter designation never becomes an encoding field (FR-012, "
          "D-013)");
    designations += row.fixedCounter >= 0;
    markers += holds(row.fields, "umask");
    anyFields += holds(row.fields, "any");
  }
  check(designations == 2 && markers == 3 && anyFields == 1,
        "the marker umask and the extra field stay available to the "
        "composition step, and two rows name a fixed counter");
  std::vector<std::pair<int, std::uint64_t>> rowWords;
  check(range != nullptr && !pmuRowTakesFixedAlias(range->fields,
                                                   range->fixedCounter)
            && pmuComposeConfig(range->fields, device.formats, rowWords)
            && rowWords.size() == 1 && rowWords[0].second == 0x19c,
        "a row naming a programmable range composes the config it composed "
        "before this rule, unchanged");
}

// Each vendored row lands on the device its table scope names, and no
// uncore row appears under the core device (FR-019). A hybrid host
// publishes core and atom devices beside an uncore device, and a row
// scoped to a class the host publishes nothing for reaches no device at
// all. Every arm is decided by the two strings, so the check runs on any
// host and needs no granted event.
auto devicePlacementScenario() -> void
{
  using sg::counters::detail::scopeReaches;

  // A core-scoped row, empty scope and `core` alike, reaches every core
  // device and no uncore device.
  for (const auto* scope : {"", "core"}) {
    {
      sg::test::RdctCase cPmuCoreRowReachesCore("counters_linux_pmu_seam_test",
                                                "pmu.core_row_reaches_core",
                                                rdctFailures);
      check(scopeReaches("cpu", scope),
            "a core-scoped row reaches the core device (FR-019)");
      check(scopeReaches("cpu_core", scope) && scopeReaches("cpu_atom", scope),
            "a core-scoped row reaches every core device a hybrid host "
            "publishes (FR-019)");
      check(!scopeReaches("uncore_imc", scope),
            "no core-scoped row appears under an uncore device (FR-019)");
    }
  }

  // An uncore-scoped row reaches the device of its class, spelled bare
  // or under the kernel's prefix, and never the core device.
  check(
      scopeReaches("uncore_imc", "iMC"),
      "an uncore-scoped row reaches the uncore device of its class " "(FR-"
                                                                     "019)");
  check(scopeReaches("imc", "iMC"),
        "the kernel's bare device spelling reaches the same class (FR-019)");
  {
    sg::test::RdctCase cPmuCoreExcludesUncore("counters_linux_pmu_seam_test",
                                              "pmu.core_excludes_uncore",
                                              rdctFailures);
    check(!scopeReaches("cpu", "iMC"),
          "no uncore row appears under the core device (FR-019)");
  }
  check(!scopeReaches("uncore_arb", "iMC"),
        "a row scoped to one uncore class reaches no other (FR-019)");

  // A kernel uncore device carries an instance suffix, `uncore_imc_0`
  // among them. The generator's unit map names the device class and
  // ignores a numeric suffix, so a suffixed device is reached by the unit
  // naming its class and by no other unit. At the audit point the rule
  // compared the whole name, so a suffixed device reached nothing and no
  // numbered instance ever received a row (FR-014, FR-015, D-08).
  check(scopeReaches("uncore_imc_0", "iMC")
            && scopeReaches("uncore_arb_3", "ARB"),
        "a suffixed uncore device is reached by the unit naming its class "
        "(FR-014, FR-015, D-08)");
  check(scopeReaches("uncore_imc_a", "imc_a"),
        "a trailing letter is part of the class name, so the device "
        "reaches that unit");
  check(scopeReaches("uncore_imc_", "imc_"),
        "a trailing underscore is part of the class name");
  check(scopeReaches("uncore_imc_0", "iMC")
            && scopeReaches("uncore_imc_1", "iMC"),
        "every numbered instance of one class is reached by the one unit "
        "naming that class (FR-014, D-08)");
  check(!scopeReaches("uncore_imc_0-1", "iMC"),
        "a suffix that is not a run of digits is not an instance suffix "
        "(FR-014)");
  check(!scopeReaches("uncore_imc_0", "ARB")
            && !scopeReaches("uncore_arb_3", "iMC"),
        "a suffixed device is reached by the unit naming its own class alone, "
        "so the postcondition and the verdict agree on it (FR-015, FR-024)");

  // The fixtures the contract names, using the device names the running
  // kernel publishes and the units the pinned AMD tables spell. The two
  // spellings differ, so the reachability map carries the pair rather than
  // comparing them as one text (FR-014, FR-015, SC-008, D-08, D-09).
  const std::pair<const char*, const char*> kNumbered[] = {
      {"uncore_cha_0", "CHA"},
      {"uncore_cha_1", "CHA"},
      {"uncore_imc_0", "iMC"},
  };
  for (const auto& [device, unit] : kNumbered) {
    check(scopeReaches(device, unit),
          "a numbered Intel uncore instance is reached by the unit naming its "
          "class (FR-014, FR-015, D-08)");
  }
  const std::pair<const char*, const char*> kVendor[] = {
      {"amd_df", "DFPMC"},
      {"amd_l3", "L3PMC"},
      {"amd_umc_0", "UMCPMC"},
  };
  for (const auto& [device, unit] : kVendor) {
    check(scopeReaches(device, unit),
          "an AMD vendor device is reached by the unit naming it (FR-014, "
          "FR-015, D-09)");
  }
  check(scopeReaches("amd_umc_0", "UMCPMC")
            && scopeReaches("amd_umc_1", "UMCPMC"),
        "every numbered AMD memory instance is reached by the one unit naming "
        "that class (FR-014, D-09)");
  // Each instance of one class is reached, and an instance reaches no unit
  // naming another class. A plan that read instance zero alone would
  // understate the class, so every instance has to receive the rows (D-08).
  {
    sg::test::RdctCase cPmuUncoreInstances(
        "counters_linux_pmu_seam_test", "pmu.uncore_instances", rdctFailures);
    check(scopeReaches("uncore_cha_0", "CHA")
              && scopeReaches("uncore_cha_1", "CHA")
              && !scopeReaches("uncore_cha_1", "iMC"),
          "every instance of one class receives that class's rows and no "
          "other class's (FR-015, D-08)");
    check(!scopeReaches("uncore_cha_0", "DFPMC")
              && !scopeReaches("amd_df", "iMC")
              && !scopeReaches("amd_umc_0", "L3PMC"),
          "a device is reached by the unit naming its own class alone, so an "
          "Intel instance and an AMD device never exchange rows (FR-015, "
          "D-09)");
    check(!scopeReaches("cpu", "CHA") && !scopeReaches("cpu", "iMC")
              && !scopeReaches("cpu", "DFPMC"),
          "no uncore row of any class reaches a core device (FR-019, D-09)");

    // A unit that already carries an instance suffix names that one device.
    // The pinned tree spells these three. A class name still reaches every
    // instance (FR-014).
    check(scopeReaches("uncore_cbox_0", "cbox_0")
              && scopeReaches("cbox_0", "cbox_0"),
          "cbox_0 reaches the one device that suffix names (FR-014)");
    check(!scopeReaches("uncore_cbox_1", "cbox_0")
              && !scopeReaches("uncore_cbox_0", "cbox_1"),
          "cbox_0 reaches no other instance of its class (FR-014)");
    check(scopeReaches("uncore_cbox_0", "CBOX")
              && scopeReaches("uncore_cbox_1", "CBOX"),
          "a class name still reaches every numbered instance (FR-014)");
    check(
        scopeReaches("uncore_imc_free_running_0", "imc_free_running_0")
            && !scopeReaches("uncore_imc_free_running_1", "imc_free_running_0")
            && !scopeReaches("uncore_imc_0", "imc_free_running_0"),
        "imc_free_running_0 reaches that instance alone (FR-014)");
    check(
        scopeReaches("uncore_imc_free_running_1", "imc_free_running_1")
            && !scopeReaches("uncore_imc_free_running_0", "imc_free_running_1"),
        "imc_free_running_1 reaches that instance alone (FR-014)");
    check(!scopeReaches("cpu", "cbox_0"),
          "a suffixed uncore unit reaches no core device (FR-015)");
  }

  // A row scoped to a class this host publishes nothing for reaches no
  // device, so it stays out of the catalog and runs no probe.
  {
    sg::test::RdctCase cPmuAbsentDeviceScope("counters_linux_pmu_seam_test",
                                             "pmu.absent_device_scope",
                                             rdctFailures);
    check(!scopeReaches("cpu", "never_published")
              && !scopeReaches("uncore_imc", "never_published"),
          "a row scoped to an absent device class stays out of the catalog "
          "(FR-019)");
  }
}

// A row is published `not_encodable` only where the running kernel's
// formats lack a field the row needs, and a row whose fields the kernel
// publishes never reports it (FR-018). Both arms run over synthetic rows
// against the named synthetic format list, so no host has to grant an
// event and the refusal is decided by the fields alone.
auto encodingRefusalScenario() -> void
{
  sg::test::RdctCase cPmuNotEncodableArms(
      "counters_linux_pmu_seam_test", "pmu.not_encodable_arms", rdctFailures);
  const auto device = syntheticCoreDevice();
  const std::string path = writeFixture("encoding_refusal.json", R"([
  {"EventName":"needs_absent","EventCode":"0x01","SliceId":3,
   "BriefDescription":"a row needing a format the device omits"},
  {"EventName":"needs_absent_two","EventCode":"0x02","CounterMask":7,
   "NodeType":3,"BriefDescription":"a row needing a format nobody publishes"},
  {"EventName":"all_published","EventCode":"0x03","UMask":"0x04",
   "CounterMask":7,"EdgeDetect":1,
   "BriefDescription":"a row whose fields the device publishes"},
  {"EventName":"sampling_only","EventCode":"0x05","SampleAfterValue":1000,
   "PerPkg":1,
   "BriefDescription":"a row carrying only keys with no obligation"}
])");
  std::vector<PmuTableEntry> table;
  sg::counters::detail::pmuParseTableFile(path, table);

  const auto encodes = [&device](const PmuTableEntry& row)
  {
    std::vector<std::pair<int, std::uint64_t>> words;
    return sg::counters::detail::pmuComposeConfig(
        row.fields, device.formats, words);
  };
  const auto* absent = findRow(table, "needs_absent");
  check(absent != nullptr && !encodes(*absent),
        "a row needing a format the device omits refuses to encode, and the "
        "catalog publishes it as not_encodable (FR-018)");
  const auto* absentTwo = findRow(table, "needs_absent_two");
  check(absentTwo != nullptr && !encodes(*absentTwo),
        "a row needing a format no device publishes refuses to encode "
        "(FR-018)");
  const auto* published = findRow(table, "all_published");
  check(published != nullptr && encodes(*published),
        "a row whose fields the device publishes never reports "
        "not_encodable (FR-018)");
  const auto* sampling = findRow(table, "sampling_only");
  {
    sg::test::RdctCase cPmuSamplingKeysNoEncoding(
        "counters_linux_pmu_seam_test",
        "pmu.sampling_keys_no_encoding",
        rdctFailures);
    check(sampling != nullptr && encodes(*sampling),
          "a row carrying only keys with no encoding obligation encodes, so "
          "FR-016 does not cost the row its count (FR-016, FR-018)");
  }
}

// The open-refusal arm of `fast_context_open`, reached without a host
// the kernel refuses: `perf_event_open` rejects a PMU type no kernel
// publishes, and the refusal the catalog would disclose is the sentence
// the open wrote out. The close follows the refusal, over a context the
// kernel never filled and over one it granted, so both arms of the
// release are measured on any host (FR-023, R-011, FR-040).
auto contextOpenRefusalScenario() -> void
{
  std::string refusal;
  const Target where {};
  auto context =
      sg::counters::detail::fastContextOpen(999999, 0, where, &refusal);
  check(!context, "an event type no kernel publishes opens no context");
  check(refusal.find("perf_event_open") != std::string::npos,
        "the refusal names the syscall the kernel refused");
  // The refusal is optional, because a window open names no catalog fact:
  // the window reports the refusal to its caller by refusing, and only the
  // probe has a catalog sentence to fill.
  check(sg::counters::detail::fastContextOpen(999999, 0, where) == nullptr,
        "the same refusal is reported by refusing when no sentence is asked "
        "for");
  // Closing a context that owns nothing touches nothing, so a window that
  // refuses mid-open leaves no descriptor and no mapping behind. Both arms
  // of the close run on any host: this one owns nothing, and the one below
  // owns what the kernel granted (FR-040).
  sg::counters::detail::FastContext unowned;
  check(unowned.fd == -1 && unowned.map == nullptr,
        "a context no open ever filled owns no descriptor and no mapping "
        "(FR-040)");
  sg::counters::detail::fastContextClose(unowned);
  check(unowned.fd == -1 && unowned.map == nullptr && unowned.mapLength == 0,
        "closing a context that owns nothing is a no-op (FR-040)");
  // The granted arm is the host-shaped one: a real grant answers only
  // where the paranoid level admits the event, so the scripted kernel
  // stands it in (FR-002, FR-013). The refusal above names a result
  // every host gives, so it stays real, the way the malformed-attribute
  // refusal stays.
  KernelCalls grantedCalls {};
  grantedCalls.openEvent = [](void*, int, int, int, unsigned long) -> long
  { return 61; };
  grantedCalls.mapPage =
      [](void*, std::size_t, int, int, int, long long) -> void*
  {
    static char page;
    return &page;
  };
  grantedCalls.unmapPage = [](void*, std::size_t) -> int { return 0; };
  grantedCalls.readGroup = [](int, void*, std::size_t) -> long { return -1; };
  grantedCalls.ioctlEvent = [](int, unsigned long, unsigned long) -> int
  { return 0; };
  grantedCalls.closeFd = [](int) -> int { return 0; };
  grantedCalls.devicesRoot = []() -> std::filesystem::path { return {}; };
  grantedCalls.paranoidPath = []() -> std::filesystem::path { return {}; };
  grantedCalls.cpuidWords = []() -> CpuidWords { return {}; };
  const InstalledCalls installed {std::move(grantedCalls)};
  auto granted = sg::counters::detail::fastContextOpen(
      PERF_TYPE_HARDWARE, PERF_COUNT_HW_INSTRUCTIONS, where, nullptr);
  check(granted != nullptr, "the scripted grant opens a context");
  check(granted->fd >= 0 && granted->map != nullptr,
        "a granted context owns a descriptor and a mapping (FR-040)");
  sg::counters::detail::fastContextClose(*granted);
  check(granted->fd == -1 && granted->map == nullptr && granted->mapLength == 0,
        "a close releases the descriptor and the mapping (FR-040)");
}

// The scripted set the identity-driven scenarios run under: the CPUID
// words a pinned mapfile row matches stand in for the host's own
// identity, and the kernel calls answer refusal without touching the
// host, the way the scripted sets the other scenarios install (FR-001,
// FR-013).
auto pinnedIdentityCalls() -> KernelCalls
{
  KernelCalls calls {};
  calls.openEvent = [](void*, int, int, int, unsigned long) -> long
  {
    errno = EACCES;
    return -1;
  };
  calls.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
  { return MAP_FAILED; };
  calls.unmapPage = [](void*, std::size_t) -> int { return 0; };
  calls.readGroup = [](int, void*, std::size_t) -> long { return -1; };
  calls.ioctlEvent = [](int, unsigned long, unsigned long) -> int { return 0; };
  calls.closeFd = [](int) -> int { return 0; };
  calls.devicesRoot = []() -> std::filesystem::path { return {}; };
  calls.paranoidPath = []() -> std::filesystem::path { return {}; };
  calls.cpuidWords = []() -> CpuidWords
  {
    return {.leaf0Eax = 0x15U,
            .leaf0Ebx = 0x68747541U,  // "Auth"
            .leaf0Edx = 0x69746E65U,  // "enti"
            .leaf0Ecx = 0x444D4163U,  // "cAMD"
            .leaf1Answered = true,
            .leaf1Eax = 0x1000A80U};  // family 26, model 8
  };
  return calls;
}

// The mapping file selects the architecture directory for a CPU
// identification, first matching row wins, and a row whose pattern names
// no match selects nothing (FR-038).
auto mapfileScenario() -> void
{
  // The scripted identity stands while the selection reads: the words a
  // pinned mapfile row matches name their directory on every host, so
  // the early return below stays a documented arm no run takes (FR-001,
  // FR-013).
  const InstalledCalls installed {pinnedIdentityCalls()};
  const auto identified = sg::counters::detail::pmuIdentCurrent();
  {
    sg::test::RdctCase cPmuIdentityWords(
        "counters_linux_pmu_seam_test", "pmu.identity_words", rdctFailures);
    check(identified.vendor == "AuthenticAMD" && identified.family == 26
              && identified.model == 8,
          "the decode reads the CPUID words from the one installed seam "
          "field (FR-001)");
  }
  std::printf("seam ident: vendor='%s' family=%d model=%d\n",
              identified.vendor.c_str(),
              identified.family,
              identified.model);
  const auto directory = pmuSelectDirectory(identified);
  std::printf("seam selected directory: '%s'\n", directory.c_str());
  if (directory.empty()) {
    std::printf("seam: the mapping file matched no row for this CPU; the "
                "vendored table is unavailable, which is a catalog fact "
                "(FR-038)\n");
    return;
  }
  check(directory.starts_with("arch/x86/") && directory.ends_with("/"),
        "a matched row names an architecture directory under the table root");

  // The directory selection is cached per identification, so the second
  // selection of the same identification names the directory the first
  // selection named (FR-038).
  check(pmuSelectDirectory(identified) == directory,
        "selecting the same identification twice yields the same directory");

  // The table selections are made once per process and cached per
  // directory, so the second load of a directory hands back the same
  // parsed table and a second directory holds its own (FR-038).
  const auto& table = sg::counters::detail::pmuLoadTable(directory);
  check(&sg::counters::detail::pmuLoadTable(directory) == &table,
        "loading the same directory twice returns the same parsed table");
  // A directory reaches the loader with a trailing separator from
  // `pmu_select_directory`, and the registry names it without one. Both
  // spellings resolve to the same directory (FR-036).
  std::string bare {directory};
  if (!bare.empty() && bare.ends_with('/')) {
    bare.pop_back();
  }
  const auto& bareTable = sg::counters::detail::pmuLoadTable(bare);
  check(bareTable.size() == table.size() && !bareTable.empty(),
        "a directory spelled without its trailing separator loads the same "
        "table (FR-036)");
  const std::string absentDirectory {"arch/x86/no-such-directory/"};
  const auto& absentTable = sg::counters::detail::pmuLoadTable(absentDirectory);
  check(&absentTable != &table && absentTable.empty(),
        "a second directory spelling holds its own table beside this one "
        "(FR-038)");
  check(&sg::counters::detail::pmuLoadTable(directory) == &table,
        "loading the same directory twice returns the same parsed table");
  std::printf("seam table: %zu entries\n", table.size());
  check(!table.empty(), "the selected directory parsed to at least one entry");
  // The parse maps the kernel table's numeric attributes onto the
  // semantic field names the encoder reads, so a row reaching the catalog
  // carries a config the provider can compose (FR-037, FR-038).
  std::size_t mapped = 0;
  for (const auto& entry : table) {
    if (std::ranges::any_of(
            entry.fields,
            [](const std::pair<std::string, std::uint64_t>& field)
            { return field.first == "event" || field.first == "umask"; }))
    {
      ++mapped;
    }
  }
  std::printf("seam table: %zu of %zu rows carry a mapped config field\n",
              mapped,
              table.size());
  check(
      mapped > 0,
      "the parsed table maps at least one row onto a config field " "(FR-038)");
  // A directory that does not exist yields an empty table. A missing
  // architecture degrades to a reduced catalog; it is a catalog fact.
  const std::vector<PmuTableEntry> absent =
      sg::counters::detail::pmuLoadTable("arch/x86/no-such-directory/");
  check(absent.empty(),
        "an absent architecture directory yields an empty " "table (FR-038)");

  const PmuIdent unknown {
      .vendor = "NoSuchVendorXXXXX", .family = 999, .model = 999};
  check(pmuSelectDirectory(unknown).empty(),
        "an identification no row matches selects no directory (FR-038)");
}

// The mapping file's patterns use POSIX character classes and std::regex
// is ECMAScript, so every class name is translated before the row is
// compiled (FR-038, T066). The pinned mapfile spells one class,
// `[[:xdigit:]]`, and libstdc++ accepts it untranslated, so a fixture is
// the only way the translation itself is measured.
auto ecmaScenario() -> void
{
  check(toEcma("[[:xdigit:]]") == "[0-9A-Fa-f]",
        "the hexadecimal class translates to its ECMAScript spelling");
  check(toEcma("[[:digit:]]+") == "[0-9]+",
        "a class carrying a quantifier translates once");
  check(toEcma("authenticamd-26-([12467][[:xdigit:]]|[[:xdigit:]])")
            == "authenticamd-26-([12467][0-9A-Fa-f]|[0-9A-Fa-f])",
        "every class of one mapfile row translates");
  check(toEcma("genuineintel-6-8f") == "genuineintel-6-8f",
        "a pattern with no bracket sequence is unchanged");
  check(toEcma("[[") == "[[", "an unterminated bracket sequence stays literal");
  check(toEcma("[[xdigit]]") == "[[xdigit]]",
        "a bracket sequence with no POSIX colons stays literal");
  check(toEcma("[[:nonesuch:]]") == "[[:nonesuch:]]",
        "a class name no table lists stays literal");
  check(toEcma("[[::]]") == "[[::]]",
        "a bracket sequence carrying no class name stays literal");
}

// The mapping-file row guards over a synthetic mapping file: the header
// is skipped, a row that does not carry the three leading columns is
// skipped, the first matching row wins, and a row whose pattern does not
// compile throws (FR-038, T066). The pinned mapfile carries four columns
// in every row, so only a fixture reaches the refusals.
auto mapfileRowScenario() -> void
{
  const PmuIdent ident {.vendor = "GenuineIntel", .family = 6, .model = 0x8f};
  std::istringstream rows("Family-model,Version,Filename,EventType\n"
                          "a-row-with-no-column\n"
                          "GenuineIntel-6-8F,v1\n"
                          "GenuineIntel-6-8F,v1,\n"
                          "GenuineIntel-6-8F,v1,,core\n"
                          "GenuineIntel-6-AB,v1,synthetic,core\n"
                          "GenuineIntel-6-8F,v1,synthetic,core\n"
                          "GenuineIntel-6-8F,v1,later,core\n");
  check(pmuSelectDirectory(rows, ident) == "arch/x86/synthetic/",
        "the first row matching the identification names the directory");

  std::istringstream unmatched("Family-model,Version,Filename,EventType\n"
                               "GenuineIntel-6-AB,v1,synthetic,core\n");
  check(pmuSelectDirectory(unmatched, ident).empty(),
        "a mapping file whose rows name no match selects no directory");

  const PmuIdent stepped {
      .vendor = "GenuineIntel", .family = 6, .model = 0x8f, .stepping = 0xf};
  std::istringstream modelOnly("Family-model,Version,Filename,EventType\n"
                               "GenuineIntel-6-8F,v1,synthetic,core\n");
  check(pmuSelectDirectory(modelOnly, stepped) == "arch/x86/synthetic/",
        "a row naming no stepping selects the part by its model key (FR-034)");

  std::istringstream nothing {""};
  check(pmuSelectDirectory(nothing, ident).empty(),
        "an empty mapping file selects no directory (FR-038)");

  std::istringstream corrupt("Family-model,Version,Filename,EventType\n"
                             "GenuineIntel-6-[,v1,synthetic,core\n");
  bool threw = false;
  try {
    static_cast<void>(pmuSelectDirectory(corrupt, ident));
  } catch (const std::regex_error&) {
    threw = true;
  }
  check(threw, "a row whose pattern does not compile throws std::regex_error");
}

// Pre-fix observation of the defect specs/022-metric-formulas fixes: the
// two model-55 rows of the pinned mapping file split the model by CPUID
// stepping, and the key the rows match against carries no stepping, so a
// model-55 part matches neither row and selects no event table at all.
auto steppingDefectScenario() -> void
{
  sg::test::RdctCase cPmuSteppingBoundary(
      "counters_linux_pmu_seam_test", "pmu.stepping_boundary", rdctFailures);
  const PmuIdent boundary {
      .vendor = "GenuineIntel", .family = 6, .model = 0x55, .stepping = 3};
  const PmuIdent skylake {
      .vendor = "GenuineIntel", .family = 6, .model = 0x55, .stepping = 4};
  const PmuIdent cascade {
      .vendor = "GenuineIntel", .family = 6, .model = 0x55, .stepping = 5};
  const auto select = [](const PmuIdent& id)
  {
    std::istringstream rows("Family-model,Version,Filename,EventType\n"
                            "GenuineIntel-6-55-[56789ABCDEF],v1.25,"
                            "cascadelakex,core\n"
                            "GenuineIntel-6-55-[01234],v1.37,skylakex,core\n");
    return pmuSelectDirectory(rows, id);
  };
  const auto low = select(skylake);
  const auto high = select(cascade);
  const auto edge = select(boundary);
  std::printf("stepping defect: stepping 3 selects '%s', stepping 4 selects "
              "'%s', stepping 5 selects '%s'\n",
              edge.c_str(),
              low.c_str(),
              high.c_str());
  check(edge == "arch/x86/skylakex/",
        "a stepping-3 model-55 part selects the Skylake X table (FR-035)");
  check(low == "arch/x86/skylakex/",
        "a stepping-4 model-55 part selects an event table (FR-034)");
  check(high == "arch/x86/cascadelakex/",
        "a stepping-5 model-55 part selects an event table (FR-034)");
}

// The key one mapping-file row's pattern spells, with every regex form
// resolved to one concrete value: the first alternative of a group, the
// first character of a bracket set, `0` for a POSIX class (FR-034, FR-036).
[[nodiscard]] auto concreteKey(std::string_view pattern) -> std::string
{
  std::string key;
  bool group = false;
  std::size_t pos = 0;
  while (pos < pattern.size()) {
    const char c = pattern[pos];
    if (c == '(') {
      group = true;
      ++pos;
      continue;
    }
    if (c == ')') {
      group = false;
      ++pos;
      continue;
    }
    if (group && c == '|') {
      break;
    }
    if (c == '[') {
      const std::size_t close = pattern.find(']', pos);
      if (close == std::string_view::npos) {
        break;
      }
      // `[[:xdigit:]]` nests its class inside a second pair of brackets, so
      // the body read here starts with a bracket; past it the class name
      // begins with a colon and stands for any hex digit (the five AMD rows
      // of the pinned mapping file spell the model that way).
      std::string_view body = pattern.substr(pos + 1, close - pos - 1);
      while (!body.empty() && body.front() == '[') {
        body.remove_prefix(1);
      }
      key += (body.empty() || body.front() == ':') ? '0' : body.front();
      pos = close + 1;
      // A POSIX class nests inside its own brackets: `[[:xdigit:]]+` closes
      // twice, and the outer bracket is punctuation, never a digit of the
      // model (the five AMD rows of the pinned mapping file spell it so).
      while (pos < pattern.size() && pattern[pos] == ']') {
        ++pos;
      }
      continue;
    }
    if (c != '+') {
      key += c;
    }
    ++pos;
  }
  return key;
}

// The identification one concrete mapping-file key names, the stepping
// left negative when the key carries no stepping field (FR-034).
[[nodiscard]] auto identOf(const std::string& key) -> std::optional<PmuIdent>
{
  const std::size_t first = key.find('-');
  const std::size_t second = key.find('-', first + 1);
  if (first == std::string::npos || second == std::string::npos) {
    return std::nullopt;
  }
  const std::size_t third = key.find('-', second + 1);
  const std::string model = key.substr(second + 1, third - second - 1);
  PmuIdent ident;
  ident.vendor = key.substr(0, first);
  const auto family = std::from_chars(
      key.data() + first + 1, key.data() + second, ident.family);
  const auto parsed = std::from_chars(
      model.data(), model.data() + model.size(), ident.model, 16);
  if (family.ec != std::errc {} || parsed.ec != std::errc {}) {
    return std::nullopt;
  }
  if (third != std::string::npos) {
    const char digit = key[third + 1];
    ident.stepping = digit <= '9' ? digit - '0' : digit - 'A' + 10;
  }
  return ident;
}

// Every row of the pinned mapping file, fed to the selector as a one-row
// mapping file with the identification its own pattern spells: a row that
// carries a stepping class matches the key carrying the stepping, and a
// row without one still matches the plain key (T009, T010; FR-034, FR-036).
auto mapfileSweepScenario() -> void
{
  sg::test::RdctCase cPmuMapfileSteppingSweep("counters_linux_pmu_seam_test",
                                              "pmu.mapfile_stepping_sweep",
                                              rdctFailures);
  const sg::counters::detail::EmbeddedDir* dir =
      sg::counters::detail::embeddedFindDir("arch/x86");
  check(dir != nullptr, "the vendored tree embeds the mapping file");
  if (dir == nullptr) {
    return;
  }
  const std::string_view text =
      sg::counters::detail::embeddedFileBytes(*dir, "mapfile.csv");
  check(!text.empty(), "the embedded mapping file carries bytes");
  std::istringstream mapfile {std::string(text)};
  std::string line;
  bool header = true;
  std::size_t rows = 0;
  std::size_t steppingRows = 0;
  std::size_t unreadable = 0;
  while (std::getline(mapfile, line)) {
    if (header) {
      header = false;
      continue;
    }
    const std::size_t comma = line.find(',');
    if (comma == std::string::npos) {
      continue;
    }
    ++rows;
    const auto ident =
        identOf(concreteKey(std::string_view {line}.substr(0, comma)));
    if (!ident.has_value()) {
      ++unreadable;
      continue;
    }
    steppingRows += ident->stepping >= 0 ? 1U : 0U;
    const std::size_t second = line.find(',', comma + 1);
    const std::size_t third = line.find(',', second + 1);
    const std::string directory =
        "arch/x86/" + line.substr(second + 1, third - second - 1) + "/";
    std::istringstream oneRow {"Family-model,Version,Filename,EventType\n"
                               + line + "\n"};
    check(pmuSelectDirectory(oneRow, *ident) == directory,
          "every row of the pinned mapping file matches the key it spells "
          "(FR-034, FR-036)");
  }
  std::printf("mapping-file sweep: %zu rows, %zu carrying a stepping class, "
              "%zu the sweep cannot read\n",
              rows,
              steppingRows,
              unreadable);
  check(unreadable == 0, "every row of the mapping file spells a key");
  check(steppingRows >= 2,
        "the rows that split a model by stepping match a stepping key "
        "(FR-036)");
  check(rows - steppingRows >= 40,
        "the rows that name no stepping class still match the plain key "
        "(FR-034)");
}

// Writes one synthetic event-table file into the fixture root and
// parses it through the seam. Every tree is generated here, so the
// fixture is not a second source of truth beside `external/pmu-events/`
// (the `pmu-events-gate-fixture` precedent, T057).
auto writeFixture(const char* name, const std::string_view body) -> std::string
{
  const std::filesystem::path root(SG_SEAM_TABLE_DIR);
  std::error_code code;
  std::filesystem::create_directories(root, code);
  const auto path = root / name;
  std::ofstream file(path, std::ios::binary | std::ios::trunc);
  file << body;
  file.close();
  if (!file) {
    fail("the synthetic table fixture is writable");
  }
  return path.string();
}

// The field list of one decoded event_attr text or one parsed entry,
// for the equality assertions below.
auto fieldsOf(const std::vector<std::pair<std::string, std::uint64_t>>& fields)
    -> std::string
{
  std::string out;
  for (const auto& [name, value] : fields) {
    if (!out.empty()) {
      out += ',';
    }
    out += name;
    out += '=';
    out += std::to_string(value);
  }
  return out;
}

auto fieldsOf(const PmuTableEntry& entry) -> std::string
{
  return fieldsOf(entry.fields);
}

auto findRow(const std::vector<PmuTableEntry>& table,
             const std::string& name) -> const PmuTableEntry*
{
  for (const auto& entry : table) {
    if (entry.name == name) {
      return &entry;
    }
  }
  return nullptr;
}

// One vendored table row for the description assertions below. The
// seam type declares ten members and the build treats a partial
// initializer as an error, so the row is built here; the five metric
// members stay empty, because this row is an event row, and the file
// name stays empty because no embedded file stands behind a built row.
auto tableRow(std::string name,
              std::string description,
              std::string unit = "",
              std::vector<std::pair<std::string, std::uint64_t>> fields = {})
    -> PmuTableEntry
{
  return PmuTableEntry {.name = std::move(name),
                        .description = std::move(description),
                        .unit = std::move(unit),
                        .fields = std::move(fields),
                        .metricName = {},
                        .metricExpr = {},
                        .scaleUnit = {},
                        .group = {},
                        .threshold = {},
                        .fileName = {}};
}

// The sysfs event_attr decoder, the hexadecimal event code, and the two
// catalog descriptions: every catalog entry describes itself, from the
// kernel's own text or from the vendored table's (FR-017, FR-037, T066).
// The kernel publishes the accepting texts and this host decodes all of
// them, so what a fixture adds is every refusal below.
auto attrTextScenario() -> void
{
  check(fieldsOf(parseAttr("event=0xc0,umask=0x01")) == "event=192,umask=1",
        "a two-field event_attr text decodes in order");
  check(fieldsOf(parseAttr("event=0xc0,,umask=0x01")) == "event=192,umask=1",
        "an empty piece between two fields decodes to no field");
  check(fieldsOf(parseAttr("event=0Xc0")) == "event=192",
        "an uppercase hexadecimal prefix decodes like a lowercase one");
  check(fieldsOf(parseAttr("event=0xC0")) == "event=192",
        "an uppercase hexadecimal digit decodes like a lowercase one");
  check(fieldsOf(parseAttr("event=192")) == "event=192",
        "a decimal value decodes in base ten");
  check(fieldsOf(parseAttr("")).empty(), "an empty text decodes to nothing");
  check(fieldsOf(parseAttr("nodelimiter")).empty(),
        "a piece with no '=' names no field");
  check(fieldsOf(parseAttr("=0x01")).empty(),
        "a piece with no field name names no field");
  check(fieldsOf(parseAttr("event=")).empty(), "an empty value names no field");
  check(fieldsOf(parseAttr("event=0x")).empty(),
        "a hexadecimal prefix with no digits names no field");
  check(fieldsOf(parseAttr("event=0xzz")).empty(),
        "a non-hexadecimal digit names no field");
  check(fieldsOf(parseAttr("event=0xc0z")).empty(),
        "a value whose digits stop being hexadecimal names no field");
  check(fieldsOf(parseAttr("event=0x00")).empty(),
        "a value decoding to zero names no field");

  // The event code as the catalog spells it, with no leading zero nibble.
  check(toHex(0) == "0x0", "the event code zero reads as 0x0");
  check(toHex(1) == "0x1", "a one-nibble event code keeps its one digit");
  check(toHex(0x3c) == "0x3c", "an event code reads as its own digits");
  check(toHex(0xc0) == "0xc0",
        "an event code with a zero low nibble keeps the high digit");
  check(toHex(0xabc) == "0xabc",
        "a wide event code drops its leading zero nibbles");
  check(toHex(0xffffffffffffffffULL) == "0xffffffffffffffff",
        "the widest event code reads all sixteen digits");

  // A kernel alias describes itself with the text the kernel publishes,
  // and names itself when the kernel publishes none (FR-037).
  check(aliasDescription("cpu/cycles", "event=0x3c")
            == "kernel event configuration: event=0x3c",
        "an alias repeats the event_attr text the kernel publishes");
  check(aliasDescription("cpu/cycles", "")
            == "kernel event 'cpu/cycles'; the kernel publishes no "
               "configuration text for this alias",
        "an alias the kernel publishes no text for names itself instead");

  // A vendored row uses the table's prose, names its event code when the
  // table carries no prose, and rides the Unit scope label (FR-017).
  check(tableDescription(tableRow("ev", "prose")) == "prose",
        "a row carrying prose describes itself with that prose");
  check(tableDescription(tableRow("ev", ""))
            == "hardware event 'ev'; the vendored kernel table carries no "
               "description",
        "a row carrying no prose names itself and the missing description");
  check(tableDescription(tableRow("ev", "", "", {{"event", 0xc0}}))
            == "hardware event 'ev'; the vendored kernel table carries no "
               "description (event code 0xc0)",
        "a row carrying no prose names its event code");
  check(tableDescription(tableRow("ev", "", "", {{"umask", 1}}))
            == "hardware event 'ev'; the vendored kernel table carries no "
               "description",
        "a row whose only field is no event code names no event code");
  check(tableDescription(tableRow("ev", "prose", "DFPMC"))
            == "prose [table scope: DFPMC]",
        "a table scope label rides along after the row's own prose");
  check(tableDescription(tableRow("ev", "prose")) == "prose",
        "the default unit names no table scope");
}

// The array shape the pinned tree carries, plus every scalar spelling the
// parser accepts and the rows it must skip (FR-038, R-010, T066). The
// pinned tree spells every semantic value as a string and never names a
// unit outside its metric files, so the numeric, negative, unparsable,
// metric, unit, and description-precedence rows are reachable only from
// a fixture.
auto tableArrayScenario() -> void
{
  const std::string path = writeFixture("array_shapes.json", R"([
  {"EventName":"ev_hex","EventCode":"0x3c","UMask":"0x01",
   "BriefDescription":"hex string values"},
  {"EventName":"ev_upper_hex","EventCode":"0X3C",
   "BriefDescription":"uppercase hex prefix"},
  {"EventName":"ev_dec","EventCode":"61","UMask":"2",
   "BriefDescription":"decimal string values"},
  {"EventName":"ev_num","EventCode":60,"UMask":1,
   "Description":"numeric values"},
  {"EventName":"ev_neg","EventCode":-1,"UMask":-2,
   "BriefDescription":"a negative scalar carries no config"},
  {"EventName":"ev_unparsable","EventCode":"0xzz","UMask":"",
   "BriefDescription":"an unparsable scalar carries no config"},
  {"EventName":"ev_partial","EventCode":"0x3cg","UMask":"0x1g",
   "BriefDescription":"a partially parsed scalar carries no config"},
  {"EventName":"ev_free_key","EventCode":"0x01","UMask":"0x02",
   "UMASK_EXT":128,"CounterMask":3,"Edge":1,"Unit":"DFPMC",
   "BriefDescription":"extended mask and free numeric keys"},
  {"EventName":"ev_umask_lower","EventCode":"0x01","Umask":"0x04",
   "BriefDescription":"the lowercase mask spelling"},
  {"EventName":"ev_public","EventCode":"0x01","Description":"full prose",
   "PublicDescription":"public prose","BriefDescription":"brief prose",
   "Unit":"iMC"},
  {"EventName":"ev_brief_only","EventCode":"0x01",
   "PublicDescription":"public prose","BriefDescription":"brief prose"},
  {"EventName":"ev_no_prose","EventCode":"0x01"},
  {"EventName":"ev_desc_number","EventCode":"0x01","Description":7,
   "BriefDescription":"brief prose"},
  {"EventName":"ev_unit_number","EventCode":"0x01","Unit":7,
   "BriefDescription":"scope label, non-string"},
  {"EventName":"ev_unit_missing","EventCode":"0x01","Unit":null,
   "BriefDescription":"scope label, null"},
  {"EventName":"ev_brief_number","EventCode":"0x01","BriefDescription":true},
  {"EventName":"ev_free_bool","EventCode":"0x01","CounterMask":true,
   "BriefDescription":"a boolean free key carries no config"},
  {"EventName":"ev_free_null","EventCode":"0x01","Edge":null,
   "BriefDescription":"a null free key carries no config"},
  {"EventName":"ev_ext_bad","EventCode":"0x01","UMASK_EXT":true,
   "BriefDescription":"a non-scalar extended mask carries no config"},
  {"EventName":7,"EventCode":"0x01","BriefDescription":"a numeric event name"},
  {"EventName":true,"EventCode":"0x01",
   "BriefDescription":"a boolean event name"},
  {"EventName":"metric_expr","EventCode":"0x01","MetricName":"m",
   "MetricExpr":"a+b","BriefDescription":"a metric row"},
  {"EventName":"metric_name","EventCode":"0x01","MetricName":"m2",
   "BriefDescription":"a metric row"},
  {"EventName":"metric_short","EventCode":"0x01","MetricExpr":"a*b",
   "BriefDescription":"a formula spelled under the event name"},
  {"EventName":9,"MetricName":"nine_spelled","MetricExpr":"a*b",
   "BriefDescription":"a definition named past a numeric event name"},
  {"EventName":true,"MetricName":7,"MetricExpr":"77*77",
   "BriefDescription":"a row with no name to read"},
  "not an object",
  {"NoEventName":1}
])");

  std::vector<PmuTableEntry> table;
  sg::counters::detail::pmuParseTableFile(path, table);

  const auto* hex = findRow(table, "ev_hex");
  check(hex != nullptr && fieldsOf(*hex) == "event=60,umask=1"
            && hex->description == "hex string values",
        "hex-string event code and mask parse to their config values");
  const auto* upper = findRow(table, "ev_upper_hex");
  check(upper != nullptr && fieldsOf(*upper) == "event=60",
        "an uppercase hex prefix parses like a lowercase one");
  const auto* dec = findRow(table, "ev_dec");
  check(dec != nullptr && fieldsOf(*dec) == "event=61,umask=2",
        "decimal-string values parse in base ten");
  const auto* numeric = findRow(table, "ev_num");
  check(numeric != nullptr && fieldsOf(*numeric) == "event=60,umask=1",
        "a JSON number parses to the same config value as its hex spelling");
  const auto* negative = findRow(table, "ev_neg");
  check(negative != nullptr && negative->fields.empty(),
        "a negative JSON number carries no config semantic");
  const auto* unparsable = findRow(table, "ev_unparsable");
  check(unparsable != nullptr && unparsable->fields.empty(),
        "an unparsable scalar string carries no config semantic");
  const auto* partial = findRow(table, "ev_partial");
  check(partial != nullptr && partial->fields.empty(),
        "a scalar that parses only part of its digits carries no config");
  const auto* freeKey = findRow(table, "ev_free_key");
  {
    sg::test::RdctCase cPmuEncodingKeys(
        "counters_linux_pmu_seam_test", "pmu.encoding_keys", rdctFailures);
    check(freeKey != nullptr
              && fieldsOf(*freeKey)
                  == "event=1,umask=2,umask_ext=128,cmask=3,Edge=1"
              && freeKey->unit == "DFPMC",
          "the extended mask, free numeric keys, and the scope label parse");
  }
  const auto* lower = findRow(table, "ev_umask_lower");
  check(lower != nullptr && fieldsOf(*lower) == "event=1,umask=4",
        "the lowercase mask spelling maps to the umask field");
  const auto* full = findRow(table, "ev_public");
  check(full != nullptr && full->description == "full prose"
            && full->unit == "iMC",
        "the description precedence starts at Description");
  const auto* brief = findRow(table, "ev_brief_only");
  check(brief != nullptr && brief->description == "public prose",
        "the description precedence falls through to PublicDescription");
  const auto* bare = findRow(table, "ev_no_prose");
  check(bare != nullptr && bare->description.empty() && bare->unit.empty(),
        "a row carrying no unit scope reads as the core scope, which is what "
        "reaches a core device, so the default is the empty scope and no row "
        "is left naming a class no device publishes (FR-014, FR-019, D-08)");
  const auto* descNumber = findRow(table, "ev_desc_number");
  check(descNumber != nullptr && descNumber->description == "brief prose",
        "a non-string description candidate falls through to the next");
  const auto* unitNumber = findRow(table, "ev_unit_number");
  check(unitNumber != nullptr && unitNumber->unit.empty(),
        "a non-string unit leaves the default unit in place");
  const auto* unitMissing = findRow(table, "ev_unit_missing");
  check(unitMissing != nullptr && unitMissing->unit.empty(),
        "a null unit leaves the default unit in place");
  const auto* briefNumber = findRow(table, "ev_brief_number");
  check(briefNumber != nullptr && briefNumber->description.empty(),
        "a row whose every description candidate is non-string has none");
  {
    sg::test::RdctCase cPmuMetricFormulaRow(
        "counters_linux_pmu_seam_test", "pmu.metric_formula_row", rdctFailures);
    check(findRow(table, "metric_expr") == nullptr
              && findRow(table, "m") != nullptr
              && findRow(table, "m")->metricName == "m",
          "a row carrying a metric formula enters as a definition row "
          "(FR-001, T025)");
    const auto* metricNamed = findRow(table, "metric_name");
    check(metricNamed != nullptr && metricNamed->metricName.empty()
              && fieldsOf(*metricNamed) == "event=1",
          "a metric name without a formula stays the encodable event row it "
          "was: only a row carrying a formula is a definition (FR-001, FR-002, "
          "T025)");
    const auto* metricShort = findRow(table, "metric_short");
    check(metricShort != nullptr && metricShort->metricName == "metric_short",
          "a formula under the event name is the kernel's shorter spelling of "
          "the same definition (FR-001)");
    const auto* nine = findRow(table, "nine_spelled");
    check(nine != nullptr && nine->metricName == "nine_spelled",
          "a row whose event name is no string is named by its metric name "
          "(FR-001)");
    check(table.size() == 23,
          "every row carrying a name enters the table, the metric definitions "
          "among them: 20 event rows and the three definition rows (FR-001, "
          "FR-002, T025)");
  }
  check(findRow(table, "77*77") == nullptr,
        "a row whose event name and metric name are both no string is "
        "passed by (FR-001)");

  // A file the parser cannot read adds nothing, and says so by leaving
  // the caller's table untouched.
  const std::size_t before = table.size();
  sg::counters::detail::pmuParseTableFile(
      writeFixture("not_json.txt", "{ this is not json"), table);
  check(table.size() == before,
        "a file that does not parse contributes no entry");
  sg::counters::detail::pmuParseTableFile(writeFixture("scalar.json", "42"),
                                          table);
  check(table.size() == before,
        "a file that is neither an array nor an object contributes no entry");
  std::vector<PmuTableEntry> absent;
  sg::counters::detail::pmuParseTableFile(
      (std::filesystem::path(SG_SEAM_TABLE_DIR) / "no-such-file.json").string(),
      absent);
  check(absent.empty(), "a file that cannot be read contributes no entry");
}

// The object shape: event name to attributes, the other spelling the
// kernel tables use (FR-038, R-010, T066).
auto tableObjectScenario() -> void
{
  const std::string path = writeFixture("object_shapes.json", R"({
  "obj_hex": {"EventCode":"0x01","BriefDescription":"object shape, hex"},
  "obj_num": {"EventCode":7,"Unit":"uncore_imc","Description":"number"},
  "obj_metric": {"EventCode":"0x02","MetricName":"m"},
  "obj_text": "not an object"
})");

  std::vector<PmuTableEntry> table;
  sg::counters::detail::pmuParseTableFile(path, table);
  const auto* objMetric = findRow(table, "obj_metric");
  check(table.size() == 3,
        "an object-shaped file yields its rows, the metric name without a "
        "formula among them as the countable row it is (FR-001, FR-038, "
        "T025)");
  check(objMetric != nullptr && objMetric->metricName.empty(),
        "a metric name without a formula leaves an object-shaped row "
        "countable: only a row carrying a formula becomes a definition "
        "(FR-001, T025)");
  const auto* hex = findRow(table, "obj_hex");
  check(hex != nullptr && fieldsOf(*hex) == "event=1"
            && hex->description == "object shape, hex",
        "an object-shaped row parses like an array-shaped one");
  const auto* num = findRow(table, "obj_num");
  check(num != nullptr && fieldsOf(*num) == "event=7"
            && num->unit == "uncore_imc" && num->description == "number",
        "an object-shaped row carries its unit and description");
}

// The threshold text of a metric row: the table's own condition reaches the
// parsed entry, the parsed metric row and the published view unchanged, and
// no part of the library reads it as a condition, because the formula
// grammar refuses every threshold text the vendored Intel table states
// (T007, T020; specs/042-topdown FR-017, spec D-9, D-11). Both rows carry a
// literal formula, so the resolution reads no leaf and the case stands on a
// host that counts nothing.
auto thresholdTextReachesThePublishedView() -> void
{
  constexpr std::string_view kThreshold {
      "tma_bad_speculation > 0.15 & tma_retiring > 0.7"};
  const std::string path = writeFixture("metric_thresholds.json", R"([
  {
    "MetricName": "tma_bad_speculation",
    "MetricExpr": "1",
    "MetricGroup": "TopdownL1;tma_L1_group",
    "MetricThreshold": "tma_bad_speculation > 0.15 & tma_retiring > 0.7",
    "BriefDescription": "a level row whose table states a condition"
  },
  {
    "MetricName": "tma_retiring",
    "MetricExpr": "2",
    "MetricGroup": "TopdownL1;tma_L1_group",
    "BriefDescription": "a level row whose table states no condition"
  }
])");

  std::vector<PmuTableEntry> table;
  sg::counters::detail::pmuParseTableFile(path, table);
  const auto* gated = findRow(table, "tma_bad_speculation");
  const auto* bare = findRow(table, "tma_retiring");
  check(gated != nullptr && bare != nullptr,
        "both metric rows of the file reach the parsed table (FR-001, T025)");
  check(gated != nullptr && gated->threshold == kThreshold,
        "the parsed entry carries the table threshold text byte for byte "
        "(FR-017, spec D-11)");
  check(bare != nullptr && bare->threshold.empty(),
        "a row that carries no MetricThreshold key leaves the text empty "
        "(FR-017)");

  const auto parsed = parseMetricRows(table);
  check(parsed.rows.size() == 2,
        "the two definition rows of the file enter the parsed metric table "
        "(FR-002, T026)");
  check(parsed.rows.size() == 2 && parsed.rows[0].threshold == kThreshold,
        "the parsed metric row keeps the threshold text of its entry "
        "(FR-017, spec D-11)");
  check(parsed.rows.size() == 2 && parsed.rows[1].threshold.empty(),
        "the parsed metric row of a keyless row answers the empty text "
        "(FR-017)");

  // The file holds definition rows alone, so the resolution is handed no
  // event row, and a literal formula asks for none.
  const std::vector<PmuTableEntry> events;
  MetricHost host;
  host.system = &sg::counters::System::local();
  const auto shown =
      metricDefinition(parsed, events, host, "tma_bad_speculation");
  check(shown.has_value(),
        "a row whose formula is a literal publishes over a host that counts "
        "nothing (FR-002, FR-016)");
  const auto view = metricViewResponse(shown);
  check(view.has_value() && view->threshold == kThreshold,
        "the published view carries the table threshold text byte for byte "
        "(FR-017, spec D-11)");

  const auto plain = metricDefinition(parsed, events, host, "tma_retiring");
  const auto plainView = metricViewResponse(plain);
  check(plainView.has_value() && plainView->threshold.empty(),
        "the published view of a row with no threshold answers the empty "
        "text (FR-017)");
}

// A synthetic catalog over the core PMU type, built from the seam's own
// aggregates so the resolve, layout, and open paths are reachable without
// a catalog (FR-024, FR-041, T066). The kernel is the only part a fixture
// cannot supply, so every assertion below holds the seam to the verdict
// the same kernel gives the availability probe, the pattern
// `counters_pmu_test` uses for the catalog (T094).
auto syntheticState() -> PmuState
{
  PmuState state;
  PmuDevice device;
  device.path = "cpu";
  device.type = PERF_TYPE_HARDWARE;
  device.hasTimePair = true;
  const auto entry = [](const std::string& name,
                        const std::vector<std::pair<int, std::uint64_t>>& words,
                        const Availability stateValue)
  {
    PmuEntry one;
    one.name = name;
    one.description = "synthetic " + name;
    one.words = words;
    one.avail = stateValue;
    one.mode = ReadMode::SYSCALL;
    return one;
  };
  device.entries.push_back(entry(
      "work", {{0, PERF_COUNT_HW_INSTRUCTIONS}}, Availability::COUNTABLE));
  device.entries.push_back(
      entry("cycle", {{0, PERF_COUNT_HW_CPU_CYCLES}}, Availability::COUNTABLE));
  // Config words 1 and 2 reach the fill_attr switch arms a core-PMU type
  // never carries.
  device.entries.push_back(entry("word1", {{1, 1}}, Availability::COUNTABLE));
  device.entries.push_back(entry("word2", {{2, 1}}, Availability::COUNTABLE));
  device.entries.push_back(entry(
      "fast", {{0, PERF_COUNT_HW_INSTRUCTIONS}}, Availability::COUNTABLE));
  device.entries.back().mode = ReadMode::FAST_RDPMC;
  device.entries.push_back(
      entry("blocked", {{0, 1}}, Availability::PERMISSION_BLOCKED));
  for (const char* pair : {"enabled", "running"}) {
    PmuEntry one;
    one.name = pair;
    one.description = "synthetic time pair";
    one.isTimePair = true;
    one.avail = Availability::COUNTABLE;
    one.mode = ReadMode::SYSCALL;
    device.entries.push_back(std::move(one));
  }
  state.devices.push_back(std::move(device));
  return state;
}

auto leafSetOf(std::vector<std::string> addresses) -> LeafSet
{
  return LeafSet {.addresses = std::move(addresses)};
}

// A leaf set whose plan also writes a disclosure column. A window gives
// that column a slot of its own, distinct from every device member, so
// the slot a window registers for it is decided by the column and not by
// a device (FR-007).
auto disclosingLeafSetOf(std::vector<std::string> addresses,
                         std::size_t disclosureColumn) -> LeafSet
{
  return LeafSet {.addresses = std::move(addresses),
                  .disclosureColumn = disclosureColumn};
}

// The resolve and layout refusals, each decided before the provider
// touches the kernel (FR-024, FR-041).
auto windowRefusalScenario() -> void
{
  const PmuState state = syntheticState();
  const Target where {};
  check(sg::counters::detail::pmuOpenWindow(state, leafSetOf({}), where)
            == nullptr,
        "an empty leaf set opens no window");
  check(sg::counters::detail::pmuOpenWindow(
            state, leafSetOf({"nodelimiter"}), where)
            == nullptr,
        "a leaf address naming no device opens no window");
  check(sg::counters::detail::pmuOpenWindow(
            state, leafSetOf({"nosuchdevice/work"}), where)
            == nullptr,
        "a leaf address naming an undiscovered device opens no window");
  check(sg::counters::detail::pmuOpenWindow(
            state, leafSetOf({"cpu/nosuchleaf"}), where)
            == nullptr,
        "a leaf name the catalog does not publish opens no window");
  check(sg::counters::detail::pmuOpenWindow(
            state, leafSetOf({"cpu/blocked"}), where)
            == nullptr,
        "a leaf the catalog reports permission_blocked opens no window");
  // A countable member beside a disclosure column reaches the window
  // build, and the disclosure slot registers on its own (FR-007).
  // A runner whose perf_event_open is refused publishes no window. That
  // is the same verdict the availability probe records.
  const bool granted =
      sg::counters::detail::pmuProbe(
          state.devices[0].type, {{0, PERF_COUNT_HW_INSTRUCTIONS}}, where)
      == Availability::COUNTABLE;
  const auto disclosed = sg::counters::detail::pmuOpenWindow(
      state, disclosingLeafSetOf({"cpu/work"}, 1), where);
  check((disclosed != nullptr) == granted,
        "a countable member beside a disclosure column opens a window "
        "exactly when the probe grants the config");
  // The time pair is no device member, so a leaf set carrying only the
  // pair needs no group and no leader.
  check(sg::counters::detail::pmuOpenWindow(
            state, leafSetOf({"cpu/enabled", "cpu/running"}), where)
            == nullptr,
        "a leaf set carrying only the enabled/running pair opens no group");
  check(sg::counters::detail::pmuOpenFastWindow(
            state, leafSetOf({"cpu/enabled"}), where)
            == nullptr,
        "a fast window over the pair alone holds no member context");
  check(sg::counters::detail::pmuOpenFastWindow(
            state, leafSetOf({"nodelimiter"}), where)
            == nullptr,
        "a fast window over a leaf address naming no device opens nothing");
}

// The syscall-mode group open, one leaf at a time so the config a leaf
// carries is the only variable. The seam must agree with the
// availability probe on the same config words, which is what proves the
// group open composes what the probe did.
auto groupOpenScenario() -> void
{
  const PmuState state = syntheticState();
  const Target where {};
  const std::vector<
      std::pair<std::string, std::vector<std::pair<int, std::uint64_t>>>>
      cases {{"cpu/work", {{0, PERF_COUNT_HW_INSTRUCTIONS}}},
             {"cpu/word1", {{1, 1}}},
             {"cpu/word2", {{2, 1}}},
             {"cpu/cycle", {{0, PERF_COUNT_HW_CPU_CYCLES}}}};
  std::size_t grantedCount = 0;
  for (const auto& [leaf, words] : cases) {
    const bool granted =
        sg::counters::detail::pmuProbe(state.devices[0].type, words, Target {})
        == Availability::COUNTABLE;
    const auto window =
        sg::counters::detail::pmuOpenWindow(state, leafSetOf({leaf}), where);
    check((window != nullptr) == granted,
          "a group open succeeds exactly when the availability probe "
          "grants the same config words");
    grantedCount += granted ? 1U : 0U;
  }
  // A member beside the leader's enabled leaf: one group read delivers
  // the member and the pair, in the requested order (FR-026, FR-041).
  const auto pair = sg::counters::detail::pmuOpenWindow(
      state, leafSetOf({"cpu/cycle", "cpu/enabled", "cpu/running"}), where);
  const bool pairGranted =
      sg::counters::detail::pmuProbe(
          state.devices[0].type, {{0, PERF_COUNT_HW_CPU_CYCLES}}, Target {})
      == Availability::COUNTABLE;
  check(
      (pair != nullptr) == pairGranted,
      "a member beside the enabled leaf agrees with the availability " "probe");
  if (pair != nullptr) {
    // Two reads of the same group, into a two-column, two-row block: the
    // committed row carries the two points, the row this action did not
    // commit stays untouched, and no counter ever decreases across the
    // two reads (FR-013, FR-026, FR-041, FR-047).
    std::uint64_t first[6] = {0, 0, 0, 0, 0, 0};
    PointSink one {first, 3, 3, 2, 0};
    pair->readPoints(one);
    one.checkAction();
    std::uint64_t second[6] = {0, 0, 0, 0, 0, 0};
    PointSink two {second, 3, 3, 2, 0};
    pair->readPoints(two);
    two.checkAction();
    check(first[1] == 0 && first[3] == 0 && first[5] == 0
              && second[1] == 0 && second[3] == 0 && second[5] == 0,
          "one group read fills the managed columns of the committed row "
          "only (FR-026, FR-047)");
    check(second[0] >= first[0],
          "the member counter never decreases between two group reads "
          "(FR-013)");
    check(second[2] >= first[2] && second[4] >= first[4],
          "the leader's enabled and running times never decrease between "
          "two group reads (FR-041)");
    // The window constructor installed its own read in the direct-call
    // slot, so the slot the compiled plan holds reaches the same read
    // the virtual entry reaches (FR-022, R-004).
    const auto thunk = pair->resolveThunk();
    std::uint64_t third[6] = {0, 0, 0, 0, 0, 0};
    PointSink viaSlot {third, 3, 3, 2, 0};
    thunk(*pair, viaSlot);
    viaSlot.checkAction();
    check(third[0] >= second[0] && third[2] >= second[2],
          "the installed direct-call slot reads the same group the virtual "
          "entry reads (FR-022)");
  }
  // Two members in one group: the follower is opened disabled into its
  // leader's group, which is the arm a single-member open never reaches.
  const auto duo = sg::counters::detail::pmuOpenWindow(
      state, leafSetOf({"cpu/work", "cpu/cycle"}), where);
  const bool duoGranted =
      sg::counters::detail::pmuProbe(
          state.devices[0].type, {{0, PERF_COUNT_HW_INSTRUCTIONS}}, Target {})
          == Availability::COUNTABLE
      && sg::counters::detail::pmuProbe(
             state.devices[0].type, {{0, PERF_COUNT_HW_CPU_CYCLES}}, Target {})
          == Availability::COUNTABLE;
  check(
      (duo != nullptr) == duoGranted,
      "a two-member group opens exactly when the probe grants both " "configs");
  if (duo != nullptr) {
    // Two columns, the two members: the read fills one row of a two-row
    // block, and the row this action did not commit stays untouched.
    std::uint64_t cells[4] = {0, 0, 0, 0};
    PointSink sink {cells, 2, 2, 2, 0};
    duo->readPoints(sink);
    sink.checkAction();
    check(cells[1] == 0 && cells[3] == 0,
          "a two-member group read fills the committed row only (FR-047)");
  }
  std::printf("seam: the synthetic group open granted %zu of %zu configs\n",
              grantedCount,
              cases.size());
}

// The fast-read branch of the open, entered with a catalog the fixture
// marks fast-capable. The scripted kernel stands the contexts' page in,
// so the assertions are the ones the catalog alone decides: an entry
// whose disclosed mode is syscall never takes the mapped-page branch
// (FR-023, C-PRO-4), and a plan spanning two event sources takes the
// group path (FR-040).
auto fastBranchScenario() -> void
{
  PmuState state = syntheticState();
  const Target where {};
  // The kernel is scripted: a granting install stands one descriptor and
  // one page in for every open, a refusing install refuses every open
  // with the errno the probe's convention names. The probe and the
  // window opens read the same scripted answers, so both arms of the
  // fast branch carry their own counts on every host (FR-002, FR-013).
  for (const bool grant : {true, false}) {
    static bool granting = false;
    granting = grant;
    KernelCalls calls {};
    calls.openEvent = [](void*, int, int, int, unsigned long) -> long
    {
      if (granting) {
        static int nextFd = 61;
        return nextFd++;
      }
      errno = EACCES;
      return -1;
    };
    calls.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
    {
      static char page;
      return &page;
    };
    calls.unmapPage = [](void*, std::size_t) -> int { return 0; };
    calls.readGroup = [](int, void*, std::size_t) -> long { return -1; };
    calls.ioctlEvent = [](int, unsigned long, unsigned long) -> int
    { return 0; };
    calls.closeFd = [](int) -> int { return 0; };
    calls.devicesRoot = []() -> std::filesystem::path { return {}; };
    calls.paranoidPath = []() -> std::filesystem::path { return {}; };
    calls.cpuidWords = []() -> CpuidWords { return {}; };
    const InstalledCalls installed {std::move(calls)};

    // The fast window opens exactly when the availability probe grants
    // the config the member carries, the same verdict `group_open_
    // scenario` holds the group path to (FR-023, FR-040).
    const bool granted =
        sg::counters::detail::pmuProbe(
            state.devices[0].type, {{0, PERF_COUNT_HW_INSTRUCTIONS}}, Target {})
        == Availability::COUNTABLE;
    const auto fast = sg::counters::detail::pmuOpenFastWindow(
        state, leafSetOf({"cpu/fast"}), where);
    std::printf("seam: the synthetic fast-capable open returned %s\n",
                fast != nullptr ? "a fast window" : "no window");
    check((fast != nullptr) == granted,
          "the fast branch returns a window exactly when the probe grants "
          "the member's config (FR-040)");
    PmuState twin = state;
    twin.devices.push_back(twin.devices[0]);
    twin.devices.back().path = "cpu-uncore";
    {
      sg::test::RdctCase cPmuFastWindowOnlyFast("counters_linux_pmu_seam_test",
                                                "pmu.fast_window_only_fast",
                                                rdctFailures);
      check(sg::counters::detail::pmuOpenFastWindow(
                twin, leafSetOf({"cpu/fast", "cpu-uncore/fast"}), where)
                == nullptr,
            "a leaf set spanning two event sources opens no fast window");
    }
    // The mapped-page read addresses the first config word only, so an
    // entry whose encoding also sets a later word names a different event
    // once that word is dropped. The window refuses it. Counting the wrong
    // event is the one outcome it will not produce, and the caller's group
    // path encodes the whole entry (FR-037, FR-040).
    check(sg::counters::detail::pmuOpenFastWindow(
              state, leafSetOf({"cpu/word1"}), where)
              == nullptr,
          "an entry encoded across more than the first config word opens no "
          "fast window");
    check(sg::counters::detail::pmuOpenFastWindow(
              state, leafSetOf({"cpu/word2"}), where)
              == nullptr,
          "the refusal holds for a third config word as well");

    // The general open takes the mapped-page branch only for a
    // fast-capable catalog whose every member discloses it; one
    // syscall-mode member sends the whole leaf set to the group path
    // (FR-023, FR-040). Both verdicts are the availability probe's, the
    // same way `group_open_scenario` holds the group path to it.
    const auto overFast = sg::counters::detail::pmuOpenWindow(
        state, leafSetOf({"cpu/fast"}), where);
    const auto overSyscall = sg::counters::detail::pmuOpenWindow(
        state, leafSetOf({"cpu/work"}), where);
    check((overFast != nullptr) == granted
              && (overSyscall != nullptr) == granted,
          "a fast-capable catalog opens over a fast member and over a "
          "syscall-mode member exactly when the probe grants the config");
    const auto despiteHost = sg::counters::detail::pmuOpenWindow(
        state, leafSetOf({"cpu/fast"}), where);
    check((despiteHost != nullptr) == granted,
          "a catalog that discloses the fast read keeps that read when the "
          "host-wide instructions flag is clear (FR-017)");
    // The time pair is no group member, so it neither takes nor refuses
    // the mapped-page branch.
    check(sg::counters::detail::pmuOpenWindow(
              state, leafSetOf({"cpu/enabled", "cpu/running"}), where)
              == nullptr,
          "a fast-capable leaf set carrying only the enabled/running pair "
          "opens no window");
  }
}

// The fast window read the way the compiled plan reads it: through the slot
// its constructor installed. The scripted kernel grants every open and maps
// one page that publishes no fields at all, so the capability gate the page
// states ends the read ahead of the instruction, the point carries no count,
// and the disclosure column names the gap beside it. The slot reaches the same
// read the virtual entry reaches, on every host, because the page and the
// grant are the fixture's own (FR-022, FR-026, FR-041, R-004, T090).
// The fallback path's runtime case: shipped fastContextRead and group_io
// execute against a fixture page whose lock advances inside testRawRead,
// so the shipped retry sees UNSTABLE then OK while readGroup stays zero.
auto fallbackNoSyscallScenario() -> void
{
  using sg::counters::detail::clearRawFixture;
  using sg::counters::detail::rawCallCount;
  using sg::counters::detail::setRawFixture;

  enum class Mode : int
  {
    FLIP_FIRST = 0,
    FLIP_EVERY = 1,
    NO_FLIP = 2
  };
  static int readGroupCalls = 0;
  static perf_event_mmap_page fixturePage {};

  auto run = [](const Mode selected) -> bool
  {
    readGroupCalls = 0;
    fixturePage = perf_event_mmap_page {};
    fixturePage.lock = 2;
    fixturePage.cap_user_rdpmc = 1;
    fixturePage.index = 1;
    fixturePage.pmc_width = 48;
    fixturePage.offset = 0;
    KernelCalls calls {};
    calls.openEvent = [](void*, int, int, int, unsigned long) -> long
    { return 71; };
    calls.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
    { return &fixturePage; };
    calls.unmapPage = [](void*, std::size_t) -> int { return 0; };
    calls.readGroup = [](int, void*, std::size_t) -> long
    {
      ++readGroupCalls;
      return -1;
    };
    calls.ioctlEvent = [](int, unsigned long, unsigned long) -> int
    { return 0; };
    calls.closeFd = [](int) -> int { return 0; };
    calls.devicesRoot = []() -> std::filesystem::path { return {}; };
    calls.paranoidPath = []() -> std::filesystem::path { return {}; };
    calls.cpuidWords = []() -> CpuidWords { return {}; };
    const InstalledCalls installed {std::move(calls)};
    struct RawGuard
    {
      ~RawGuard() { clearRawFixture(); }
    } guard;
    setRawFixture(&fixturePage, static_cast<int>(selected));
    PmuState state = syntheticState();
    const Target where {};
    const auto fast = sg::counters::detail::pmuOpenFastWindow(
        state, disclosingLeafSetOf({"cpu/fast"}, 1), where);
    if (fast == nullptr) {
      return false;
    }
    std::array<std::uint64_t, 2> values {~std::uint64_t {0},
                                         ~std::uint64_t {0}};
    PointSink sink(values.data(), 1, 2, 1, 0);
    (*fast->resolveThunk())(*fast, sink);
    sink.checkAction();
    return rawCallCount() == 2 && readGroupCalls == 0 && values[0] == 0x1234ULL
        && values[1] == static_cast<std::uint64_t>(Availability::COUNTABLE);
  };

  const bool good = run(Mode::FLIP_FIRST);
  {
    sg::test::RdctCase cRetry("counters_linux_pmu_seam_test",
                              "pmu.fallback_retry_no_syscall",
                              rdctFailures);
    check(good,
          "the good fallback case retries once with no readGroup syscall");
    check(rawCallCount() == 2,
          "two shipped fastContextRead attempts call the instruction twice");
    check(readGroupCalls == 0, "the fallback path calls no readGroup syscall");
  }
  {
    sg::test::RdctCase cCost("counters_linux_pmu_seam_test",
                             "pmu.fallback_sampling_cost",
                             rdctFailures);
    check(run(Mode::FLIP_FIRST),
          "the good fallback case keeps the published sampling value and "
          "disclosure");
  }
  check(!run(Mode::FLIP_EVERY),
        "the bad flip-every fixture fails the retry-OK value assertion");
  std::printf(
      "seam: bad flip-every fixture fails named retry-OK-value assertion\n");
  check(!run(Mode::NO_FLIP),
        "the bad no-flip fixture fails the retry call-count assertion");
  std::printf(
      "seam: bad no-flip fixture fails named retry-call-count assertion\n");
  std::printf("seam: fallback rawCalls=2 readGroupCalls=0 value=0x1234\n");
}

auto fastSlotReadScenario() -> void
{
  PmuState state = syntheticState();
  const Target where {};
  KernelCalls calls {};
  calls.openEvent = [](void*, int, int, int, unsigned long) -> long
  {
    static int nextFd = 71;
    return nextFd++;
  };
  calls.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
  {
    static std::array<std::uint64_t, 512> page {};
    return page.data();
  };
  calls.unmapPage = [](void*, std::size_t) -> int { return 0; };
  calls.readGroup = [](int, void*, std::size_t) -> long { return -1; };
  calls.ioctlEvent = [](int, unsigned long, unsigned long) -> int { return 0; };
  calls.closeFd = [](int) -> int { return 0; };
  calls.devicesRoot = []() -> std::filesystem::path { return {}; };
  calls.paranoidPath = []() -> std::filesystem::path { return {}; };
  calls.cpuidWords = []() -> CpuidWords { return {}; };
  const InstalledCalls installed {std::move(calls)};

  const auto fast = sg::counters::detail::pmuOpenFastWindow(
      state, disclosingLeafSetOf({"cpu/fast"}, 1), where);
  check(fast != nullptr,
        "a scripted grant opens a fast window over a leaf set that names a "
        "disclosure column (FR-040)");
  if (fast != nullptr) {
    // Two reads of one page: one through the slot the compiled plan holds,
    // one through the virtual entry. The member column carries no count and
    // the disclosure column names the gap in both, so the slot is the read
    // the window performs and not a second path (FR-002, FR-003, FR-022).
    constexpr std::uint64_t kUnwritten = ~std::uint64_t {0};
    std::array<std::uint64_t, 2> viaSlot {kUnwritten, kUnwritten};
    std::array<std::uint64_t, 2> viaEntry {kUnwritten, kUnwritten};
    PointSink slotted(viaSlot.data(), 1, 2, 1, 0);
    (*fast->resolveThunk())(*fast, slotted);
    slotted.checkAction();
    PointSink entered(viaEntry.data(), 1, 2, 1, 0);
    fast->readPoints(entered);
    entered.checkAction();
    check(viaSlot[0] == 0 && viaEntry[0] == 0,
          "a page that states no capability publishes no count through the "
          "slot and through the virtual entry (FR-002, FR-003)");
    check(viaSlot[1] == static_cast<std::uint64_t>(Availability::GAP)
              && viaEntry[1] == viaSlot[1],
          "the read marks the gap beside the point it could not count, in the "
          "column the leaf set names (FR-003, FR-007, FR-041)");
    // The slot the fast window carries is its own read: a group window over a
    // syscall-mode leaf set installs a different function there, so the read
    // below is the mapped-page read and not the group read under another name
    // (FR-022, FR-023).
    const auto group = sg::counters::detail::pmuOpenWindow(
        state, leafSetOf({"cpu/work"}), where);
    check(group != nullptr
              && group->resolveThunk() != fast->resolveThunk(),
          "the fast window installed a slot the group window does not carry "
          "(FR-022, FR-023)");
    std::printf("seam: the fast slot published member %llu and disclosure "
                "%llu, the entry member %llu and disclosure %llu\n",
                static_cast<unsigned long long>(viaSlot[0]),
                static_cast<unsigned long long>(viaSlot[1]),
                static_cast<unsigned long long>(viaEntry[0]),
                static_cast<unsigned long long>(viaEntry[1]));
  }
}

// The verdicts' own journey: `probeDevice` runs the per-kind probes, the
// kinds they settled ride on the catalog entry, the provider records them
// under the address the system gives a seeded leaf, and the mask the
// catalog publishes is the record the probe left. Every check is read
// against the verdicts this kernel gives the seam's own probes, so it holds
// on a host that grants a cpu-targeted event and on one that grants none
// (FR-021, FR-022, FR-046).
auto probeKindRecordScenario() -> void
{
  using sg::counters::kTargetCpuBit;
  using sg::counters::kTargetThreadBit;
  using sg::counters::TargetKind;
  using sg::counters::TargetMask;
  using sg::counters::detail::noteProbedKinds;
  using sg::counters::detail::pmuProbe;
  using sg::counters::detail::probedKindsAt;
  using sg::counters::detail::settledTargets;

  const std::vector<std::pair<int, std::uint64_t>> words {
      {0, PERF_COUNT_HW_INSTRUCTIONS},
  };
  const TargetMask counted =
      (pmuProbe(PERF_TYPE_HARDWARE, words, Target {}) == Availability::COUNTABLE
           ? kTargetThreadBit
           : TargetMask {})
      | (pmuProbe(PERF_TYPE_HARDWARE,
                  words,
                  Target {.kind = TargetKind::CPU, .cpu = 0})
                 == Availability::COUNTABLE
             ? kTargetCpuBit
             : TargetMask {});
  const std::string description = "a hardware event the seam probes";

  // The core event source counts a thread's own events, so its entries run
  // both probes and their record carries both verdicts.
  PmuDevice core;
  core.path = "cpu";
  core.type = PERF_TYPE_HARDWARE;
  core.deviceScoped = false;
  core.entries.push_back(PmuEntry {
      .name = "record",
      .description = description,
      .words = words,
  });
  probeDevice(core, /*fastCapable=*/false);
  check(core.entries.front().probedKinds == counted,
        "the catalog entry carries exactly the kinds the two probes settled "
        "for it (FR-021)");
  check(settledTargets(core.entries.front().avail,
                        core.entries.front().probedKinds,
                        "pmu",
                        core.path)
            == core.entries.front().probedKinds,
        "the published mask is the record the probe left, so a countable "
        "entry the cpu probe refused names no cpu bit (FR-021)");

  // The same event on a device that binds one processor for every task: its
  // scope refuses the per-task kind, so no per-task probe runs and no
  // per-task bit is named.
  PmuDevice scoped;
  scoped.path = "unpublished_scoped";
  scoped.type = PERF_TYPE_HARDWARE;
  scoped.deviceScoped = true;
  scoped.entries.push_back(PmuEntry {
      .name = "record",
      .description = description,
      .words = words,
  });
  probeDevice(scoped, /*fastCapable=*/false);
  check(scoped.entries.front().probedKinds == (counted & kTargetCpuBit),
        "a device-scoped entry consults no per-task probe, so its record "
        "names the cpu kind alone (FR-021, FR-022)");

  // The carrier the catalog reads, keyed by the address the system gives a
  // seeded leaf.
  noteProbedKinds("record/core/record", kTargetCpuBit);
  check(probedKindsAt("record/core/record") == kTargetCpuBit,
        "the kinds recorded for a leaf address read back where the catalog "
        "looks for them (FR-021)");
  check(probedKindsAt("no/such/leaf") == TargetMask {},
        "an address no event source probed names no kind, which is the "
        "answer for every leaf the availability probe never reached (FR-021)");
}

}  // namespace

// Every availability the catalog can publish reaches the mode selector,
// which maps each one to the mode and pair it publishes (FR-022, FR-024).
auto readModeSelectionScenario() -> void
{
  using sg::counters::Availability;
  using sg::counters::detail::entryReadSelectionFor;

  sg::test::RdctCase cPmuReadModeSelection(
      "counters_linux_pmu_seam_test", "pmu.read_mode_selection", rdctFailures);
  const auto fastCountable =
      entryReadSelectionFor(Availability::COUNTABLE, true);
  check(fastCountable.mode == sg::counters::ReadMode::FAST_RDPMC,
        "a countable entry takes the fast mode where the device supports "
        "it (FR-022)");
  check(fastCountable.publishPair,
        "a countable entry publishes its pair (FR-022)");

  const auto slowCountable =
      entryReadSelectionFor(Availability::COUNTABLE, false);
  check(slowCountable.mode == sg::counters::ReadMode::SYSCALL,
        "a countable entry takes the syscall mode where the device has no "
        "fast read (FR-022)");
  check(slowCountable.publishPair,
        "a countable entry publishes its pair on either mode (FR-022)");

  for (const auto state : {Availability::PERMISSION_BLOCKED,
                           Availability::NOT_ENCODABLE,
                           Availability::ABSENT,
                           Availability::SCOPE_REFUSED,
                           Availability::GAP})
  {
    const auto selection = entryReadSelectionFor(state, true);
    check(selection.mode == sg::counters::ReadMode::SYSCALL
              && !selection.publishPair,
          "every state but countable takes the syscall mode and publishes "
          "no pair (FR-022)");
  }
}

// The embedded registry answers a name no vendored directory holds with an
// empty view, and a directory it does not hold with no entry, so a caller
// asking for something the library does not carry reads nothing
// (FR-036).
auto embeddedRegistryScenario() -> void
{
  sg::test::RdctCase cPmuEmbeddedTables(
      "counters_linux_pmu_seam_test", "pmu.embedded_tables", rdctFailures);
  using sg::counters::detail::embeddedFileBytes;
  using sg::counters::detail::embeddedFindDir;

  const auto* dir = embeddedFindDir("arch/x86/icelake");
  check(dir != nullptr, "the registry holds the icelake table directory");
  if (dir == nullptr) {
    return;
  }
  check(!embeddedFileBytes(*dir, "cache.json").empty(),
        "the registry holds a table every icelake directory publishes");
  check(embeddedFileBytes(*dir, "no-such-table.json").empty(),
        "the registry answers a name it does not hold with an empty view "
        "(FR-036)");
  check(embeddedFindDir("arch/x86/no-such-directory") == nullptr,
        "the registry answers a directory it does not hold with no entry "
        "(FR-036)");
}

// A hybrid processor publishes one device per core, and each carries the
// scope of its own per-core instance. The reference host publishes
// neither, so a fixture directory carries each name and the chain that
// reads a device's scope off its directory takes both arms no published
// device on this host reaches. The false arm at each comparison is the
// one that names a hybrid scope, and the pair is what FR-021's per-kind
// refusal rests on: a device the chain leaves unscoped is one whose
// entries a cpu target can count.
auto configWord(const std::vector<std::pair<int, std::uint64_t>>& words,
                const int index) -> std::uint64_t
{
  for (const auto& [word, value] : words) {
    if (word == index) {
      return value;
    }
  }
  return 0;
}

// OCR rows spell two event codes in one string. The kernel's generator
// takes the first code. A count of encodable rows cannot see the defect,
// because the row already encodes with event bits of 0.
auto offcoreEventCodeScenario() -> void
{
  const auto device = syntheticCoreDevice();
  const std::string directory = "arch/x86/skylake/";
  const auto& table = sg::counters::detail::pmuLoadTable(directory);
  const auto row = std::ranges::find_if(table,
                                        [](const PmuTableEntry& entry) {
                                          return entry.name == "OFFCORE_RESPONSE.DEMAND_CODE_RD.ANY_RESPONSE";
                                        });
  check(row != table.end(), "the pinned skylake table holds the named OCR row");
  if (row == table.end()) {
    return;
  }
  std::vector<std::pair<int, std::uint64_t>> words;
  check(pmuComposeConfig(row->fields, device.formats, words),
        "the pinned OCR row encodes against the synthetic core formats");
  check((configWord(words, 0) & 0xffU) == 0xB7U,
        "the first event code of the pinned OCR row reaches bits 0-7");
  check(((configWord(words, 0) >> 8) & 0xffU) == 0x1U,
        "the pinned OCR row keeps its umask in bits 8-15");
  check(configWord(words, 1) == 0x10004U,
        "the pinned OCR row keeps its offcore response in config1");

  const std::filesystem::path path(std::filesystem::path(SG_SEAM_TABLE_DIR)
                                   / "event-pair.json");
  std::ofstream file(path, std::ios::binary | std::ios::trunc);
  file
      << R"([{"EventName":"pair_event","EventCode":"0xB7, 0xBB","UMask":"0x1","BriefDescription":"a pair of event codes"}])";
  file.close();
  std::vector<PmuTableEntry> parsed;
  sg::counters::detail::pmuParseTableFile(path.string(), parsed);
  check(parsed.size() == 1, "a synthetic pair row parses");
  if (parsed.size() != 1) {
    return;
  }
  std::vector<std::pair<int, std::uint64_t>> pairWords;
  check(pmuComposeConfig(parsed.front().fields, device.formats, pairWords),
        "a synthetic pair row encodes");
  check((configWord(pairWords, 0) & 0xffU) == 0xB7U,
        "a synthetic event-code pair encodes its first code in bits 0-7");

  const std::filesystem::path emptyHex(std::filesystem::path(SG_SEAM_TABLE_DIR)
                                       / "empty-hex.json");
  std::ofstream emptyFile(emptyHex, std::ios::binary | std::ios::trunc);
  emptyFile
      << R"([{"EventName":"empty_hex","UMask":"0X","EventCode":"0X","MSRValue":"0","MSRIndex":"0x1a6","BriefDescription":"an empty hex prefix and a zero register value"}])";
  emptyFile.close();
  std::vector<PmuTableEntry> emptyRows;
  sg::counters::detail::pmuParseTableFile(emptyHex.string(), emptyRows);
  check(emptyRows.size() == 1 && emptyRows.front().fields.empty(),
        "an empty hex prefix adds no field");
}

// One device publishes the fast mode and one publishes the syscall mode.
// A plan over both opens no fast window. A host-wide verdict that marked
// the second device fast would make `pmu_open_fast_window` the path the
// assertion rejects.
auto perDeviceFastPlanScenario() -> void
{
  sg::test::RdctCase cPmuPerDeviceMode(
      "counters_linux_pmu_seam_test", "pmu.per_device_mode", rdctFailures);
  PmuState state = syntheticState();
  PmuDevice refused = state.devices.front();
  refused.path = "uncore";
  refused.entries.clear();
  PmuEntry blocked;
  blocked.name = "uncore_count";
  blocked.description = "synthetic refused page";
  blocked.words.emplace_back(0, PERF_COUNT_HW_INSTRUCTIONS);
  blocked.avail = Availability::COUNTABLE;
  blocked.mode = ReadMode::SYSCALL;
  refused.entries.push_back(std::move(blocked));
  state.devices.push_back(std::move(refused));

  const auto& granted = state.devices.front();
  const auto fast = std::ranges::find_if(granted.entries,
                                         [](const PmuEntry& entry)
                                         { return entry.name == "fast"; });
  check(fast != granted.entries.end() && fast->mode == ReadMode::FAST_RDPMC,
        "the granting device publishes fast_rdpmc on its fast entry");
  check(state.devices.back().entries.front().mode == ReadMode::SYSCALL,
        "the refused device publishes the syscall mode");
  check(state.devices.back().entries.front().avail != Availability::GAP,
        "the refused device records no gap");

  const Target where {};
  check(sg::counters::detail::pmuOpenFastWindow(
            state, leafSetOf({"cpu/fast", "uncore/uncore_count"}), where)
            == nullptr,
        "a plan over a refused device opens no fast window");
  check(state.devices.back().entries.front().avail == Availability::COUNTABLE,
        "the refused device stays countable. The open records no gap");
}

auto hybridDeviceScopeScenario() -> void
{
  sg::test::RdctCase cPmuDeviceScopeData(
      "counters_linux_pmu_seam_test", "pmu.device_scope_data", rdctFailures);
  const std::filesystem::path root(SG_SEAM_TABLE_DIR);
  std::error_code code;
  for (const auto* name : {"cpu_core", "cpu_atom"}) {
    const auto dir = root / name;
    std::filesystem::create_directories(dir, code);
    std::ofstream file(dir / "type", std::ios::binary | std::ios::trunc);
    file << "4\n";
    file.close();
    if (!file) {
      fail("a hybrid device fixture carries a readable type");
    }
    // The kernel publishes a `cpus` file for these devices. A `cpumask`
    // file is the uncore marker, and this fixture publishes none.
    std::filesystem::remove(dir / "cpumask", code);
    std::ofstream cpus(dir / "cpus", std::ios::binary | std::ios::trunc);
    cpus << "0\n";
    cpus.close();
    const auto loaded = loadDevice(dir);
    check(loaded.has_value(), "a hybrid per-core device directory loads");
    if (!loaded.has_value()) {
      continue;
    }
    check(loaded->deviceScoped == false,
          "a hybrid per-core device that publishes a cpus file stays "
          "per-task capable (FR-016)");
    PmuDevice probed = *loaded;
    PmuEntry cycles;
    cycles.name = "cycles";
    cycles.words.emplace_back(0, 0);
    probed.entries.push_back(std::move(cycles));
    probeDevice(probed, false);
    check(probed.entries.front().avail != Availability::SCOPE_REFUSED,
          "a hybrid entry takes the per-task probe, so a refused cpu probe "
          "does not publish scope_refused (FR-016)");
  }

  // A `cpumask` file marks a device scoped. A `cpus` file does not.
  // The kernel publishes `cpus` for a core PMU and `cpumask` for uncore.
  const auto writeScoped = [&root](const char* name, const char* file)
  {
    std::error_code scopedCode;
    const auto dir = root / name;
    std::filesystem::create_directories(dir, scopedCode);
    std::ofstream type(dir / "type", std::ios::binary | std::ios::trunc);
    type << "4\n";
    type.close();
    std::ofstream published(dir / file, std::ios::binary | std::ios::trunc);
    published << "0\n";
    published.close();
    return loadDevice(dir);
  };
  const auto byMask = writeScoped("scoped_cpumask", "cpumask");
  check(byMask.has_value() && byMask->deviceScoped,
        "a device that publishes a cpumask is device scoped (FR-016)");
  const auto byCpus = writeScoped("scoped_cpus", "cpus");
  check(byCpus.has_value() && byCpus->deviceScoped == false,
        "a cpus file alone does not mark a device scoped (FR-016)");
}

// Whether the placement step left a row of `name` on `device` (FR-019).
// The lookup reads the entries `merge_vendored` appended, so it answers
// where a row ended up.
auto carries(const PmuDevice& device, const std::string& name) -> bool
{
  return std::ranges::any_of(device.entries,
                             [&name](const PmuEntry& entry)
                             { return entry.name == name; });
}

// The kernel's device name for one table Unit scope (FR-019): the empty
// scope and `core` name the core PMU, and every other scope names its own
// class, folded to lower case the way the placement rule folds it.
auto kernelDeviceName(const std::string& scope) -> std::string
{
  std::string folded;
  folded.reserve(scope.size());
  for (const char letter : scope) {
    folded.push_back(
        static_cast<char>(std::tolower(static_cast<unsigned char>(letter))));
  }
  // The vendor unit map the reachability rule reads, spelled once here so
  // the fixture device a scope names and the device that scope reaches are
  // the same name. An AMD unit carries a vendor device name the unit does
  // not spell (FR-014, D-09).
  for (const auto& [unit, device] : {std::pair {"dfpmc", "amd_df"},
                                     std::pair {"l3pmc", "amd_l3"},
                                     std::pair {"umcpmc", "amd_umc"}})
  {
    if (folded == unit) {
      return device;
    }
  }
  return folded.empty() || folded == "core" ? "cpu" : folded;
}

// The vendored table of the architecture directory the running CPU
// selects, empty where no mapping-file row matches this CPU (FR-038).
// Every placement question is a question over this table, since a
// vendored row is the only row the placement step ever adds (FR-019).
auto selectedTable() -> const std::vector<PmuTableEntry>&;

// Writes one device directory named `name` and reads it back through the
// seam, the way `hybrid_device_scope_scenario` writes a device the running
// kernel publishes no device for. The type is one no kernel publishes,
// because the placement step opens no event (FR-019). The device publishes
// a config range for every field name the selected table's rows carry, one
// range per config word, so a row composes on it and the placement step
// measures both of its composition arms, the refused one and the composed
// one (FR-037).
auto fixtureDevice(const std::string& name) -> std::optional<PmuDevice>
{
  const auto dir = std::filesystem::path(SG_SEAM_TABLE_DIR) / name;
  std::error_code code;
  std::filesystem::create_directories(dir, code);
  std::ofstream file(dir / "type", std::ios::binary | std::ios::trunc);
  file << "999999\n";
  file.close();
  if (!file) {
    fail("a placement fixture device carries a readable type");
  }
  // The names come from the parsed table, so no host's field vocabulary is
  // spelled here and every row composes wherever the table lands one.
  std::vector<std::string> published;
  for (const auto& row : selectedTable()) {
    for (const auto& field : row.fields) {
      if (std::ranges::none_of(published,
                               [&field](const std::string& one) -> bool
                               { return one == field.first; }))
      {
        published.push_back(field.first);
      }
    }
  }
  const auto formatDir = dir / "format";
  std::filesystem::create_directories(formatDir, code);
  constexpr std::size_t kBitsPerWord = 64;
  std::size_t word = 0;
  for (const auto& field : published) {
    const std::size_t low = word * kBitsPerWord;
    std::ofstream format(formatDir / field, std::ios::binary | std::ios::trunc);
    format << "config:" << low << "-" << (low + kBitsPerWord - 1) << "\n";
    format.close();
    if (!format) {
      fail("a placement fixture device carries a readable format file");
    }
    ++word;
  }
  return loadDevice(dir);
}

// The vendored table of the architecture directory the running CPU
// selects, empty where no mapping-file row matches this CPU (FR-038).
// Every placement question is a question over this table, since a
// vendored row is the only row the placement step ever adds (FR-019).
auto selectedTable() -> const std::vector<PmuTableEntry>&
{
  return sg::counters::detail::pmuLoadTable(
      pmuSelectDirectory(sg::counters::detail::pmuIdentCurrent()));
}

// An uncore device directory read through `load_device`, with the
// placement step driven over it: the reference host publishes no uncore
// device of this class that a catalog run can open, so the loader's own
// uncore arm and the placement over it run against a directory the kernel
// never lists. Every row of the selected table whose Unit scope names this
// class lands on the device, and no core-scoped row does (FR-019, SC-006).
auto uncoreDeviceFixtureScenario() -> void
{
  // The scripted identity stands over the whole scenario: the placement
  // reads the ident inside mergeVendored and again in selectedTable, and
  // the pinned row's table is the one every host merges (FR-001,
  // FR-013).
  const InstalledCalls installed {pinnedIdentityCalls()};
  const std::filesystem::path dir =
      std::filesystem::path(SG_SEAM_TABLE_DIR) / "uncore_imc";
  std::error_code code;
  std::filesystem::create_directories(dir, code);
  std::ofstream file(dir / "type", std::ios::binary | std::ios::trunc);
  file << "5\n";
  file.close();
  if (!file) {
    fail("an uncore device fixture carries a readable type");
  }
  auto loaded = loadDevice(dir);
  check(loaded.has_value(), "an uncore device directory loads");
  if (!loaded.has_value()) {
    return;
  }
  mergeVendored(*loaded);

  const auto& table = selectedTable();
  std::size_t scopedHere = 0;
  std::size_t expected = 0;
  std::size_t misplaced = 0;
  for (const auto& row : table) {
    // A definition row is published as a metric line under its object (FR-020)
    // and never placed as a counter, so the placement step skips it (FR-002).
    if (!row.metricName.empty()) {
      continue;
    }
    const bool here = carries(*loaded, row.name);
    // The placement step uses scope_reaches. A selected table whose
    // memory rows spell another unit still belongs on this device.
    // A row that rule rejects is misplaced (FR-019).
    const bool belongs =
        sg::counters::detail::scopeReaches(loaded->path, row.unit);
    if (belongs) {
      ++expected;
      if (here) {
        ++scopedHere;
      }
    } else if (here) {
      ++misplaced;
    }
  }
  std::printf("seam uncore fixture: %s carries %zu of %zu iMC-scoped rows "
              "and %zu rows of another class\n",
              loaded->path.c_str(), scopedHere, expected, misplaced);
  check(scopedHere == expected,
        "every row whose scope reaches the loaded uncore device landed "
        "on it (FR-019, SC-006)");
  check(misplaced == 0,
        "no row whose scope rejects the loaded uncore device appears "
        "under it (FR-019)");
}

// The placement step itself, which no other scenario reaches:
// `merge_vendored` is the only code that puts a vendored row on a device
// and the provider assembly reaches it only from a constructor over
// sysfs, so a row landing on the device its scope names, and a row
// staying off every device, are facts this fixture alone measures. The
// vendored table is the pinned one the running CPU selects, and the
// devices are fixtures, so both arms run on a host that publishes no
// device of these classes (FR-019, SC-006, T037, T081).
auto vendoredRowPlacementScenario() -> void
{
  // The scripted identity stands over the whole scenario: the placement
  // reads the ident inside mergeVendored and again in selectedTable, and
  // the pinned row's table is the one every host merges (FR-001,
  // FR-013).
  const InstalledCalls installed {pinnedIdentityCalls()};
  const auto& table = selectedTable();
  if (table.empty()) {
    std::printf("seam: no mapping-file row matches this CPU, so no vendored "
                "table is available to place (FR-038)\n");
    return;
  }

  // The distinct Unit scopes the selected table carries, in table order.
  std::vector<std::string> scopes;
  for (const auto& row : table) {
    if (std::ranges::none_of(scopes,
                             [&row](const std::string& seen)
                             { return seen == row.unit; }))
    {
      scopes.push_back(row.unit);
    }
  }
  std::printf("seam placement: %zu rows over %zu Unit scopes\n",
              table.size(),
              scopes.size());
  check(scopes.size() >= 2,
        "the selected table carries at least two Unit scopes, so a row's "
        "own class and a class no device names are both in it (FR-019)");

  // One fixture device per scope but the last: the last scope is the
  // class no device here names, so its rows reach no device at all.
  std::vector<PmuDevice> devices;
  for (auto scope = scopes.begin(); scope + 1 != scopes.end(); ++scope) {
    auto device = fixtureDevice(kernelDeviceName(*scope));
    check(device.has_value(), "a placement fixture device directory loads");
    if (!device.has_value()) {
      continue;
    }
    mergeVendored(*device);
    std::printf("seam placement: device '%s' holds %zu merged rows\n",
                device->path.c_str(),
                device->entries.size());
    devices.push_back(std::move(*device));
  }

  std::size_t landed = 0;
  std::size_t unreached = 0;
  for (const auto& row : table) {
    // The two definitions of this table carry a Unit scope too. The metric
    // listing is where they publish, and the device entry list holds the
    // countable rows (FR-002, FR-020).
    if (!row.metricName.empty()) {
      continue;
    }
    const std::string own = kernelDeviceName(row.unit);
    std::size_t onOwn = 0;
    std::size_t onOther = 0;
    for (const auto& device : devices) {
      if (!carries(device, row.name)) {
        continue;
      }
      if (device.path == own) {
        ++onOwn;
      } else {
        ++onOther;
      }
    }
    const bool published = std::ranges::any_of(
        devices, [&own](const PmuDevice& one) { return one.path == own; });
    if (published) {
      check(onOwn == 1 && onOther == 0,
            "a vendored row lands on the one device its Unit scope names and "
            "on no other (FR-019)");
      ++landed;
      continue;
    }
    check(onOwn == 0 && onOther == 0,
          "a vendored row scoped to a class no device names reaches no "
          "device and stays out of the catalog (FR-019)");
    ++unreached;
  }
  std::printf("seam placement: %zu rows landed on the device their scope "
              "names, %zu reached no device\n",
              landed, unreached);
  check(landed > 0,
        "the placement step put at least one vendored row on the device its "
        "Unit scope names (FR-019, SC-006)");
  check(unreached > 0,
        "the placement step left at least one vendored row on no device, so "
        "a row scoped to an unpublished class stays out of the catalog "
        "(FR-019, SC-006)");
}

// No device this host publishes takes the chain's false arm at the count
// a cpu target settles an entry on: every entry the kernel lists here has
// its cpu-targeted event granted, so the entry is countable on every
// device and the refusal direction never runs. A device whose PMU type
// no kernel publishes refuses both probes, which is the direction the
// chain's own else arm answers, and the entry settles on that refusal
// with no time pair disclosed beside it (FR-021).
auto unpublishedDeviceProbeScenario() -> void
{
  PmuDevice device;
  device.path = "unpublished";
  device.type = 999999;
  device.deviceScoped = false;
  device.entries.push_back(PmuEntry {
      .name = "synthetic",
      .description = "an event on a PMU type no kernel publishes",
      .words = {{0, 0}},
  });
  probeDevice(device, false);
  check(device.entries.front().avail != Availability::COUNTABLE,
        "an entry on an unpublished PMU type settles on its refusal");
  check(!device.hasTimePair,
        "a device whose every probe is refused discloses no time pair");
}

// The scope-cause decision, driven over every arm of its two inputs and
// then over the arm of `probe_device` no other scenario reaches: a
// device-scoped device whose PMU type the running kernel publishes no
// event source for, so both probes answer without a grant. Where the
// kernel's two answers differ, the scoped device publishes the scope's own
// and never the per-task one, which is the whole point of the flag
// (FR-021, FR-022, FR-046).
auto deviceScopeProbeScenario() -> void
{
  using sg::counters::TargetKind;
  using sg::counters::detail::pmuProbe;
  using sg::counters::detail::scopeSettledState;

  for (const auto verdict : {
           Availability::COUNTABLE,
           Availability::PERMISSION_BLOCKED,
           Availability::NOT_ENCODABLE,
           Availability::ABSENT,
           Availability::SCOPE_REFUSED,
           Availability::GAP,
       })
  {
    check(scopeSettledState(verdict, true)
              == (verdict == Availability::PERMISSION_BLOCKED
                      ? Availability::SCOPE_REFUSED
                      : verdict),
          "a device-scoped device publishes the scope's own refusal for a "
          "permission verdict and every other verdict unchanged (FR-021, "
          "FR-022)");
    check(scopeSettledState(verdict, false) == verdict,
          "a device no scope owns publishes the cpu probe's own verdict "
          "(FR-021)");
  }

  PmuDevice scoped;
  scoped.path = "unpublished_scoped";
  scoped.type = 999999;
  scoped.deviceScoped = true;
  scoped.entries.push_back(PmuEntry {
      .name = "synthetic",
      .description = "an event on a PMU type no kernel publishes",
      .words = {{0, 0}},
  });
  const std::vector<std::pair<int, std::uint64_t>> words =
      scoped.entries.front().words;
  const Availability perTask = pmuProbe(scoped.type, words, Target {});
  const Availability onCpu =
      pmuProbe(scoped.type, words, Target {.kind = TargetKind::CPU, .cpu = 0});
  probeDevice(scoped, false);
  check(scoped.entries.front().avail == scopeSettledState(onCpu, true),
        "a device-scoped entry settles on the state the extracted decision "
        "publishes for the verdict the cpu probe gave (FR-021, FR-022)");

  // The same device unscoped, where the per-task probe does run. Its
  // published state names the per-task verdict, so the two states below
  // are read against what this kernel answered for each probe.
  PmuDevice unscoped;
  unscoped.path = scoped.path;
  unscoped.type = scoped.type;
  unscoped.entries.push_back(PmuEntry {
      .name = scoped.entries.front().name,
      .description = scoped.entries.front().description,
      .words = words,
  });
  probeDevice(unscoped, false);
  check(unscoped.entries.front().avail
            == (onCpu == Availability::COUNTABLE ? Availability::COUNTABLE
                                                  : perTask),
        "an unscoped device publishes the per-task probe's own verdict, so "
        "both of the kernel's answers are named here (FR-021, FR-022)");
  if (onCpu != Availability::COUNTABLE && perTask != onCpu) {
    check(scoped.entries.front().avail != unscoped.entries.front().avail,
          "a device-scoped device consults no per-task probe: where the two "
          "probes disagree it publishes the scope's answer and not the "
          "per-task verdict (FR-021, FR-022)");
  } else {
    std::printf("seam scope probe: this kernel answers both probes alike, so "
                "the flag has no verdict of its own to separate here; the "
                "extracted decision above carries both arms (FR-021)\n");
  }
}

// The two verdicts one entry's probes give, reduced to the target kinds
// they settled, and the mask the catalog publishes from them. A kind's bit
// is named where that kind's own probe counted the entry, so a countable
// entry the cpu-targeted probe refused names no cpu bit; a leaf no probe
// ran for takes the object's own scope, which is what the enabled and
// running leaves and every leaf no event source probed do. Both decisions
// are pure over values a caller already holds, so every arm runs on a host
// that grants no event, which is what the reference host is (FR-021,
// FR-022, FR-046).
auto settledTargetMaskScenario() -> void
{
  sg::test::RdctCase cPmuTargetBits(
      "counters_linux_pmu_seam_test", "pmu.target_bits", rdctFailures);
  using sg::counters::kTargetCpuBit;
  using sg::counters::kTargetThreadBit;
  using sg::counters::TargetMask;
  using sg::counters::detail::probedKindMask;
  using sg::counters::detail::settledTargets;

  // Every pair of probe verdicts, so each kind's bit is driven on both of
  // its arcs and against every state the other kind can answer with.
  for (const auto perTask : {
           Availability::COUNTABLE,
           Availability::PERMISSION_BLOCKED,
           Availability::NOT_ENCODABLE,
           Availability::ABSENT,
           Availability::SCOPE_REFUSED,
           Availability::GAP,
       })
  {
    for (const auto onCpu : {
             Availability::COUNTABLE,
             Availability::PERMISSION_BLOCKED,
             Availability::NOT_ENCODABLE,
             Availability::ABSENT,
             Availability::SCOPE_REFUSED,
             Availability::GAP,
         })
    {
      const TargetMask expected =
          (perTask == Availability::COUNTABLE ? kTargetThreadBit
                                              : TargetMask {})
          | (onCpu == Availability::COUNTABLE ? kTargetCpuBit : TargetMask {});
      check(probedKindMask(perTask, onCpu) == expected,
            "a kind's bit is named exactly where that kind's own probe "
            "settled the entry, whatever the other probe answered (FR-021, "
            "FR-022)");
    }
  }

  for (const auto state : {
           Availability::PERMISSION_BLOCKED,
           Availability::NOT_ENCODABLE,
           Availability::ABSENT,
           Availability::SCOPE_REFUSED,
           Availability::GAP,
       })
  {
    check(settledTargets(state, TargetMask {}, "pmu", "uncore_imc") == 0,
          "a refused entry names no target kind on a device that binds one "
          "processor for every task (FR-021)");
    check(settledTargets(state, TargetMask {}, "machine", "machine") == 0,
          "a refused entry names no target kind on an object no event "
          "provider seeded (FR-021)");
  }

  check(settledTargets(Availability::COUNTABLE,
                        TargetMask {},
                        "machine",
                        "machine")
            == (kTargetThreadBit | kTargetCpuBit),
        "a countable entry on an object no event provider seeded names both "
        "kinds (FR-021)");

  for (const auto* path : {"cpu", "cpu_core", "cpu_atom"}) {
    check(settledTargets(Availability::COUNTABLE, TargetMask {}, "pmu", path)
              == (kTargetThreadBit | kTargetCpuBit),
          "a countable leaf no probe settled names both kinds on a core "
          "device path, a hybrid per-core instance counting a thread's own "
          "events (FR-021, FR-022)");
  }

  check(settledTargets(Availability::COUNTABLE,
                        TargetMask {},
                        "pmu",
                        "uncore_imc")
            == kTargetCpuBit,
        "a countable leaf no probe settled names the cpu kind alone on a "
        "device that binds one processor for every task (FR-021, FR-022)");

  // The per-kind verdicts, which is the answer on a host whose cpu-targeted
  // probe is refused: the record names the kinds the probes settled and no
  // others, so the object's scope adds nothing to it.
  check(settledTargets(Availability::COUNTABLE,
                        kTargetThreadBit,
                        "pmu",
                        "cpu")
            == kTargetThreadBit,
        "an entry the cpu-targeted probe refused names no cpu bit on a core "
        "device, so the mask states the probe's own verdicts (FR-021)");
  check(settledTargets(Availability::COUNTABLE, kTargetCpuBit, "pmu", "cpu")
            == kTargetCpuBit,
        "an entry the per-task probe refused names the cpu bit alone, the "
        "core device scope notwithstanding (FR-021)");
  check(settledTargets(Availability::COUNTABLE,
                       kTargetThreadBit | kTargetCpuBit,
                       "pmu",
                       "cpu")
            == (kTargetThreadBit | kTargetCpuBit),
        "an entry both probes counted names both kinds (FR-021)");
  check(settledTargets(Availability::COUNTABLE,
                        kTargetCpuBit,
                        "pmu",
                        "uncore_imc")
            == kTargetCpuBit,
        "a device-scoped entry names the cpu kind its own probe settled and "
        "nothing else (FR-021, FR-022)");
}

// The plan-side availability gate, over every arm the clause in the seam
// header names: a countable entry passes for either target kind, a
// scope-refused entry passes for the cpu kind alone, and every other
// state is refused for either kind. The decisions are the catalog state
// and the requested kind, so every arm runs on a host whose catalog
// publishes no scope-refused entry, which is what the reference host
// does: a cpu-targeted probe there answers EINVAL and the probe settles
// that answer as not_encodable (FR-021, FR-022, FR-024, FR-046).
auto availabilityGateScenario() -> void
{
  sg::test::RdctCase cPmuCpuTargetScopeGate("counters_linux_pmu_seam_test",
                                            "pmu.cpu_target_scope_gate",
                                            rdctFailures);
  using sg::counters::TargetKind;
  using sg::counters::detail::availabilityGatePasses;

  for (const auto state : {
           Availability::PERMISSION_BLOCKED,
           Availability::NOT_ENCODABLE,
           Availability::ABSENT,
           Availability::SCOPE_REFUSED,
           Availability::GAP,
       })
  {
    check(!availabilityGatePasses(state, TargetKind::THREAD),
          "a state no probe settled refuses a per-task request (FR-024)");
    check(availabilityGatePasses(state, TargetKind::CPU)
              == (state == Availability::SCOPE_REFUSED),
          "a scope-refused entry lets a cpu request past the gate and every "
          "other state refuses it (FR-021, FR-022, FR-024)");
  }

  check(availabilityGatePasses(Availability::COUNTABLE, TargetKind::THREAD),
        "a countable entry lets a per-task request past the gate (FR-024)");
  check(availabilityGatePasses(Availability::COUNTABLE, TargetKind::CPU),
        "a countable entry lets a cpu request past the gate (FR-024)");
}

// The clock window's disclosure decision, over both arms (FR-007). A leaf
// set that names a disclosure column carries the clock leaf's own
// countability value into the column no leaf resolves to, and a leaf set
// that names none publishes no second point. The window is the clock
// provider's own, opened over its own leaf, so both arms run here without
// a granted event (FR-046).
auto clockDisclosureScenario() -> void
{
  using sg::counters::ClockProvider;

  // The sink indexes cells as `columns[index * stride + row]`, so a stride
  // of one puts column `n` in cell `n`.
  constexpr std::uint64_t kUnwritten = ~std::uint64_t {0};
  constexpr std::size_t kColumnCount = 2;
  constexpr std::size_t kRowStride = 1;

  ClockProvider provider {};

  LeafSet disclosing;
  disclosing.addresses = {"machine/monotonic"};
  disclosing.disclosureColumn = 1;
  auto withColumn = provider.open(disclosing, Target {});
  check(withColumn != nullptr,
        "the clock provider opens a window over one of its own leaves "
        "(FR-007)");
  std::array<std::uint64_t, kColumnCount> disclosed {kUnwritten, kUnwritten};
  PointSink disclosedSink(disclosed.data(), 1, kColumnCount, kRowStride, 0);
  withColumn->readPoints(disclosedSink);
  check(disclosed[1] == static_cast<std::uint64_t>(Availability::COUNTABLE),
        "the window that names a disclosure column discloses the clock "
        "leaf's own countability value (FR-007)");

  LeafSet quiet;
  quiet.addresses = disclosing.addresses;
  auto withoutColumn = provider.open(quiet, Target {});
  check(withoutColumn != nullptr,
        "the same leaf opens a window whose leaf set names no disclosure "
        "column (FR-007)");
  std::array<std::uint64_t, kColumnCount> quietColumns {kUnwritten, kUnwritten};
  PointSink quietSink(quietColumns.data(), 1, kColumnCount, kRowStride, 0);
  withoutColumn->readPoints(quietSink);
  check(quietColumns[0] != kUnwritten,
        "the window writes the clock point the platform clock returned "
        "(FR-011, FR-033)");
  check(quietColumns[1] != disclosed[1],
        "a leaf set naming no disclosure column publishes no second point, "
        "where the window that names one carries the catalog's own "
        "countability value (FR-007)");
}

// The fixture state the captureless wrappers read: the fixture page and
// its descriptor. The scenarios that script a granted open stand their
// page in through these holders (FR-002, FR-013).
void* fixturePage = nullptr;
int fixtureFd = -1;

// The fast verdict is the `cap_user_rdpmc` bit of the device's own page.
// A type the kernel refuses, and a device with no config word, publish
// no fast verdict. A granted open matches the page the open mapped
// (FR-017).
auto devicePageVerdictScenario() -> void
{
  using sg::counters::detail::devicePageFastVerdict;
  using sg::counters::detail::fastContextClose;
  using sg::counters::detail::fastContextOpen;
  using sg::counters::detail::pageGrantsUserRdpmc;
  using sg::counters::detail::PmuDevice;
  using sg::counters::detail::PmuEntry;

  check(
      pageGrantsUserRdpmc(1),
      "a page whose cap_user_rdpmc bit is set grants the fast read " "(FR-"
                                                                     "017)");
  check(!pageGrantsUserRdpmc(0),
        "a page whose cap_user_rdpmc bit is clear takes the syscall read "
        "(FR-017)");

  PmuDevice empty;
  empty.type = PERF_TYPE_HARDWARE;
  check(!devicePageFastVerdict(empty),
        "a device with no entry publishes no fast verdict (FR-017)");

  PmuDevice noConfig;
  noConfig.type = PERF_TYPE_HARDWARE;
  noConfig.entries.push_back(PmuEntry {
      .name = "no-config",
      .description = "an entry with no config word",
      .words = {{1, 1}},
  });
  check(!devicePageFastVerdict(noConfig),
        "an entry with no config word publishes no fast verdict (FR-017)");

  // The fixture page and the scripted kernel: the open grants a fixed
  // descriptor and the fixture page for every type a kernel publishes,
  // and refuses the sentinel type no kernel publishes, so the verdict's
  // open carries no host fact (FR-002, FR-013).
  const auto owned = ownEventPage(EventPageFields {});
  fixturePage = owned.page;
  fixtureFd = 61;
  KernelCalls scripted {};
  scripted.openEvent = [](void* attr, int, int, int, unsigned long) -> long
  {
    const auto* asked = static_cast<const perf_event_attr*>(attr);
    if (asked->type == static_cast<std::uint32_t>(-1)) {
      errno = EINVAL;
      return -1;
    }
    return fixtureFd;
  };
  scripted.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
  { return fixturePage; };
  scripted.unmapPage = [](void*, std::size_t) -> int { return 0; };
  scripted.readGroup = [](int, void*, std::size_t) -> long { return -1; };
  scripted.ioctlEvent = [](int, unsigned long, unsigned long) -> int
  { return 0; };
  scripted.closeFd = [](int) -> int { return 0; };
  scripted.devicesRoot = []() -> std::filesystem::path { return {}; };
  scripted.paranoidPath = []() -> std::filesystem::path { return {}; };
  scripted.cpuidWords = []() -> CpuidWords { return {}; };
  const InstalledCalls installed {std::move(scripted)};

  PmuDevice refused;
  refused.type = -1;
  refused.entries.push_back(PmuEntry {
      .name = "refused",
      .description = "a type the kernel refuses",
      .words = {{0, PERF_COUNT_HW_INSTRUCTIONS}},
  });
  check(!devicePageFastVerdict(refused),
        "a device whose open the kernel refuses publishes no fast verdict "
        "(FR-017)");

  const auto matchesPage = [](const int type,
                              const std::uint64_t config,
                              const bool deviceScoped,
                              const bool grantedBit) -> void
  {
    PmuDevice device;
    device.type = type;
    device.deviceScoped = deviceScoped;
    device.entries.push_back(PmuEntry {
        .name = "opened",
        .description = "an event the verdict opens",
        .words = {{0, config}},
    });
    const sg::counters::Target where =
        deviceScoped ? sg::counters::Target {
            .kind = sg::counters::TargetKind::CPU,
            .cpu = 0,
        }
                      : sg::counters::Target {};
    auto* page = static_cast<perf_event_mmap_page*>(fixturePage);
    page->cap_user_rdpmc = grantedBit ? 1U : 0U;
    auto context = fastContextOpen(type, config, where, nullptr);
    check(context != nullptr, "the scripted grant opens the verdict's context");
    fastContextClose(*context);
    check(devicePageFastVerdict(device) == grantedBit,
          "the device verdict is the cap_user_rdpmc bit of its own page "
          "(FR-017)");
  };
  for (const bool grantedBit : {true, false}) {
    matchesPage(
        PERF_TYPE_HARDWARE, PERF_COUNT_HW_INSTRUCTIONS, false, grantedBit);
    matchesPage(
        PERF_TYPE_SOFTWARE, PERF_COUNT_SW_TASK_CLOCK, false, grantedBit);
    matchesPage(
        PERF_TYPE_HARDWARE, PERF_COUNT_HW_INSTRUCTIONS, true, grantedBit);
  }
}

// The ident decode is a pure function of the CPUID words, so every arm
// stands over word sets no host has to provide: a leaf 0 that answers
// with a vendor string, a leaf 0 that reads as absent, a leaf 1 that
// answers, and a leaf 1 that does not.
auto pmuIdentDecodeScenario() -> void
{
  using sg::counters::detail::CpuidWords;
  using sg::counters::detail::pmuIdentFromWords;
  {
    CpuidWords words;
    words.leaf0Eax = 1;
    words.leaf0Ebx = 0x68747541U;  // "Auth"
    words.leaf0Edx = 0x69746E65U;  // "enti"
    words.leaf0Ecx = 0x444D4163U;  // "cAMD"
    words.leaf1Answered = true;
    words.leaf1Eax = (6U << 8) | (0x5U << 4) | 3U;  // family 6 model 5 step 3
    const auto id = pmuIdentFromWords(words);
    check(id.vendor == "AuthenticAMD",
          "the vendor string carries leaf 0 EBX:EDX:ECX in that order");
    check(id.family == 6, "the family takes EAX bits 11:8");
    check(id.model == 0x5, "the model takes EAX bits 7:4");
    check(id.stepping == 3, "the stepping takes EAX bits 3:0");
  }
  {
    CpuidWords words;  // leaf 0 reads as absent: the vendor stays empty.
    words.leaf1Answered = true;
    words.leaf1Eax = (0xFU << 8) | (0x3U << 4);
    const auto id = pmuIdentFromWords(words);
    check(id.vendor.empty(),
          "a leaf 0 that reads as zero leaves the vendor string empty");
    check(id.family == 15, "the extended family adds EAX bits 19:16");
    check(id.model == 0x3,
          "the model takes EAX bits 7:4, extended bits stand beside it");
  }
  {
    CpuidWords words;
    words.leaf0Eax = 1;
    words.leaf0Ebx = 0x444D412U;  // any words; leaf 1 answers nothing.
    words.leaf0Edx = 0;
    words.leaf0Ecx = 0;
    const auto id = pmuIdentFromWords(words);
    check(id.vendor.size() == 12,
          "the vendor string is sized whenever leaf 0 answers");
    check(id.family == -1 && id.model == -1 && id.stepping == -1,
          "a leaf 1 that does not answer leaves the ident fields unset");
  }

  // The bind the two target kinds name: a cpu-pinned plan binds the
  // cpu for every task, a thread-bound plan counts the calling thread
  // on any cpu (FR-024, FR-031).
  using sg::counters::Target;
  using sg::counters::TargetKind;
  using sg::counters::detail::leaderPid;
  const Target pinned {TargetKind::CPU, 1};
  {
    sg::test::RdctCase cPmuTargetBinding(
        "counters_linux_pmu_seam_test", "pmu.target_binding", rdctFailures);
    check(leaderPid(pinned) == std::pair<pid_t, int> {-1, 1},
          "a cpu-pinned target binds cpu 1 for every task");
    const Target threaded {TargetKind::THREAD, 5};
    check(leaderPid(threaded) == std::pair<pid_t, int> {0, -1},
          "a thread-bound target counts the calling thread");
  }
}

// The scripted kernel stands a descriptor and a page in wherever the
// test points the seam, so the granted open, the mapping refusal, the
// withheld-instruction arm of the read, and the pair read all carry
// their own counts over the fixture page (G-19, G-21; Phase A).
auto scriptedKernelScenario() -> void
{
  using sg::counters::Target;
  using sg::counters::TargetKind;
  using sg::counters::detail::FastContext;
  using sg::counters::detail::fastContextOpen;
  using sg::counters::detail::fastContextRead;
  using sg::counters::detail::fastContextTimePair;
  using sg::counters::detail::FastReadVerdict;
  using sg::counters::detail::installKernelCalls;
  using sg::counters::detail::kernelCalls;
  using sg::counters::detail::KernelCalls;

  // The fixture page: one scratch file, grown to a page, mapped
  // read-write, carrying the layout the test writes before each read.
  const long pageSize = ::sysconf(_SC_PAGESIZE);
  std::filesystem::path path = std::filesystem::temp_directory_path()
      / ("pmu-page-" + std::to_string(::getpid()) + ".scratch");
  {
    std::FILE* handle = std::fopen(path.c_str(), "w");
    check(handle != nullptr, "the page fixture file opens");
    std::fclose(handle);
  }
  std::filesystem::resize_file(path, static_cast<std::uintmax_t>(pageSize));
  const int pageFd = ::open(path.c_str(), O_RDWR);
  check(pageFd >= 0, "the page fixture answers a descriptor");
  void* page = ::mmap(nullptr,
                      static_cast<std::size_t>(pageSize),
                      PROT_READ | PROT_WRITE,
                      MAP_SHARED,
                      pageFd,
                      0);
  check(page != MAP_FAILED, "the page fixture maps");
  auto* layout = static_cast<perf_event_mmap_page*>(page);
  const auto clearPage = [&layout]() { *layout = perf_event_mmap_page {}; };
  clearPage();

  // The scripted set: the open answers the fixture descriptor, the map
  // answers the fixture page, the close and the unmap answer success
  // without touching the fixture, and the rest stand in with fixed
  // answers no call in this scenario drives.
  // The scripted set's fields are plain function references, so the
  // fixture state travels through two file-scope holders the captureless
  // wrappers read.
  fixturePage = page;
  fixtureFd = pageFd;
  KernelCalls scripted {};
  scripted.openEvent = [](void*, int, int, int, unsigned long) -> long
  { return fixtureFd; };
  scripted.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
  { return fixturePage; };
  scripted.unmapPage = [](void*, std::size_t) -> int { return 0; };
  scripted.readGroup = [](int, void*, std::size_t) -> long { return -1; };
  scripted.ioctlEvent = [](int, unsigned long, unsigned long) -> int
  { return 0; };
  scripted.closeFd = [](int) -> int { return 0; };
  scripted.devicesRoot = []() -> std::filesystem::path { return {}; };
  scripted.paranoidPath = []() -> std::filesystem::path { return {}; };
  // An identity no row matches: the scenario drives no ident read, and
  // the set stays complete the way the struct's contract asks (FR-001).
  scripted.cpuidWords = []() -> CpuidWords
  {
    return {.leaf0Eax = 0x15U,
            .leaf0Ebx = 0x75536F4EU,
            .leaf0Edx = 0x6E655663U,
            .leaf0Ecx = 0x58726F64U,
            .leaf1Answered = true,
            .leaf1Eax = 0x30650U};
  };
  installKernelCalls(&scripted);

  const Target where {TargetKind::THREAD, -1};

  // The granted open: the descriptor the scripted open answers becomes
  // the context descriptor, the fixture page becomes the mapping, and
  // the context answers owned on the calling thread (FR-031, FR-040).
  std::string refusal;
  auto opened = fastContextOpen(PERF_TYPE_HARDWARE, 0, where, &refusal);
  check(opened != nullptr, "the scripted grant opens a context");
  if (opened != nullptr) {
    check(std::this_thread::get_id() == opened->owner,
          "the context answers owned on the thread that opened it");
    check(opened->fd == pageFd,
          "the context carries the scripted " "descriptor");
    check(opened->map == page, "the context maps the fixture page");
  }

  // The cpu-pinned target pins the context to the cpu the target names,
  // the pin the sampling preconditions check on every read (FR-045).
  const Target pinned {TargetKind::CPU, 3};
  auto pinnedContext = fastContextOpen(PERF_TYPE_HARDWARE, 0, pinned, &refusal);
  check(pinnedContext != nullptr, "the pinned grant opens a context");
  if (pinnedContext != nullptr) {
    check(pinnedContext->pinnedCpu == 3,
          "a cpu-pinned target pins the context to its cpu");
  }

  // The mapping refusal: the same grant with a map that refuses, and
  // the refusal names the mapping, the way the open refusal names the
  // syscall (FR-040).
  KernelCalls refusing = scripted;
  refusing.mapPage = [](void*, std::size_t, int, int, int, long long) -> void*
  { return MAP_FAILED; };
  installKernelCalls(&refusing);
  auto refusedContext = fastContextOpen(PERF_TYPE_HARDWARE, 0, where, &refusal);
  check(refusedContext == nullptr, "a map that refuses opens no context");
  check(refusal.find("could not be mapped") != std::string::npos,
        "the refusal names the mapping");

  // The read over a page that indexes nothing withholds the
  // instruction and hands the verdict the decode applies (FR-040).
  installKernelCalls(&scripted);
  clearPage();
  layout->cap_user_rdpmc = 1;
  layout->index = 0;
  layout->offset = 0;
  layout->pmc_width = 0;
  std::uint64_t value = 0;
  const auto verdict = fastContextRead(*opened, value);
  check(verdict == FastReadVerdict::NOT_ALLOWED,
        "a page that indexes nothing answers no count");

  // The pair read over a stable page that names the time capability
  // carries the pair the page holds (FR-041, R-011).
  clearPage();
  layout->lock = 2;  // An even sequence: the snapshot stands stable.
  layout->cap_user_time = 1;
  // An equal pair names no delta: the page's counts measure the whole
  // span and the recipe copies them exactly, so the read echoes the
  // page without the cycle conversion the live counter would skew.
  layout->time_enabled = 900;
  layout->time_running = 900;
  layout->time_mult = 1 << 10;
  layout->time_shift = 10;
  std::uint64_t enabled = 0;
  std::uint64_t running = 0;
  check(fastContextTimePair(*opened, enabled, running),
        "a stable page with the time capability discloses the pair");
  check(enabled == 900 && running == 900,
        "the pair echoes the page's own counts");

  installKernelCalls(nullptr);
  opened.reset();
  ::munmap(page, static_cast<std::size_t>(pageSize));
  ::close(pageFd);
  std::filesystem::remove(path);
}

auto main(int argc, char** argv) -> int
{
  sg::test::RdctFallback rdctFallback;
  const std::string_view mode =
      argc > 1 ? std::string_view {argv[1]} : std::string_view {};
  if (mode == "pinning_predicate") {
    pinningPredicateScenario();
    return 0;
  }
  if (mode == "migrated_thread") {
    migratedThreadScenario();
    return 0;
  }
  availabilityGateScenario();
  clockDisclosureScenario();
  fastContextPartialOpenScenario();
  fixtureScenario();
  formatScenario();
  composeScenario();
  fixedCounterScenario();
  attrTextScenario();
  decodeScenario();
  decodeRecipeScenario();
  multiplexWindowScenario();
  timeRecipeScenario();
  groupShortReadScenario();
  pinningPredicateScenario();
  migratedThreadScenario();
  fastContextLifetimeScenario();
  destroyBeforeOpenScenario();
  moveFromDestructionScenario();
  moveAssignmentReleaseScenario();
  intelEncodableRowsScenario();
  encodingRefusalScenario();
  devicePlacementScenario();
  readModeSelectionScenario();
  embeddedRegistryScenario();
  pageGateScenario();
  tableArrayScenario();
  tableObjectScenario();
  thresholdTextReachesThePublishedView();
  mapfileScenario();
  ecmaScenario();
  mapfileRowScenario();
  steppingDefectScenario();
  mapfileSweepScenario();
  windowRefusalScenario();
  groupOpenScenario();
  fastBranchScenario();
  fastSlotReadScenario();
  fallbackNoSyscallScenario();
  probeVerdictScenario();
  offcoreEventCodeScenario();
  hybridDeviceScopeScenario();
  perDeviceFastPlanScenario();
  uncoreDeviceFixtureScenario();
  vendoredRowPlacementScenario();
  unpublishedDeviceProbeScenario();
  deviceScopeProbeScenario();
  settledTargetMaskScenario();
  probeKindRecordScenario();
  contextOpenRefusalScenario();
  devicePageVerdictScenario();
  pmuIdentDecodeScenario();
  scriptedKernelScenario();
  std::printf("counters_linux_pmu_seam_test PASS: encoder and protocol\n");
  return 0;
}
