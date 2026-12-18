// ============================================================================
// TDD test for out-of-tree providers (T039; US5 scenarios 1-4; FR-011,
// FR-012, FR-047).
//
// A mini provider defined in this translation unit against public
// headers only: it registers `menagerie/giraffe-2` with a `honks`
// counter and a described-but-unavailable `sleeps` entry, appears in
// enumeration with descriptions and availability states, measures
// through a scope, folds `honks / monotonic` to a honk rate from one
// shared sampling action, and branches the unavailable entry on
// catalog state alone. Hand-computed expectations, frameworkless
// check()/fail() convention.
// ============================================================================

#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <ranges>
#include <string_view>
#include <vector>

#include "speedgun-ng/counters.hpp"

namespace
{
int rdctFailures = 0;
}  // namespace

#include "detail/rdct_case.hpp"

namespace
{

auto fail(const char* what) -> void
{
  std::fprintf(stderr, "COUNTERS PROVIDER EXT TEST FAIL: %s\n", what);
  std::exit(1);
}

auto check(const bool cond, const char* what) -> void
{
  if (!cond) {
    fail(what);
  }
}

auto sameDouble(const double lhs, const double rhs) -> bool
{
  return std::bit_cast<std::uint64_t>(lhs) == std::bit_cast<std::uint64_t>(rhs);
}

using sg::counters::Availability;
using sg::counters::CatalogEntry;
using sg::counters::CatalogSeed;
using sg::counters::ClockProvider;
using sg::counters::compile;
using sg::counters::Dim;
using sg::counters::Expression;
using sg::counters::LeafSet;
using sg::counters::Object;
using sg::counters::ObjectSeed;
using sg::counters::ObjectSink;
using sg::counters::PointSink;
using sg::counters::ProviderIface;
using sg::counters::Scope;
using sg::counters::System;
using sg::counters::Target;
using sg::counters::WindowReader;

using Events = Dim<0, 1>;
using TimeDim = Dim<1, 0>;

constexpr std::uint64_t kHonksPerAction = 7;

// The out-of-tree reader: honks accumulate between sampling actions. It
// installs a direct-call slot in its constructor, so the compiled plan
// reads through the slot, with no vtable dispatch (FR-022, R-004).
class HonkWindow final : public WindowReader
{
public:
  HonkWindow() { setThunk(&HonkWindow::readDirect); }

  void readPoints(PointSink& sink) noexcept override
  {
    readDirect(*this, sink);
  }

private:
  static auto readDirect(WindowReader& base, PointSink& sink) noexcept -> void
  {
    auto& reader = static_cast<HonkWindow&>(base);
    reader.m_total += kHonksPerAction;
    sink.put(reader.m_total);
  }

  std::uint64_t m_total = 0;
};

// A reader written against the interface alone: it installs no direct-call
// slot, so the plan reaches it through the virtual point-read entry and
// `defaultThunk` keeps that route.
class PlainWindow final : public WindowReader
{
public:
  void readPoints(PointSink& sink) noexcept override
  {
    m_total += kHonksPerAction;
    sink.put(m_total);
  }

private:
  std::uint64_t m_total = 0;
};

// The out-of-tree provider: one object, one countable counter, one
// described-but-unavailable entry.
class GiraffeProvider final : public ProviderIface
{
public:
  void enumerate(ObjectSink& sink) const override
  {
    sink.addObject(ObjectSeed {
        .kind = "animal",
        .path = "menagerie/giraffe-2",
        .alias = {},
        .description = "the famous giraffe",
        .entries =
            {
                CatalogSeed {
                    .name = "honks",
                    .description = "honks emitted",
                    .unit = "ops",
                },
                CatalogSeed {
                    .name = "sleeps",
                    .description = "sleeps counted (giraffes barely sleep)",
                    .unit = "ops",
                    .avail = Availability::ABSENT,
                },
            },
    });
  }

