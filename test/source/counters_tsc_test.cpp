// ============================================================================
// TDD test for the raw time-stamp counter accessor
// (specs/008-timestamp-counter FR-001..FR-008; US1, US2).
//
// Covers the corrected publication rule, where the entry ships wherever
// the build executes the instruction and carries a count with no rate
// (FR-001, FR-002), and the accessor that resolves it as a shorter
// spelling of the uniform lookup, returning the identical counter type so
// the two are interchangeable (FR-004). Hand-rolled check()/fail()
// convention; no test framework may be added to this repository.
//
// The first scenario runs before any provider is registered, because
// `System::local()` is a process singleton and the unregistered branch is
// reachable only in a fresh process (FR-007). Reordering the scenarios
// silently loses that branch.
// ============================================================================

#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

#include "speedgun-ng/counters.hpp"

namespace
{
int rdctFailures = 0;
}  // namespace

#include "detail/rdct_case.hpp"

// The entry publishes exactly where the build executes the instruction
// (FR-001), so the presence assertions are guarded on the same condition
// the provider uses.
#if (defined(__x86_64__) || defined(__i386__)) && !defined(_MSC_VER)
#  define SG_TEST_HAS_TSC 1
#else
#  define SG_TEST_HAS_TSC 0
#endif

namespace
{

auto fail(const char* what) -> void
{
  std::fprintf(stderr, "COUNTERS TSC TEST FAIL: %s\n", what);
  std::exit(1);
}

auto check(const bool cond, const char* what) -> void
{
  if (!cond) {
    fail(what);
  }
}

using sg::counters::Availability;
using sg::counters::CatalogEntry;
using sg::counters::ClockProvider;
using sg::counters::compile;
using sg::counters::Dim;
using sg::counters::FakeProvider;
using sg::counters::PushProvider;
using sg::counters::ReadMode;
using sg::counters::Scope;
using sg::counters::System;
using sg::counters::Unit;
using sg::counters::unitName;

// The raw entry's unit is the closed token 007 already assigns it, which
// maps to Dim<0,1> (counters_core.hpp:178), so it is a counted source and
// a quotient against another counted source folds to Dim<0,0>.
using Events = Dim<0, 1>;

// Exact double comparison through the bit pattern: these are exactness
// checks, and a tolerance band has no place in them (the build enables
// -Werror=float-equal, so `==` is not available here).
auto sameDouble(const double lhs, const double rhs) -> bool
{
  return std::bit_cast<std::uint64_t>(lhs) == std::bit_cast<std::uint64_t>(rhs);
}

auto findEntry(const std::vector<CatalogEntry>& entries,
               const std::string_view name) -> const CatalogEntry*
{
  for (const auto& entry : entries) {
    if (entry.name == name) {
      return &entry;
    }
  }
  return nullptr;
}

auto machineEntries() -> std::vector<CatalogEntry>
{
  const auto machine = *System::local().object("machine");
  return machine.counters();
}

// CPU-bound work, so a sampling window over it retires a positive count.
auto burnCpu() -> void
{
  volatile double work = 0.0;
  for (int i = 0; i < 200000; ++i) {
    work += static_cast<double>(i);
  }
  static_cast<void>(work);
}

// FR-007: with no clock provider registered the tree holds no entry, and the
// accessor names the absent provider and guesses at nothing. This runs first
// because the singleton cannot be rewound.
auto testAbsentProvider() -> void
{
  const auto absent = System::local().tsc();
  {
    sg::test::RdctCase cTscAbsentProvider(
        "counters_tsc_test", "tsc.absent_provider", rdctFailures);
    check(!absent.has_value(),
          "the accessor refuses before any provider is registered (FR-007)");
    check(absent.error().message.find("no clock provider is registered")
              != std::string::npos,
          "the error names the absent provider (FR-007)");
  }
  check(absent.error().suggestions.empty(),
        "the absent-provider error carries no catalog suggestion (FR-008)");
}

// FR-008 with FR-006: a provider that seeds the machine without a time-stamp
// entry leaves the accessor reporting the absent entry, and the accessor opens
// no boundary, so the clock provider still registers after these two calls. A
// push counter is that provider: it seeds the same machine object and no
// time-stamp entry.
auto testEntryAbsentButProviderPresent() -> void
{
  auto push = std::make_unique<PushProvider>();
  static_cast<void>(push->addCounter("records", "ops", "records pushed"));
  check(System::local().registerProvider(std::move(push)).has_value(),
        "a provider seeding no time-stamp entry registers (FR-006)");
  const auto absent = System::local().tsc();
  {
    sg::test::RdctCase cTscAbsentEntry(
        "counters_tsc_test", "tsc.absent_entry", rdctFailures);
    check(!absent.has_value(),
          "the accessor reports the absent entry once a provider seeded the "
          "machine without one (FR-008)");
    check(
        absent.error().message.find("no time-stamp entry") != std::string::npos,
        "the error names the absent entry (FR-008)");
  }
  check(absent.error().suggestions.empty(),
        "the absent-entry error carries no catalog suggestion (FR-008)");
}

// FR-006: the accessor resolves an entry and opens no boundary, so the
// registration that follows it in this same process still succeeds.
auto registerFixture() -> void
{
  auto clock = std::make_unique<ClockProvider>();
  {
    sg::test::RdctCase cTscRegistrationAfterLookup(
        "counters_tsc_test", "tsc.registration_after_lookup", rdctFailures);
    check(System::local().registerProvider(std::move(clock)).has_value(),
          "the clock provider registers after an accessor call (FR-006)");

    // A counted source to compose the time-stamp counter against, which is
    // what proves interchangeability, and rules out a private spelling.
    auto fake = std::make_unique<FakeProvider>();
    fake->addObject("core-0", "core0", "core", "the core under test");
    fake->addCounter("core-0", "instructions", "ops", "instructions retired");
    fake->setPoints("core-0", "instructions", {}, 1000);
    check(System::local().registerProvider(std::move(fake)).has_value(),
          "the counted source registers (FR-004)");
  }
}

// FR-001, FR-002: the entry publishes on this host, which executes the
// instruction and publishes no counter frequency, and it carries a count
// with no rate attached.
auto testRawEntry() -> void
{
  const auto entries = machineEntries();
  const auto* raw = findEntry(entries, "tsc");
#if SG_TEST_HAS_TSC
  {
    sg::test::RdctCase cTscEntryPublished(
        "counters_tsc_test", "tsc.entry_published", rdctFailures);
    check(raw != nullptr,
          "the entry publishes wherever the build executes the instruction, "
          "whatever frequency the platform publishes (FR-001)");
  }
#else
  check(raw == nullptr,
        "a build without the instruction publishes no entry (FR-001)");
#endif
  if (raw == nullptr) {
    return;
  }
  check(raw->mode == ReadMode::FAST_TSC,
        "the entry reports the fast single-instruction read mode (FR-001)");
  {
    sg::test::RdctCase cTscEntryCountable(
        "counters_tsc_test", "tsc.entry_countable", rdctFailures);
    check(raw->avail == Availability::COUNTABLE,
          "the raw entry is countable (FR-002)");
  }
  {
    sg::test::RdctCase cTscUnitNone(
        "counters_tsc_test", "tsc.unit_none", rdctFailures);
    check(raw->unit == Unit::NONE,
          "the raw entry carries a count, not a duration (FR-002)");
    check(unitName(raw->unit) == "none",
          "the unit is the closed token 007 already assigned (FR-002)");
  }
  {
    sg::test::RdctCase cTscFrequencyZero(
        "counters_tsc_test", "tsc.frequency_zero", rdctFailures);
    check(raw->frequencyHz == 0,
          "the raw entry attaches no frequency (FR-002)");
  }
  check(!raw->scaled, "the raw entry attaches no scaled flag (FR-002)");
  check(raw->description.find("raw") != std::string::npos,
        "the description states that the count is raw (FR-002)");
  std::printf(
      "tsc entry: mode fast_tsc, unit none, frequency 0, " "description '%s'\n",
      std::string(raw->description).c_str());
}

// FR-004: the accessor and the uniform lookup name the same canonical
// entry, which is what makes the shorter spelling interchangeable.
auto testAccessorMatchesLookup() -> void
{
  const auto direct = System::local().tsc();
  check(direct.has_value(),
        "the accessor resolves once a provider is " "registered (FR-004)");
  const auto machine = *System::local().object("machine");
  const auto named = machine.counter<Events>("tsc");  // the uniform spelling
  check(named.has_value(),
        "the uniform lookup resolves the same entry (FR-004)");
  {
    sg::test::RdctCase cTscAccessorSameCounter(
        "counters_tsc_test", "tsc.accessor_same_counter", rdctFailures);
    check(direct->name() == named->name(),
          "both spellings name the same counter (FR-004)");
    check(direct->description() == named->description(),
          "both spellings carry the same description (FR-004)");
  }
  check(direct->name() == "tsc", "the counter names itself (FR-004)");
  std::printf("accessor and lookup both name '%s'\n",
              std::string(direct->name()).c_str());
}

// FR-005: the accessor resolves an entry and reads nothing, so a thousand
// calls leave the catalog byte-identical.
auto testAccessorReadsNothing() -> void
{
  const auto before = machineEntries();
  for (int i = 0; i < 1000; ++i) {
    const auto read = System::local().tsc();
    check(read.has_value(), "the accessor keeps resolving (FR-005)");
  }
  const auto after = machineEntries();
  check(after.size() == before.size(),
        "a thousand accessor calls add no catalog entry (FR-005)");
  bool identical = after.size() == before.size();
  for (std::size_t i = 0; identical && i < after.size(); ++i) {
    identical = after[i].name == before[i].name
        && after[i].description == before[i].description
        && after[i].mode == before[i].mode;
  }
  check(identical,
    "a thousand accessor calls leave every catalog entry unchanged "
    "(FR-005)");
}

// FR-004 at the point that matters: the counter the accessor returns
// composes with a counted source through the existing algebra and folds
// with full disclosure. A bespoke type could not do this.
// A plan drawing one leaf from each of two providers opens a window per
// provider, and only the group owning the plan's last leaf writes the
// disclosure column. The push provider registers before the counted
// source here, so the push group is not that last one and its window is
// handed a leaf set carrying no column (FR-007).
auto testMixedProviderPlan() -> void
{
  const auto machine = *System::local().object("machine");
  const auto records = *machine.counter<Events>("records");
  const auto core = *System::local().object("core-0");
  const auto instructions = *core.counter<Events>("instructions");
  const auto perRecord = instructions / records;
  auto compiled = compile(System::local(), perRecord);
  check(compiled.has_value(),
        "a plan over one leaf from each of two providers compiles");
  if (!compiled.has_value()) {
    return;
  }
  Scope window {*compiled};
  window.start();
  window.finish();
  const auto folded = window.metric(perRecord);
  check(folded.value > 0.0,
        "the mixed-provider plan folds a positive measurement (FR-007)");
}

auto testCounterComposes() -> void
{
  const auto core = *System::local().object("core-0");
  const auto instructions = *core.counter<Events>("instructions");
  const auto raw = *System::local().tsc();
  const auto perTick = instructions / raw;
  const auto compiled = compile(System::local(), perTick);
  check(
    compiled.has_value(),
    "a counted source divided by the time-stamp counter compiles " "(FR-"
    "004)");

  Scope window {*compiled};
  window.start();
  burnCpu();
  window.finish();
  const auto folded = window.metric(perTick);
  check(folded.value > 0.0,
        "the quotient folds to a positive instructions-per-tick ratio "
        "(FR-004)");
  check(
    sameDouble(folded.runningRatio, 1.0),
    "the fold discloses ratio 1.0 for an unscaled counted source " "(FR-"
    "002)");
  std::printf("instructions per tick: %.6f, running ratio %.6f, scaled %s\n",
              folded.value,
              folded.runningRatio,
              folded.scaled ? "yes" : "no");
}

}  // namespace

auto main() -> int
{
  sg::test::RdctFallback rdctFallback;
  testAbsentProvider();
  testEntryAbsentButProviderPresent();
  registerFixture();
  testRawEntry();
  testAccessorMatchesLookup();
  testAccessorReadsNothing();
  testCounterComposes();
  testMixedProviderPlan();
  std::printf("counters_tsc_test PASS: raw entry published, accessor "
              "interchangeable\n");
  return 0;
}