  std::unique_ptr<WindowReader> open(const LeafSet& leaves,
                                     const Target& /*where*/) override
  {
    for (const auto& address : leaves.addresses) {
      if (address != "menagerie/giraffe-2/honks") {
        return nullptr;
      }
    }
    return std::make_unique<HonkWindow>();
  }
};

auto giraffe() -> Object
{
  const auto found = System::local().object("menagerie/giraffe-2");
  if (!found.has_value()) {
    fail("giraffe object resolves after registration");
  }
  return *found;
}

// Scenario 1: the provider appears in enumeration with its kind,
// descriptions, and availability states (FR-012).
auto enumerationScenario() -> void
{
  const auto& animal = giraffe();
  check(animal.kind() == "animal", "provider kind is reported");
  check(!animal.description().empty(), "provider description is reported");

  const auto entries = animal.counters();
  const CatalogEntry* honks = nullptr;
  const CatalogEntry* sleeps = nullptr;
  for (const auto& entry : entries) {
    if (entry.name == "honks") {
      honks = &entry;
    }
    if (entry.name == "sleeps") {
      sleeps = &entry;
    }
  }
  {
    sg::test::RdctCase cProviderCatalogState(
        "counters_provider_ext_test", "provider.catalog_state", rdctFailures);
    check(honks != nullptr && honks->avail == Availability::COUNTABLE
              && !honks->description.empty(),
          "honks is countable with a description (scenario 1)");
  }
  check(sleeps != nullptr && sleeps->avail == Availability::ABSENT
            && !sleeps->description.empty(),
        "sleeps is described but not countable (scenario 1)");
}

// Scenario 2: the counter measures through a scope: start and finish
// are two actions, so the window holds exactly one action's worth of
// honks.
auto scopeScenario() -> void
{
  const Expression<Events> honks {*giraffe().counter<Events>("honks")};
  const Expression<TimeDim> mono {
      *System::local().object("machine")->counter<TimeDim>("monotonic")};
  const auto compiled = compile(System::local(), honks, mono);
  {
    sg::test::RdctCase cProviderNewSource(
        "counters_provider_ext_test", "provider.new_source", rdctFailures);
    check(compiled.has_value(), "cross-provider plan compiles");
  }
  Scope window {*compiled};
  window.start();
  volatile double spin = 0.0;
  for (int i = 0; i < 2'000'000; ++i) {
    spin += 1.0;
  }
  static_cast<void>(spin);
  window.finish();
  const auto honked = window.metric(honks);
  {
    sg::test::RdctCase cProviderOutOfTreeMeasures(
        "counters_provider_ext_test",
        "provider.out_of_tree_measures",
        rdctFailures);
    check(sameDouble(honked.value, static_cast<double>(kHonksPerAction)),
          "one window, one action gap: seven honks (scenario 2)");
  }
}

// Scenario 3: honks / monotonic folds to a honk rate; the clock leaf
// and the honk leaf are read within the same sampling actions
// (FR-047).
auto rateScenario() -> void
{
  const Expression<Events> honks {*giraffe().counter<Events>("honks")};
  const Expression<TimeDim> mono {
      *System::local().object("machine")->counter<TimeDim>("monotonic")};
  const auto rate = honks / mono;
  const auto compiled = compile(System::local(), rate, mono);
  check(compiled.has_value(), "rate plan compiles");
  Scope window {*compiled};
  window.start();
  window.finish();
  const auto honksPerNs = window.metric(rate);
  const auto monoNs = window.metric(mono);
  check(honksPerNs.value > 0.0, "honk rate is positive (scenario 3)");
  check(std::fabs(honksPerNs.value * monoNs.value - kHonksPerAction) <= 7.0e-6,
        "rate x window reconstitutes the honks (scenario 3)");
  check(sameDouble(honksPerNs.runningRatio, 1.0),
        "cross-provider composite carries standard disclosure");
}

// Scenario 4: an unavailable entry is branched on catalog state
// alone: no resolution is attempted for it.
auto availabilityBranchScenario() -> void
{
  std::size_t countable = 0;
  std::size_t skipped = 0;
  for (const auto& entry : giraffe().counters()) {
    if (entry.avail == Availability::COUNTABLE) {
      check(giraffe().counter<Events>(entry.name).has_value(),
            "countable entry resolves");
      ++countable;
    } else {
      ++skipped;
    }
  }
  check(countable == 1 && skipped == 1,
        "catalog state alone drives the branch (scenario 4)");
}

// The direct-call slot a provider installs in its reader's constructor:
// `resolveThunk` hands the compiled plan the installed function, so the
// read path reaches the provider without a virtual call (FR-022, R-004,
// T066).
auto directCallScenario() -> void
{
  HonkWindow reader;
  const auto thunk = reader.resolveThunk();
  std::uint64_t columns[1] = {0};
  PointSink sink {columns, 1, 1, 1, 0};
  thunk(reader, sink);
  check(columns[0] == kHonksPerAction,
        "the installed direct-call slot delivers the provider's point");
  std::uint64_t viaVirtual[1] = {0};
  PointSink other {viaVirtual, 1, 1, 1, 0};
  reader.readPoints(other);
  {
    sg::test::RdctCase cProviderVirtualRead(
        "counters_provider_ext_test", "provider.virtual_read", rdctFailures);
    check(viaVirtual[0] == 2 * kHonksPerAction,
          "the virtual entry and the installed slot are the same function "
          "(FR-022)");
  }
}

// A reader that installs no slot reaches the same point through the
// virtual entry, and the default thunk routes to that entry.
auto unslottedWindowScenario() -> void
{
  PlainWindow reader;
  std::uint64_t columns[1] = {0};
  PointSink sink {columns, 1, 1, 1, 0};
  {
    sg::test::RdctCase cProviderVirtualOnlyWindow(
        "counters_provider_ext_test",
        "provider.virtual_only_window",
        rdctFailures);
    reader.resolveThunk()(reader, sink);
    if (columns[0] != kHonksPerAction) {
      std::fprintf(stderr,
                   "COUNTERS PROVIDER EXT TEST FAIL: a reader with no "
                   "direct-call slot answers one point through its virtual "
                   "entry (FR-022)\n");
      ++rdctFailures;
    }
  }
  std::uint64_t viaDefault[1] = {0};
  PointSink fallback {viaDefault, 1, 1, 1, 0};
  {
    sg::test::RdctCase cProviderDefaultThunk(
        "counters_provider_ext_test", "provider.default_thunk", rdctFailures);
    reader.resolveThunk()(reader, fallback);
    check(viaDefault[0] == 2 * kHonksPerAction,
          "the default thunk routes an unslotted reader to its virtual entry "
          "(FR-022)");
  }
}

// Composing over a leaf the catalog reports as absent, and over one whose
// unit carries a different dimension than the request names. Both are
// recoverable diagnostics carrying the catalog fact, never a guess
// (FR-007, FR-017, FR-024).
auto refusedResolutionScenario() -> void
{
  const auto animal = giraffe();
  const auto sleeps = animal.counter<Events>("sleeps");
  check(sleeps.has_value() && sleeps->avail() == Availability::ABSENT,
        "an absent entry still resolves; the state rides the handle");
  const Expression<Events> overAbsent {*sleeps};
  const auto refused = compile(System::local(), overAbsent);
  {
    sg::test::RdctCase cProviderNotCountableRefused(
        "counters_provider_ext_test",
        "provider.not_countable_refused",
        rdctFailures);
    check(!refused.has_value(),
          "compiling over an absent leaf is a recoverable construction error "
          "(FR-024)");
  }
  {
    sg::test::RdctCase cProviderRefusalNamesState(
        "counters_provider_ext_test",
        "provider.refusal_names_state",
        rdctFailures);
    check(refused.error().message.find("absent") != std::string::npos,
          "the construction error names the absent catalog state");
  }

  const auto honks = animal.counter<TimeDim>("honks");
  check(!honks.has_value(),
        "a request for the wrong dimension resolves to nothing (FR-015)");
  check(honks.error().message.find("honks") != std::string::npos
            && honks.error().message.find("events^1") != std::string::npos,
        "the resolution error names the leaf and its resolved dimension");

  // The mismatch can sit in either exponent. `monotonic` is time^1, so
  // asking for time^1 x events^1 matches the time exponent and fails on
  // the event exponent (FR-015, FR-017).
  const auto machine = *System::local().object("machine");
  const auto both = machine.counter<sg::counters::Dim<1, 1>>("monotonic");
  check(!both.has_value(),
        "a request matching only the time exponent resolves to nothing");
  check(both.error().message.find("events^0") != std::string::npos,
        "the resolution error names the event exponent that did not match");
}

// A seed whose single object declares one counter name twice. The system
// refuses it and leaves the tree unchanged, so the collision is reported
// where the reader can act on it (FR-008, T096).
auto duplicateNameScenario() -> void
{
  class Doubled final : public ProviderIface
  {
  public:
    void enumerate(ObjectSink& sink) const override
    {
      sink.addObject(ObjectSeed {
          .kind = "animal",
          .path = "menagerie/okapi-1",
          .alias = {},
          .description = "an okapi",
          .entries =
              {
                  CatalogSeed {
                      .name = "steps",
                      .description = "steps taken",
                      .unit = "ops",
                  },
                  CatalogSeed {
                      .name = "steps",
                      .description = "steps taken, again",
                      .unit = "ops",
                  },
              },
      });
    }

    std::unique_ptr<WindowReader> open(const LeafSet& /*leaves*/,
                                       const Target& /*where*/) override
    {
      return nullptr;
    }
  };

  const auto rejected =
      System::local().registerProvider(std::make_unique<Doubled>());
  check(!rejected.has_value(),
        "a counter name declared twice in one object is rejected (FR-008)");
  check(rejected.error().message.find("steps") != std::string::npos
            && rejected.error().message.find("duplicate") != std::string::npos,
        "the rejection names the duplicated counter (FR-008)");
  check(!System::local().object("menagerie/okapi-1").has_value(),
        "the rejected seed left no object behind (FR-008)");
}

// FR-026: the metric-passes example filters countable entries before it
// takes the limit, so a host with the counters attaches exactly limit + 1
// metrics. A scripted fake fixes the catalog and the limit, so the check
// needs no real counter device.
auto metricLimitScenario() -> void
{
  const auto metrics = System::local().object("example/metrics");
  if (!metrics.has_value()) {
    fail("the scripted metric object resolves");
  }
  const auto limit = metrics->programmableCounters().value_or(0);
  const auto countable = [](const sg::counters::CatalogEntry& entry)
  { return entry.avail == sg::counters::Availability::COUNTABLE; };
  std::size_t attached = 0;
  for (const auto& entry : metrics->counters() | std::views::filter(countable)
           | std::views::take(limit + 1))
  {
    (void)entry;
    ++attached;
  }
  check(limit == 2, "the scripted limit reads two programmable counters");
  check(attached == 3,
        "the filter before the take attaches the limit plus one metric");
}

}  // namespace

auto main() -> int
{
  sg::test::RdctFallback rdctFallback;
  auto giraffe = std::make_unique<GiraffeProvider>();
  if (!System::local().registerProvider(std::move(giraffe)).has_value()) {
    fail("out-of-tree provider registers");
  }
  if (!System::local()
           .registerProvider(std::make_unique<ClockProvider>())
           .has_value())
  {
    fail("clock provider registers");
  }
  auto metrics = std::make_unique<sg::counters::FakeProvider>();
  metrics->addObject(
      "example/metrics", "metrics", "object", "scripted metric catalog");
  for (const auto name : {"alpha", "beta", "gamma"}) {
    metrics->addCounter("example/metrics", name, "ops", "a countable leaf");
  }
  metrics->addCounter("example/metrics",
                      "absent",
                      "ops",
                      "a described but unavailable leaf",
                      sg::counters::Availability::ABSENT);
  metrics->setProgrammableCounters("example/metrics", 2);
  const auto metricRegistration =
      System::local().registerProvider(std::move(metrics));
  if (!metricRegistration.has_value()) {
    std::fprintf(stderr,
                 "metric provider refusal: %s\n",
                 metricRegistration.error().message.c_str());
    fail("the scripted metric provider registers");
  }

  // Registration closes at the first open, so the refused seed runs
  // before any scenario opens the system (FR-009).
  duplicateNameScenario();
  enumerationScenario();
  scopeScenario();
  rateScenario();
  availabilityBranchScenario();
  directCallScenario();
  unslottedWindowScenario();
  refusedResolutionScenario();
  metricLimitScenario();

  std::printf(
      "counters_provider_ext_test PASS: giraffe counts from out of tree\n");
  return 0;
}
