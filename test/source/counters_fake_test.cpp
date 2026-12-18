// ============================================================================
// TDD test for the fake-provider measurement spine (T020, US1 scenarios).
//
// Covers provider registration with the open boundary (FR-009), duplicate
// and unit rejection (FR-008, FR-017), tree and catalog walk
// (FR-001..FR-006), path and alias resolution (FR-002), typed counter
// resolution with near-miss diagnostics (FR-005, FR-008), expression
// algebra with zero-read compile (FR-015, FR-021), scope window
// exactness including the 2^64 wrap (FR-013, FR-030), the composite
// multiplex ratio product (FR-019), the assembled provenance record
// (SC-008), and the seeded per-sample tail (T014). Hand-computed
// expectations, frameworkless check()/fail() convention.
// ============================================================================

#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <string>
#include <string_view>
#include <type_traits>
#include <utility>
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
  std::fprintf(stderr, "COUNTERS FAKE TEST FAIL: %s\n", what);
  std::exit(1);
}

auto check(const bool cond, const char* what) -> void
{
  if (!cond) {
    fail(what);
  }
}

// Exact double comparison through the bit pattern: these are exactness
// tests, and the tolerance band has no place in them.
auto sameDouble(const double lhs, const double rhs) -> bool
{
  return std::bit_cast<std::uint64_t>(lhs) == std::bit_cast<std::uint64_t>(rhs);
}

using sg::counters::Availability;
using sg::counters::CatalogEntry;
using sg::counters::compile;
using sg::counters::Dim;
using sg::counters::Expression;
using sg::counters::FakeProvider;
using sg::counters::kDimSame;
using sg::counters::LeafSet;
using sg::counters::MetricResult;
using sg::counters::PointSink;
using sg::counters::PointsView;
using sg::counters::ReadMode;
using sg::counters::System;
using sg::counters::Target;
using sg::counters::TargetKind;

using Events = Dim<0, 1>;
using TimeDim = Dim<1, 0>;

FakeProvider* probe = nullptr;

auto contains(std::string_view haystack, std::string_view needle) -> bool
{
  return haystack.find(needle) != std::string_view::npos;
}

// The shortest round-trip spelling of a number, so a hand-computed
// expectation can be compared as a string with no format drift.
template<class T>
auto number(const T value) -> std::string
{
  std::array<char, 32> buffer {};
  const auto written =
      std::to_chars(buffer.data(), buffer.data() + buffer.size(), value);
  return std::string(buffer.data(), written.ptr);
}

// The provenance record SC-008 names, assembled from the public surface
// alone: the folded value, each constituent's raw window delta, and the
// ratio disclosure. No artifact fixes the spelling, so the shape is
// derived from the one example in the tree, spec.md:315's
// `IPC = 1.31 <- instructions 12.3e9 / cycles 9.4e9, ratio 0.98`:
//
//   <label> = <value> <- <leaf> <delta> / <leaf> <delta>, ratio <ratio>
auto provenanceRecord(const std::string_view label,
                      const MetricResult& metric,
                      const std::vector<PointsView>& leaves) -> std::string
{
  std::string record =
      std::string(label) + " = " + number(metric.value) + " <- ";
  for (std::size_t index = 0; index < leaves.size(); ++index) {
    if (index > 0) {
      record += " / ";
    }
    const auto& leaf = leaves[index];
    record += std::string(leaf.name) + " ";
    record += number(leaf.points[leaf.count - 1] - leaf.points[0]);
  }
  record += ", ratio " + number(metric.runningRatio);
  return record;
}

auto testRegistration() -> void
{
  auto provider = std::make_unique<FakeProvider>();
  provider->addObject("package-1", "package", "first processor package");
  provider->addObject("package-2", "package", "second processor package");
  provider->addObject("package-1/core-3", "cpu3", "core", "third core");
  provider->addCounter(
      "machine", "monotonic", "nanoseconds", "monotonic wall clock");
  provider->addCounter("machine", "drift", "ops", "idle drift counter");
  provider->addCounter("machine", "wrap", "ops", "counter that wraps");
  provider->addCounter(
      "package-1/core-3", "cycles", "ops", "core cycles elapsed");
  provider->addCounter(
      "package-1/core-3", "instructions", "ops", "instructions retired");
  provider->addCounter("package-1/core-3",
                       "stalled",
                       "none",
                       "stalled cycles",
                       Availability::PERMISSION_BLOCKED);
  provider->addCounter("package-1/core-3",
                       "unencodable",
                       "none",
                       "unencodable cycles",
                       Availability::NOT_ENCODABLE);
  provider->setPoints("package-1/core-3", "cycles", {100, 300}, 100);
  provider->setPoints("package-1/core-3", "instructions", {1000, 3100}, 2100);
  provider->setPoints("machine", "drift", {5});
  provider->setPoints("machine", "wrap", {UINT64_MAX - 3, 7});
  provider->setPoints("machine", "monotonic", {0, 1000000000});

  // The narrow core the window-refusal scenario compiles against: the
  // scripted count of two refuses a three-leaf group, which the plan
  // compiler carries to its caller (FR-011, D-18).
  provider->addObject(
      "package-9/cpu-2", "scratch", "a processor with a limit of two");
  provider->addCounter("package-9/cpu-2", "cycles", "ops", "a scripted leaf");
  provider->addCounter(
      "package-9/cpu-2", "instructions", "ops", "a scripted leaf");
  provider->addCounter("package-9/cpu-2", "branches", "ops", "a scripted leaf");
  provider->setGroupLeafLimit("package-9/cpu-2", 2);

  // Each scenario below reads its own counters, so the scripted position
  // starts at zero however many actions the earlier scenarios spent
  // (FR-036).
  provider->addObject(
      "package-1/algebra", "scratch", "additive algebra object");
  provider->addCounter("package-1/algebra", "addend_a", "ops", "first addend");
  provider->addCounter("package-1/algebra", "addend_b", "ops", "second addend");
  provider->setPoints("package-1/algebra", "addend_a", {0, 2100}, 2100);
  provider->setPoints("package-1/algebra", "addend_b", {0, 200}, 200);

  provider->addObject("package-1/splice", "scratch", "splice object");
  provider->addCounter("package-1/splice", "only", "ops", "leaf spliced first");
  provider->addCounter(
      "package-1/splice", "numerator", "ops", "quotient numerator");
  provider->addCounter(
      "package-1/splice", "denominator", "ops", "quotient denominator");
  // A fourth leaf whose delta no other leaf of this object carries, so
  // the scale node of the spliced-operand scenario reads a value of its
  // own (T176).
  provider->addCounter("package-1/splice",
                       "scaled_operand",
                       "ops",
                       "leaf the spliced scale multiplies");
  provider->setPoints("package-1/splice", "only", {0, 200}, 200);
  provider->setPoints("package-1/splice", "numerator", {0, 2100}, 2100);
  provider->setPoints("package-1/splice", "denominator", {0, 200}, 200);
  provider->setPoints("package-1/splice", "scaled_operand", {0, 400}, 400);

  provider->addObject("package-1/edge", "scratch", "fold edge object");
  provider->addCounter("package-1/edge", "single", "ops", "the only leaf");
  provider->setPoints("package-1/edge", "single", {0, 700}, 700);

  provider->addObject(
      "package-1/move/core-1", "core", "core for move assignment");
  provider->addCounter(
      "package-1/move/core-1", "cycles", "ops", "core cycles elapsed");
  provider->addCounter(
      "package-1/move/core-1", "instructions", "ops", "instructions retired");
  provider->addCounter(
      "package-1/move/core-1", "deep_only", "ops", "counter on one core only");
  provider->setPoints("package-1/move/core-1", "cycles", {0, 200}, 200);
  provider->setPoints("package-1/move/core-1", "deep_only", {0, 700}, 700);
  provider->setPoints("package-1/move/core-1", "instructions", {0, 2100}, 2100);

  // Two objects each disclosing an enabled/running time pair, so a
  // composite over both discloses a multiplex ratio. The pair-carrying
  // leaf sits on opposite sides of the quotient, which is what puts a
  // negative exponent on one constituent ratio (FR-019).
  provider->addObject("package-1/ratio-a", "scratch", "multiplexed source a");
  provider->addCounter("package-1/ratio-a",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/ratio-a",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/ratio-a", "enabled", {0, 200});
  provider->setPoints("package-1/ratio-a", "running", {0, 50});
  provider->addObject("package-1/recipe", "scratch", "recipe pair");
  provider->addCounter("package-1/recipe",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/recipe",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/recipe", "enabled", {0, 200});
  provider->setPoints("package-1/recipe", "running", {0, 50});

  provider->addObject("package-1/recipe-frozen", "scratch", "recipe frozen");
  provider->addCounter("package-1/recipe-frozen",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/recipe-frozen",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/recipe-frozen", "enabled", {7, 7});
  provider->setPoints("package-1/recipe-frozen", "running", {0, 50});

  provider->addObject("package-1/recipe-full", "scratch", "recipe full");
  provider->addCounter("package-1/recipe-full",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/recipe-full",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/recipe-full", "enabled", {0, 900});
  provider->setPoints("package-1/recipe-full", "running", {0, 900});

  provider->addObject("package-1/ratio-b", "scratch", "multiplexed source b");
  provider->addCounter("package-1/ratio-b",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled");
  provider->addCounter("package-1/ratio-b",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->setPoints("package-1/ratio-b", "enabled", {0, 100});
  provider->setPoints("package-1/ratio-b", "running", {0, 50});

  // A pair-carrying leaf whose enabled leaf never advances: the pair
  // carries no measured fraction over the window, so the fold states
  // full rate (FR-019, T066).
  provider->addObject("package-1/ratio-frozen", "scratch", "frozen pair");
  provider->addCounter("package-1/ratio-frozen",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/ratio-frozen",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/ratio-frozen", "enabled", {7, 7});
  provider->setPoints("package-1/ratio-frozen", "running", {0, 50});

  // A pair-carrying leaf whose enabled and running halves advance by the
  // same amount, the ordinary un-multiplexed source: the fold discloses
  // full rate and no scale (FR-019).
  provider->addObject("package-1/ratio-full", "scratch", "full-rate pair");
  provider->addCounter("package-1/ratio-full",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/ratio-full",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/ratio-full", "enabled", {0, 900});
  provider->setPoints("package-1/ratio-full", "running", {0, 900});

  // A pair-carrying leaf quoted on both sides of one fold, so its two
  // occurrences carry opposite exponents and the exponent of the leaf
  // sums to zero (FR-019).
  provider->addObject(
      "package-1/ratio-shared", "scratch", "leaf on both sides of a fold");
  provider->addCounter("package-1/ratio-shared",
                       "enabled",
                       "nanoseconds",
                       "nanoseconds the event counter was enabled",
                       Availability::COUNTABLE,
                       ReadMode::SYSCALL,
                       true);
  provider->addCounter("package-1/ratio-shared",
                       "running",
                       "nanoseconds",
                       "nanoseconds the event counter was scheduled");
  provider->setPoints("package-1/ratio-shared", "enabled", {0, 300});
  provider->setPoints("package-1/ratio-shared", "running", {0, 100});

  // A leaf with no explicit sequence at all, whose whole trace comes
  // from the seeded per-sample delta generator (T014).
  provider->addObject(
      "package-1/seeded", "scratch", "seeded delta generator object");
  provider->addCounter(
      "package-1/seeded", "walk", "ops", "seeded per-sample delta walk");
  provider->setPoints("package-1/seeded", "walk", {}, 0, 1);

  probe = provider.get();
  const auto registered = System::local().registerProvider(std::move(provider));
  {
    sg::test::RdctCase cFakeRegisterBeforeOpen(
        "counters_fake_test", "fake.register_before_open", rdctFailures);
    check(registered.has_value(),
          "fake provider registers before open (FR-009)");
  }

  auto dupe = std::make_unique<FakeProvider>();
  dupe->addObject("package-1", "package", "colliding package");
  const auto clash = System::local().registerProvider(std::move(dupe));
  check(!clash.has_value() && contains(clash.error().message, "duplicate"),
        "duplicate object path rejected, tree unchanged (FR-008)");

  // A unit token outside the closed mapping is refused where the tree
  // is built, and the tree keeps the invariant `object::counters`
  // enforces at `source/counters/system.cpp:417`: every stored catalog
  // unit maps. Deferring the refusal to resolution would leave that
  // accessor a fuse on a tree the library had accepted.
  auto badUnit = std::make_unique<FakeProvider>();
  badUnit->addCounter("package-3", "watts", "watts", "power draw");
  const auto rejected = System::local().registerProvider(std::move(badUnit));
  check(!rejected.has_value() && contains(rejected.error().message, "watts"),
        "unrecognized unit token rejected, named (FR-017)");
}

auto testTreeWalk() -> void
{
  const auto core = System::local().object("package-1/core-3");
  check(core.has_value(), "core resolves by canonical path (FR-002)");
  check(core->path() == "package-1/core-3", "canonical path spelling");
  check(core->kind() == "core", "object kind (FR-001)");
  check(core->alias() == "cpu3", "platform alias reported (FR-002)");

  const auto byAlias = System::local().object("cpu3");
  check(byAlias.has_value() && byAlias->path() == "package-1/core-3",
        "alias resolves to the same object, canonical in output (FR-002)");

  const auto machine = System::local().object("machine");
  check(machine.has_value(), "machine root resolves");
  check(machine->parent() == nullptr, "machine root has no parent (FR-001)");
  check(core->parent() != nullptr && core->parent()->path() == "package-1",
        "parent links up the tree (FR-001)");
  check(machine->children().size() == 2, "machine has both packages");

  check(core->counters().size() == 4, "core catalog lists four counters");
  const bool stalledBlocked = std::ranges::any_of(
      core->counters(),
      [](const sg::counters::CatalogEntry& entry)
      {
        return entry.name == "stalled"
            && entry.avail == Availability::PERMISSION_BLOCKED;
      });
  {
    sg::test::RdctCase cFakePermissionState(
        "counters_fake_test", "fake.permission_state", rdctFailures);
    check(stalledBlocked,
          "unavailable state reported distinctly, never guessed (FR-006)");
  }

  const auto missing = System::local().object("package-9");
  check(!missing.has_value(), "unknown path rejected (FR-008)");
  check(std::ranges::find(missing.error().suggestions, "package-1")
            != missing.error().suggestions.end(),
        "near-miss path suggestion offered (FR-008)");

  const auto afterOpen =
      System::local().registerProvider(std::make_unique<FakeProvider>());
  {
    sg::test::RdctCase cFakeRegisterAfterOpen(
        "counters_fake_test", "fake.register_after_open", rdctFailures);
    check(!afterOpen.has_value(), "registration after open rejected (FR-009)");
  }
}

auto testResolutionDiagnostics() -> void
{
  const auto core = *System::local().object("package-1/core-3");

  const auto cycles = core.counter<Events>("cycles");
  check(cycles.has_value(), "events counter resolves (FR-005)");
  check(cycles->name() == "cycles" && cycles->unitToken() == "ops",
        "resolved counter carries catalog metadata");
  check(cycles->description() == "core cycles elapsed",
        "the handle carries the catalog description (US1 scenario 1)");
  check(cycles->address() == "package-1/core-3/cycles",
        "canonical leaf address (E-05)");

  const auto wrongDim = core.counter<TimeDim>("cycles");
  check(!wrongDim.has_value() && contains(wrongDim.error().message, "cycles")
            && contains(wrongDim.error().message, "ops"),
        "dimension mismatch is recoverable and names both (FR-017)");

  const auto mistyped = core.counter<Events>("cycels");
  check(!mistyped.has_value(), "wrong counter name rejected (FR-008)");
  check(std::ranges::find(mistyped.error().suggestions, "cycles")
            != mistyped.error().suggestions.end(),
        "near-miss counter suggestion offered (FR-008)");

  const auto blocked = core.counter<Events>("stalled");
  check(blocked.has_value()
            && blocked->avail() == Availability::PERMISSION_BLOCKED,
        "availability travels with the handle (FR-006)");

  // A query carrying an empty word (a doubled separator) splits into
  // words with an empty one between them; the near-miss scan drops the
  // empty word and still offers the real name (FR-008).
  const auto doubled = core.counter<Events>("cyc__les");
  check(!doubled.has_value(),
        "a query with a doubled separator resolves to nothing (FR-008)");
  check(
      std::ranges::find(doubled.error().suggestions, "cycles")
          != doubled.error().suggestions.end(),
      "a query with a doubled separator still finds its near miss " "(FR-008)");
}

auto testCompileZeroReads() -> void
{
  const auto core = *System::local().object("package-1/core-3");
  const auto cycles = *core.counter<Events>("cycles");
  const auto instructions = *core.counter<Events>("instructions");
  const auto drift =
      *System::local().object("machine")->counter<Events>("drift");

  const Expression<Events> instrExpr {instructions};
  const auto ipc = instructions / cycles;
  const auto sum = instructions + drift;
  static_assert(kDimSame<typename decltype(ipc)::DimensionTag, Dim<0, 0>>,
                "instructions / cycles carries dim<0,0> in its type (FR-015)");
  static_assert(kDimSame<typename decltype(sum)::DimensionTag, Dim<0, 1>>,
                "counter addition keeps the events dimension (FR-015)");

  const auto empty = compile(System::local());
  check(!empty.has_value(), "compile with no expression rejected (FR-021)");

  auto compiled = compile(System::local(), ipc, sum);
  check(compiled.has_value(), "plan compiles (FR-021)");
  {
    sg::test::RdctCase cFakeCompileZeroReads(
        "counters_fake_test", "fake.compile_zero_reads", rdctFailures);
    if (probe->readActions() != 0) {
      std::fprintf(
          stderr,
          "FAKE TEST FAIL: plan compile performs zero reads " "(FR-021)\n");
      ++rdctFailures;
    }
  }

  // The moved plan is compiled over the object the suite reserves for its
  // own move case, whose scripted steps repeat at every cursor position,
  // so the window below costs the later move test nothing (FR-036).
  const auto moveCore = *System::local().object("package-1/move/core-1");
  const auto moveIpc = *moveCore.counter<Events>("instructions")
      / *moveCore.counter<Events>("cycles");
  auto moveCompiled = compile(System::local(), moveIpc);
  check(moveCompiled.has_value(), "the move-case plan compiles (FR-031)");

  auto movedPlan = std::move(*moveCompiled);
  static_assert(!std::is_copy_constructible_v<sg::counters::Plan>,
                "the plan is move-only");
  sg::counters::Scope windowOverMove {movedPlan};
  windowOverMove.start();
  windowOverMove.finish();
  // 2100 instructions over 200 cycles, the two steps scripted beside
  // `package-1/move/core-1` in the fixture: the moved plan sampled the
  // window, so folding it proves the move carried the measurement across
  // (FR-030, FR-031).
  const auto overMove = windowOverMove.metric(moveIpc);
  check(sameDouble(overMove.value, 10.5),
        "a plan moves and folds the window it sampled (FR-031)");
  check(sameDouble(overMove.runningRatio, 1.0) && !overMove.scaled,
        "the moved plan discloses the same ratio and scale (FR-019)");

  const auto pinned = compile(
      System::local(), Target {.kind = TargetKind::CPU, .cpu = 0}, instrExpr);
  check(pinned.has_value(), "plan compiles for a pinned cpu target (FR-031)");
}

auto testScopeExactness() -> void
{
  const auto core = *System::local().object("package-1/core-3");
  const auto cycles = *core.counter<Events>("cycles");
  const auto instructions = *core.counter<Events>("instructions");

  const auto ipc = instructions / cycles;
  const auto compiled = compile(System::local(), ipc);
  check(compiled.has_value(), "ipc plan compiles");

  const auto readsAtEntry = probe->readActions();
  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();

  const auto metric = window.metric(ipc);
  {
    sg::test::RdctCase cFakeScopeMatchesRecorder(
        "counters_fake_test", "fake.scope_matches_recorder", rdctFailures);
    check(sameDouble(metric.value, 10.5),
          "scope window folds exactly: 2100 / 200 (FR-030)");
  }
  check(sameDouble(metric.runningRatio, 1.0) && !metric.scaled,
        "disclosure defaults: unscaled, full ratio");
  // The raw view over a window that has committed nothing: the view
  // stands with the plan's own provenance and a zero count, the arm
  // the window end ternary takes before any sampling action (FR-004).
  sg::counters::Scope zeroWindow {*compiled};
  const auto zeroRaw =
      ipc.raw(zeroWindow.view(), "package-1/core-3", "instructions");
  check(zeroRaw.has_value() && zeroRaw->count == 0,
    "the raw view over a window that committed nothing stands "
    "with a zero count (FR-004)");

  const auto raw = ipc.raw(window.view(), "package-1/core-3", "instructions");
  {
    sg::test::RdctCase cFakeCompositeProvenance(
        "counters_fake_test", "fake.composite_provenance", rdctFailures);
    check(raw.has_value() && raw->objectPath == "package-1/core-3"
              && raw->name == "instructions" && !raw->description.empty()
              && raw->unit == "ops"
              && raw->points[1] - raw->points[0] == 2100ULL
              && sameDouble(raw->ratio, 1.0),
          "raw view exposes provenance and the raw point column (FR-020)");
  }
  // The quotient spine lists instructions first, so it takes slot 0 of
  // the plan's two point columns; the scope window holds exactly the
  // points start() and finish() committed.
  {
    sg::test::RdctCase cFakeLeafColumnSlot(
        "counters_fake_test", "fake.leaf_column_slot", rdctFailures);
    check(raw.has_value() && raw->slot == 0 && raw->count == 2,
    "the raw view names the point column and extent it read "
    "(US1 scenario 7)");
  }
  if (probe->readActions() - readsAtEntry != 2) {
    std::fprintf(stderr,
                 "FAKE TEST FAIL: start and finish are one sampling action "
                 "each (FR-011)\n");
    ++rdctFailures;
  }

  const auto cyclesRaw = ipc.raw(window.view(), "package-1/core-3", "cycles");
  check(cyclesRaw.has_value(), "the quotient discloses its second leaf");
  // SC-008: 2100 / 200 folds to 10.5, both leaves carry no enabled/
  // running pair so the disclosure is ratio 1.
  check(provenanceRecord("IPC", metric, {*raw, *cyclesRaw})
            == "IPC = 10.5 <- instructions 2100 / cycles 200, ratio 1",
        "the assembled provenance record carries value, leaves, and ratio "
        "(SC-008)");

  const auto readsAfterFirstFold = probe->readActions();
  for (int repeat = 0; repeat < 10; ++repeat) {
    const auto again = window.metric(ipc);
    {
      sg::test::RdctCase cFakeRepeatedFoldValue(
          "counters_fake_test", "fake.repeated_fold_value", rdctFailures);
      check(sameDouble(again.value, 10.5)
              && sameDouble(again.runningRatio, 1.0) && !again.scaled,
          "a repeated metric re-folds the stored points exactly "
          "(US1 scenario 5, FR-021)");
    }
  }
  {
    sg::test::RdctCase cFakeFoldZeroReads(
        "counters_fake_test", "fake.fold_zero_reads", rdctFailures);
    check(probe->readActions() == readsAfterFirstFold,
          "ten further metrics perform zero provider reads (US1 scenario 5)");
  }

  const auto second = compile(System::local(), ipc);
  check(second.has_value(), "multiple plans over one system (FR-031)");
  sg::counters::Scope window2 {*second};
  window2.start();
  window2.finish();
  {
    sg::test::RdctCase cFakeTwoPlansOwnWindow(
        "counters_fake_test", "fake.two_plans_own_window", rdctFailures);
    check(sameDouble(window2.metric(ipc).value, 21.0),
          "second window over the advanced script: 2100 / 100 (FR-030)");
  }

  const auto doubled = 2.0 * Expression<Events> {instructions};
  const auto scaledPlan = compile(System::local(), doubled);
  check(scaledPlan.has_value(), "scaled expression plan compiles");
  sg::counters::Scope window3 {*scaledPlan};
  window3.start();
  window3.finish();
  const auto scaledMetric = window3.metric(doubled);
  check(sameDouble(scaledMetric.value, 4200.0) && scaledMetric.scaled,
        "scalar multiplication scales the fold and flags scaled (FR-015)");
}

// The additive and subtractive halves of the algebra, which the
// quotient-only tests elsewhere never reach: both operands must share a
// tag, and the fold evaluates the binary node (FR-015, FR-018).
auto testAdditiveAlgebra() -> void
{
  const auto scratch = *System::local().object("package-1/algebra");
  const auto addendA = *scratch.counter<Events>("addend_a");
  const auto addendB = *scratch.counter<Events>("addend_b");

  const auto sum = addendA + addendB;
  const auto difference = addendA - addendB;
  check(kDimSame<decltype(sum)::DimensionTag, Events>,
        "addition preserves the shared tag");
  const auto compiled = compile(System::local(), sum, difference);
  check(compiled.has_value(), "the additive plan compiles");

  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  // addend_a steps 2100 and addend_b steps 200 across the window.
  check(sameDouble(window.metric(sum).value, 2300.0),
        "addition folds the sum of both deltas exactly");
  check(sameDouble(window.metric(difference).value, 1900.0),
        "subtraction folds the difference of both deltas exactly");
}

// The construction-error surface compile owes the caller, and the
// two corner cases the folds guard: a default-constructed spine and a
// raw view for a leaf the expression does not contain (FR-018, FR-020,
// FR-024, FR-046).
auto testConstructionAndFoldEdges() -> void
{
  const auto edge = *System::local().object("package-1/edge");
  const auto single = *edge.counter<Events>("single");
  const auto ipc = single / single;

  const auto empty = compile(System::local(), Expression<Events> {});
  check(!empty.has_value(),
        "an expression carrying no resolved leaves is refused (FR-046)");

  // A scalar multiple adds its scale node over whatever root the spine
  // holds, so scaling a zero-leaf spine leaves one node over no operand.
  // A spine needs a leaf to measure, so the refusal reads the leaf vector
  // and the spine never reaches a window (FR-046).
  const auto scaledEmpty =
      compile(System::local(), 2.0 * Expression<Events> {});
  check(!scaledEmpty.has_value()
            && contains(scaledEmpty.error().message, "no resolved leaves"),
        "a scalar multiple of a zero-leaf expression is refused at "
        "construction (FR-046)");

  // The same spine as a fan-out exemplar. A scale node gives it one
  // node, so an exemplar guard reading the node count passes it and the
  // refusal reaches the span check, whose message names an exemplar
  // spanning several objects for a spine holding no leaf. The leaf count
  // is the vector the refusal reads (FR-046, FR-024, T166).
  const auto cores = System::local().objects("core");
  const auto scaledEmptyFanout =
      compile(System::local(), 2.0 * Expression<Events> {}, *cores);
  check(!scaledEmptyFanout.has_value()
            && contains(scaledEmptyFanout.error().message,
                        "carries no leaves")
            && !contains(scaledEmptyFanout.error().message,
                         "several objects"),
        "a scalar multiple of a zero-leaf exemplar is refused as leafless "
        "(FR-046, FR-024)");

  const auto compiled = compile(System::local(), ipc);
  check(compiled.has_value(), "the quotient plan compiles");
  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  check(sameDouble(Expression<Events> {}.fold(window.view(), 0, 1).value, 0.0),
        "an empty spine folds to the zeroed result shape (FR-018)");
  // Both operands of this quotient carry the same leaf, so the spine
  // holds one leaf slot for the pair. Folding it must read that slot
  // twice and stay inside the leaf vector.
  check(sameDouble(window.metric(ipc).value, 1.0),
    "a quotient of one counter by itself folds inside the leaf vector "
    "(FR-015, FR-018)");

  const auto absent =
      ipc.raw(window.view(), "package-1/core-3", "instructions");
  check(!absent.has_value() && contains(absent.error().message, "instructions"),
        "a raw view for a leaf the expression lacks names it (FR-020)");
}

// Compiling several expressions into one plan splices each spine into
// the shared one, remapping node indices and reusing a leaf that two
// expressions share (FR-021, FR-022).
auto testMultiExpressionSplice() -> void
{
  const auto scratch = *System::local().object("package-1/splice");
  const auto only = *scratch.counter<Events>("only");
  const auto numerator = *scratch.counter<Events>("numerator");
  const auto denominator = *scratch.counter<Events>("denominator");
  const auto ipc = numerator / denominator;
  // The binary expression lands in the second position, so its node
  // indices need remapping into the shared spine.
  const Expression<Events> leafExpr {only};
  // Two ratios share a tag, so their sum splices the second quotient's
  // binary node into the first one's spine, re-addressing that node's
  // operands there.
  const auto numeratorRatio = numerator / numerator;
  const auto denominatorRatio = denominator / denominator;
  const auto ratioSum = numeratorRatio + denominatorRatio;
  const auto compiled = compile(System::local(), leafExpr, ipc, ratioSum);
  {
    sg::test::RdctCase cFakeExpressionSharesPlan(
        "counters_fake_test", "fake.expression_shares_plan", rdctFailures);
    check(compiled.has_value(), "leaf, quotient, and their sum share a plan");
    sg::counters::Scope window {*compiled};
    window.start();
    window.finish();
    check(sameDouble(window.metric(ipc).value, 10.5),
          "the spliced quotient still folds exactly");
    check(sameDouble(window.metric(leafExpr).value, 200.0),
          "the leaf spliced ahead of the quotient still folds exactly");
    // (2100 / 2100) + (200 / 200) over the same window.
    check(sameDouble(window.metric(ratioSum).value, 2.0),
          "the sum of two spliced ratios folds exactly");
    // The bare leaf as the spliced operand: its spine's one node carries
    // no operands, so the remap takes the leaf arm alone and the sum
    // folds both leaves' points over the same window.
    const auto leafSum = numerator + numerator;
    check(sameDouble(window.metric(leafSum).value, 4200.0),
          "the sum of two spliced bare leaves folds exactly");
  }
}

// A plan and a fan-out plan are move-only values: move assignment
// releases the target's layout and takes the source's (FR-022, FR-031).
auto testMoveAssignment() -> void
{
  const auto core = *System::local().object("package-1/move/core-1");
  const auto cycles = *core.counter<Events>("cycles");
  const auto instructions = *core.counter<Events>("instructions");
  const auto ipc = instructions / cycles;

  auto first = compile(System::local(), ipc);
  auto second = compile(System::local(), ipc);
  check(first.has_value() && second.has_value(), "both plans compile");
  // A plan is move-only and its constructor is private to compile, so
  // the target is reached through the public move constructor.
  sg::counters::Plan target = std::move(*first);
  target = std::move(*second);
  sg::counters::Scope window {target};
  window.start();
  window.finish();
  check(sameDouble(window.metric(ipc).value, 10.5),
        "the move-assigned plan folds exactly");

  const auto cores = System::local().objects("core", {{"core", "1"}});
  check(cores.has_value() && cores->size() == 1,
        "the dedicated core is selected on its own");
  auto fanout = compile(System::local(), ipc, *cores);
  check(fanout.has_value(), "the fan-out plan compiles");
  auto other = compile(System::local(), ipc, *cores);
  check(other.has_value(), "a second fan-out plan compiles");
  sg::counters::FanoutPlan fanoutTarget = std::move(*fanout);
  fanoutTarget = std::move(*other);
  check(fanoutTarget.objectPaths().size() == 1,
        "the move-assigned fan-out plan keeps the selection");
  auto rec = fanoutTarget.recorder(2);
  rec.sample();
  rec.sample();
  const auto folded = fanoutTarget.fold(ipc, rec.view());
  check(folded.size() == 1 && sameDouble(folded.front().metric.value, 10.5),
        "the move-assigned fan-out plan folds exactly");
}

// A three-level path resolves its parent through the separator, and a
// near-miss query reports the two diagnostic families the catalog
// distinguishes: names within the edit distance, then description word
// overlaps (FR-001, FR-008).
auto testNestedParentAndSuggestions() -> void
{
  const auto deep = *System::local().object("package-1/move/core-1");
  check(deep.kind() == "core", "the nested object reports its kind");
  // The path names an intermediate object the catalog never declared, so
  // the parent link has nothing to resolve to and reports none
  // (FR-001).
  check(deep.parent() == nullptr,
        "a path whose intermediate object is absent reports no parent "
        "(FR-001)");

  const auto scratch = *System::local().object("package-1/algebra");
  check(scratch.counters().size() == 2,
        "the scratch object carries exactly its two declared counters");

  // "addend_x" sits within the edit distance of both addends, so the
  // suggestions come from the name family.
  const auto near = scratch.counter<Events>("addend_x");
  check(!near.has_value() && near.error().suggestions.size() == 2
            && near.error().suggestions[0] == "addend_a"
            && near.error().suggestions[1] == "addend_b",
        "a one-character miss suggests both near names (FR-008)");

  // "elapsed" is far from every counter name and shares a word with one
  // description, so the suggestions come from the description family.
  const auto core = *System::local().object("package-1/core-3");
  const auto byWord = core.counter<Events>("elapsed");
  check(!byWord.has_value() && byWord.error().suggestions.size() == 1
            && byWord.error().suggestions[0] == "cycles",
        "a distant query falls back to description word overlap (FR-008)");
}

// The recoverable construction errors a fan-out owes its caller, each one
// refused in the untimed region before any window opens (FR-024).
auto testFanoutConstructionErrors() -> void
{
  const auto core = *System::local().object("package-1/core-3");
  const auto cycles = *core.counter<Events>("cycles");
  const auto ipc = cycles / cycles;
  const auto cores = System::local().objects("core");

  const auto noLeaves = compile(System::local(), Expression<Events> {}, *cores);
  check(!noLeaves.has_value()
            && contains(noLeaves.error().message, "carries no leaves"),
        "an empty exemplar spine is refused (FR-024)");

  const std::vector<const sg::counters::Object*> nothing;
  const auto noSelection = compile(System::local(), ipc, nothing);
  check(!noSelection.has_value()
            && contains(noSelection.error().message, "non-empty selection"),
        "an empty selection is refused (FR-024)");

  const auto scratch = *System::local().object("package-1/splice");
  const auto numerator = *scratch.counter<Events>("numerator");
  // The exemplar draws one leaf from each of two objects, so no single
  // prefix can instantiate it across the selection.
  const auto spanning = numerator / cycles;
  const auto notSameObject = compile(System::local(), spanning, *cores);
  check(!notSameObject.has_value()
            && contains(notSameObject.error().message, "several objects"),
        "an exemplar spanning two objects is refused (FR-024)");

  const std::vector<const sg::counters::Object*> withNull {nullptr};
  const auto nullMember = compile(System::local(), ipc, withNull);
  check(!nullMember.has_value()
            && contains(nullMember.error().message, "null object"),
        "a selection holding a null object is refused (FR-024)");

  const std::vector<const sg::counters::Object*> twice {&core, &core};
  const auto duplicated = compile(System::local(), ipc, twice);
  check(!duplicated.has_value()
            && contains(duplicated.error().message, "duplicates"),
        "a selection repeating an object is refused (FR-024)");

  // An exemplar whose leaves the selected objects do not carry resolves
  // against the tree and is refused by name (FR-024, FR-017).
  const auto deep = *System::local().object("package-1/move/core-1");
  const auto deepOnly = *deep.counter<Events>("deep_only");
  const auto moved = deepOnly / deepOnly;
  const auto wrongObject = compile(System::local(), moved, *cores);
  check(!wrongObject.has_value()
            && contains(wrongObject.error().message, "not in the system tree"),
        "an exemplar missing from a selected object is refused by name "
        "(FR-024)");
}

// A leaf the catalog reports as permission-blocked resolves and carries
// its state, and compiling over it names that state. Nothing is guessed
// (FR-006, FR-007, FR-024).
auto testPermissionBlockedLeaf() -> void
{
  const auto core = *System::local().object("package-1/core-3");
  const auto blocked = core.counter<Events>("stalled");
  check(blocked.has_value()
            && blocked->avail() == Availability::PERMISSION_BLOCKED,
        "a blocked leaf resolves and carries the probed state (FR-007)");
  const Expression<Events> over {*blocked};
  const auto refused = compile(System::local(), over);
  check(!refused.has_value()
            && contains(refused.error().message, "permission_blocked"),
        "compiling over a blocked leaf names its catalog state (FR-024)");
}

// FR-006: an enumeration reports described-ness, which comes from the
// provider data, and countability, which comes from the probe, as separate
// fields. The four catalog states countable, permission_blocked,
// not_encodable, and absent are distinct, and the gap state stays out of
// the catalog.
auto testAvailabilityStates() -> void
{
  const auto core = System::local().object("package-1/core-3");
  if (!core.has_value()) {
    fail("the core object the state scenario reads resolves");
  }
  sg::test::RdctCase cFakeAvailabilityStates(
      "counters_fake_test", "fake.availability_states", rdctFailures);
  const auto entries = core->counters();
  const auto stateOf = [&entries](const std::string_view name)
  {
    const auto found = std::find_if(entries.begin(),
                                    entries.end(),
                                    [name](const CatalogEntry& entry)
                                    { return entry.name == name; });
    return found == entries.end() ? Availability::GAP : found->avail;
  };
  const auto described = [&entries](const std::string_view name)
  {
    const auto found = std::find_if(entries.begin(),
                                    entries.end(),
                                    [name](const CatalogEntry& entry)
                                    { return entry.name == name; });
    return found != entries.end() && !found->description.empty();
  };
  check(described("cycles") && stateOf("cycles") == Availability::COUNTABLE,
        "a described countable entry carries its description and the "
        "countable state as separate fields (FR-006)");
  check(described("stalled")
            && stateOf("stalled") == Availability::PERMISSION_BLOCKED,
        "a permission-aware probe reports permission_blocked without "
        "erasing the provider description (FR-006)");
  check(
      described("unencodable")
          && stateOf("unencodable") == Availability::NOT_ENCODABLE,
      "a refusal to encode reports not_encodable as its own state " "(FR-006)");
  check(stateOf("absent") == Availability::GAP
            && !core->counter<Events>("absent").has_value(),
        "an entry the catalog does not hold stays absent and never "
        "publishes the gap state (FR-006)");
  check(std::ranges::none_of(
            entries.begin(), entries.end(),
            [](const CatalogEntry& entry) { return entry.avail == Availability::GAP; }),
        "the catalog publishes no gap entry, because a gap belongs to one "
        "sampling action (FR-006)");
}

auto testWrap() -> void
{
  const auto wrap = *System::local().object("machine")->counter<Events>("wrap");
  const Expression<Events> wrapExpr {wrap};
  const auto compiled = compile(System::local(), wrapExpr);
  check(compiled.has_value(), "wrap plan compiles");
  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  {
    sg::test::RdctCase cFakeWrapDelta(
        "counters_fake_test", "fake.wrap_delta", rdctFailures);
    check(sameDouble(window.metric(wrapExpr).value, 11.0),
          "one hardware wrap subtracts out mod 2^64 (FR-013, SC-006)");
  }
}

// The composite multiplex ratio, the one product no fold of a
// pairless source can reach: each constituent contributes its
// enabled/running delta ratio raised to its algebraic exponent, and the
// pair-carrying leaves sit on opposite sides of the quotient so one
// exponent is negative (FR-019).
auto testRatioProduct() -> void
{
  const auto sourceA = *System::local().object("package-1/ratio-a");
  const auto sourceB = *System::local().object("package-1/ratio-b");
  const auto aEnabled = *sourceA.counter<TimeDim>("enabled");
  const auto aRunning = *sourceA.counter<TimeDim>("running");
  const auto bRunning = *sourceB.counter<TimeDim>("running");
  const auto bEnabled = *sourceB.counter<TimeDim>("enabled");

  // The pair leaves are quoted by the same object, so every ratio in
  // the product has both halves in the spine. Scripted deltas:
  // a/enabled 200, a/running 50, b/running 50, b/enabled 100.
  const auto composite = aEnabled / (bRunning - aRunning + bEnabled);
  const auto compiled = compile(System::local(), composite);
  check(compiled.has_value(), "the ratio plan compiles");

  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  const auto metric = window.metric(composite);
  // 200 / (50 - 50 + 100) = 2.
  check(sameDouble(metric.value, 2.0),
        "the composite folds its own arithmetic exactly (FR-019)");
  // 50 / 200 = 0.25 at exponent +1, and 50 / 100 = 0.5 at exponent -1,
  // so the product is 0.25 * (1 / 0.5) = 0.5, strictly between the two
  // bounds a single-source product would report.
  {
    sg::test::RdctCase cFakeCompositeRatioProduct(
        "counters_fake_test", "fake.composite_ratio_product", rdctFailures);
    check(sameDouble(metric.runningRatio, 0.5) && metric.runningRatio < 1.0
    && metric.runningRatio > 0.0 && metric.scaled,
    "the folded ratio is the product of the constituent ratios raised "
    "to their exponents (FR-019)");
  }
}

// One pair-carrying leaf quoted by both operands of a quotient, the case
// where a per-occurrence sign cannot give the leaf's exponent: the leaf
// enters the numerator's subtraction at +1 and the denominator's sum at
// -1, so the exponent is 0 and the product is ratio^0 = 1.0. A sign
// product reports the leaf at +1 or -1 there and moves the composite
// ratio off 1.0 (FR-019).
auto testSharedLeafExponent() -> void
{
  const auto source = *System::local().object("package-1/ratio-shared");
  const auto enabled = *source.counter<TimeDim>("enabled");
  const auto running = *source.counter<TimeDim>("running");
  // Scripted deltas: enabled 300, running 100. The enabled slot carries
  // the pair, so it discloses 100 / 300 on its own.
  const auto composite = (enabled - running) / (enabled + running);
  const auto doubled = 2.0 * composite;
  const auto compiled = compile(System::local(), composite, doubled);
  check(compiled.has_value(), "the shared-leaf ratio plan compiles");

  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  const auto metric = window.metric(composite);
  // (300 - 100) / (300 + 100) = 200 / 400.
  check(sameDouble(metric.value, 0.5),
    "a leaf on both sides of the fold folds its own arithmetic exactly "
    "(FR-019)");
  // The two occurrences carry exponents +1 and -1, whose sum is 0, so
  // the enabled leaf's 100 / 300 is raised to the zeroth power and the
  // composite discloses 1.0.
  {
    sg::test::RdctCase cFakeSharedRatioExponent(
        "counters_fake_test", "fake.shared_ratio_exponent", rdctFailures);
    check(sameDouble(metric.runningRatio, 1.0),
    "a leaf on both sides of the fold has exponent zero, so the "
    "composite ratio is 1.0 (FR-019)");
    // A scalar multiple multiplies the folded value and leaves every
    // exponent alone, so the disclosure is the 1.0 above.
    const auto scaled = window.metric(doubled);
    check(sameDouble(scaled.value, 1.0) && sameDouble(scaled.runningRatio, 1.0),
      "a scalar multiple of the composite scales the value and leaves the "
      "exponents alone (FR-015, FR-019)");
  }
}

// The seeded per-sample delta generator, exercised over a whole
// recorder trace: one seed reproduces the sequence a reader can redo
// on paper (T014, FR-036).
auto testSeededTail() -> void
{
  const auto walk =
      *System::local().object("package-1/seeded")->counter<Events>("walk");
  const Expression<Events> walkExpr {walk};
  const auto compiled = compile(System::local(), walkExpr);
  check(compiled.has_value(), "the seeded plan compiles");

  auto recorder = compiled->recorder(4);
  recorder.sample();
  recorder.sample();
  recorder.sample();
  recorder.sample();
  // One step is (state * 37 + 11) mod 2^16. From seed 1: 48, 1787,
  // 66130 reduced to 594, then 21989. Cumulative points: 48, 1835,
  // 2429, 24418.
  const auto column = walkExpr.raw(recorder.view(), "package-1/seeded", "walk");
  check(column.has_value() && column->points[0] == 48
            && column->points[1] == 1835 && column->points[2] == 2429
            && column->points[3] == 24418,
        "the seeded tail walks its whole trace from one seed (T014)");
  // 24418 - 48 = 48 + 1787 + 594 + 21989, the sum of every seeded step
  // the window spans.
  check(sameDouble(walkExpr.fold(recorder.view()).value, 24370.0),
        "the first-to-last fold over the seeded tail sums every step (T014)");
  const auto pairs = walkExpr.foldPairs(recorder.view());
  check(pairs.size() == 3 && sameDouble(pairs[0].value, 1787.0)
            && sameDouble(pairs[1].value, 594.0)
            && sameDouble(pairs[2].value, 21989.0),
        "each pair fold yields its own seeded step (T014, FR-018)");
}

// A pair-carrying leaf whose enabled time never advances across the
// window. The fold has no measured fraction to report and states full
// rate, scaled false (FR-019).
auto testFrozenPairRatio() -> void
{
  const auto source = *System::local().object("package-1/ratio-frozen");
  const auto enabled = *source.counter<TimeDim>("enabled");
  const auto running = *source.counter<TimeDim>("running");
  const auto ratio = enabled / running;
  const auto compiled = compile(System::local(), ratio);
  check(compiled.has_value(), "the frozen-pair plan compiles");
  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  const auto metric = window.metric(ratio);
  // 7 / 50 across the window: enabled did not move, so the leaf
  // discloses no measured fraction and the fold states full rate.
  // (7 - 7) / (50 - 0) = 0: the enabled delta is zero, so the
  // quotient folds to zero while the disclosure states full rate.
  check(sameDouble(metric.value, 0.0),
        "the frozen-pair composite folds its own arithmetic exactly");
  check(sameDouble(metric.runningRatio, 1.0) && !metric.scaled,
    "a pair with no elapsed enabled time discloses full rate, scaled "
    "false (FR-019)");
}

// A pair-carrying leaf whose two halves advance by the same amount, the
// ordinary un-multiplexed source. The fold compiles both halves, so the
// pair discloses a full fraction: the rate test takes its full-rate edge
// and the disclosure carries no scale (FR-019).
// FR-019, FR-041: one case over the three pair shapes the requirement
// names. A multiplexed window discloses the running delta over
// the enabled delta, a pair with no elapsed enabled time states full rate,
// and a pair that ran whole states full rate.
auto testRatioRecipe() -> void
{
  sg::test::RdctCase cFakeRatioRecipe(
      "counters_fake_test", "fake.ratio_recipe", rdctFailures);
  const auto multiplexed = *System::local().object("package-1/recipe");
  const auto enabled = *multiplexed.counter<TimeDim>("enabled");
  const auto running = *multiplexed.counter<TimeDim>("running");
  const auto quotient = enabled / running;
  auto compiled = compile(System::local(), quotient);
  check(compiled.has_value(), "the multiplexed pair plan compiles");
  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  const auto metric = window.metric(quotient);
  check(sameDouble(metric.runningRatio, 0.25) && metric.runningRatio < 1.0
            && metric.runningRatio > 0.0 && metric.scaled,
        "the disclosed ratio is the running delta over the enabled delta and "
        "is flagged as scaled (FR-019, FR-041)");

  const auto frozen = *System::local().object("package-1/recipe-frozen");
  const auto frozenEnabled = *frozen.counter<TimeDim>("enabled");
  const auto frozenRunning = *frozen.counter<TimeDim>("running");
  const auto frozenRatio = frozenEnabled / frozenRunning;
  auto frozenPlan = compile(System::local(), frozenRatio);
  check(frozenPlan.has_value(), "the frozen pair plan compiles");
  sg::counters::Scope frozenWindow {*frozenPlan};
  frozenWindow.start();
  frozenWindow.finish();
  check(sameDouble(frozenWindow.metric(frozenRatio).runningRatio, 1.0)
            && !frozenWindow.metric(frozenRatio).scaled,
        "a pair with no elapsed enabled time states full rate, unscaled "
        "(FR-019)");

  const auto full = *System::local().object("package-1/recipe-full");
  const auto fullEnabled = *full.counter<TimeDim>("enabled");
  const auto fullRunning = *full.counter<TimeDim>("running");
  const auto fullSum = fullEnabled + fullRunning;
  auto fullPlan = compile(System::local(), fullSum);
  check(fullPlan.has_value(), "the full-rate pair plan compiles");
  sg::counters::Scope fullWindow {*fullPlan};
  fullWindow.start();
  fullWindow.finish();
  check(sameDouble(fullWindow.metric(fullSum).runningRatio, 1.0)
            && !fullWindow.metric(fullSum).scaled,
        "a pair that ran whole states full rate, unscaled (FR-019)");
}

auto testFullRatePairRatio() -> void
{
  const auto source = *System::local().object("package-1/ratio-full");
  const auto enabled = *source.counter<TimeDim>("enabled");
  const auto running = *source.counter<TimeDim>("running");
  const auto sum = enabled + running;
  const auto compiled = compile(System::local(), sum);
  check(compiled.has_value(), "the full-rate plan compiles");
  sg::counters::Scope window {*compiled};
  window.start();
  window.finish();
  const auto metric = window.metric(sum);
  // Both scripted halves step by 900 across the window, so the sum folds
  // 900 + 900 and the pair discloses 900 / 900 = 1.
  check(sameDouble(metric.value, 1800.0),
        "the full-rate pair folds its own scripted arithmetic exactly");
  check(sameDouble(metric.runningRatio, 1.0) && !metric.scaled,
    "a source that ran at full rate discloses full rate, scaled false "
    "(FR-019)");
}

// A window reader opened directly over addresses the scripted provider
// does not serve. Every scripted address the system resolves passes this
// path, so the two refusals below are reachable only through the open
// contract itself: a leaf set the provider cannot serve opens no window,
// and an address carrying no separator names no object at all
// (FR-011, FR-036, T066).
auto openRefusalScenario() -> void
{
  FakeProvider provider;
  provider.addObject("package-1/core-3", "core", "a scripted core");
  static_cast<void>(provider.addCounter(
      "package-1/core-3", "cycles", "ops", "cycles elapsed"));
  const Target where {};
  check(provider.open(LeafSet {.addresses = {"package-1/core-3/cycles"}}, where)
            != nullptr,
        "a scripted address opens a window");
  check(provider.open(LeafSet {.addresses = {"nosuchobject/cycles"}}, where)
            == nullptr,
        "an address naming an undeclared object opens no window");
  check(provider.open(LeafSet {.addresses = {"package-1/core-3/nosuchleaf"}},
                      where)
            == nullptr,
        "an address naming an undeclared leaf opens no window");
  check(provider.open(LeafSet {.addresses = {"nodelimiter"}}, where) == nullptr,
        "an address carrying no separator names no object at all");
}

// The scripted group refusal (D-18, PD-09): `setGroupLeafLimit` scripts the
// widest leaf set one object's `open` accepts, so a harness-level test can
// make a wide group fail where one event with its two anchors opens. No
// catalog fact reaches this state, because the plan compiler refuses an
// unknown leaf before `open` runs, and the refusal message names the object
// path and the leaf count the caller asked for. An object nobody scripts
// keeps the refusals of an undeclared object or counter only, and the last
// call for an object holds.
auto groupLeafRefusalScenario() -> void
{
  FakeProvider provider;
  provider.addObject("package-1/core-9", "core", "a core with a leaf limit");
  provider.addObject(
      "package-1/core-10", "core", "a core with no scripted set");
  for (const std::string_view object :
       {"package-1/core-9", "package-1/core-10"})
  {
    for (const std::string_view leaf :
         {"cycles", "instructions", "branches", "l1-dcache"})
    {
      provider.addCounter(object, leaf, "ops", "a scripted leaf");
    }
  }
  const Target where {};
  const std::vector<std::string> wide {
      "package-1/core-9/cycles",
      "package-1/core-9/instructions",
      "package-1/core-9/branches",
      "package-1/core-9/l1-dcache",
  };
  provider.setGroupLeafLimit("package-1/core-9", 3);
  check(provider.open(LeafSet {.addresses = wide}, where) == nullptr,
        "a leaf set wider than the scripted count opens no window (D-18)");
  const auto refusal = provider.lastRefusalMessage();
  check(contains(refusal, "package-1/core-9") && contains(refusal, "4"),
    "the refusal message names the object path and the refused leaf "
    "count (PD-09)");
  // One event with both anchors of its own device is the narrow set the
  // retry of D-18 opens: three leaves at a scripted count of three.
  check(provider.open(LeafSet {.addresses = {"package-1/core-9/branches",
                                             "package-1/core-9/cycles",
                                             "package-1/core-9/instructions"}},
                      where)
            != nullptr,
        "a three-leaf set of one event with both anchors opens a window");
  // An object with no scripted limit is skipped whole by the refusal, so
  // the same width opens and the present refusals stay the only ones.
  const std::vector<std::string> unscriptedWide {
      "package-1/core-10/cycles",
      "package-1/core-10/instructions",
      "package-1/core-10/branches",
      "package-1/core-10/l1-dcache",
  };
  check(provider.open(LeafSet {.addresses = unscriptedWide}, where) != nullptr,
        "an object with no scripted limit opens a set of the same width");
  check(provider.open(LeafSet {.addresses = {"package-1/core-10/nosuchleaf"}},
                      where)
            == nullptr,
        "an unscripted object still refuses an undeclared leaf");
  // The last call for an object is the scripted count: widening the count
  // admits the set the earlier count refused, and narrowing it refuses
  // that set again.
  provider.setGroupLeafLimit("package-1/core-9", 4);
  check(provider.open(LeafSet {.addresses = wide}, where) != nullptr,
        "the last scripted count is the one open refuses a wider set by");
  provider.setGroupLeafLimit("package-1/core-9", 3);
  check(provider.open(LeafSet {.addresses = wide}, where) == nullptr,
        "a later call for the same object replaces the scripted count");

  // The plan compiler hands every group's leaf set to the provider's
  // open, so the scripted count of two refuses a three-leaf group and
  // the compile carries the refusal to its caller (FR-011, D-18).
  const auto narrow = *System::local().object("package-9/cpu-2");
  const auto cycles = narrow.counter<Events>("cycles");
  const auto instructions = narrow.counter<Events>("instructions");
  const auto branches = narrow.counter<Events>("branches");
  check(cycles.has_value() && instructions.has_value() && branches.has_value(),
        "the narrow core serves the three leaves the plan spans");
  const Expression<Events> a {*cycles};
  const Expression<Events> b {*instructions};
  const Expression<Events> c {*branches};
  const auto wideCompile = compile(System::local(), a + b + c, a, b, c);
  {
    sg::test::RdctCase cFakeOpenRefused(
        "counters_fake_test", "fake.open_refused", rdctFailures);
    check(!wideCompile.has_value(),
          "a plan wider than the scripted count compiles to a refusal");
  }
  if (!wideCompile.has_value()) {
    {
      sg::test::RdctCase cFakeOpenNoWindowStated(
          "counters_fake_test", "fake.open_no_window_stated", rdctFailures);
      check(
          contains(wideCompile.error().message,
                   "provider cannot open a window for its leaves"),
          "the refusal names the window open the provider declined " "(FR-"
                                                                     "011)");
    }
  }
}

// A scalar multiple of a composite: the scale is one node over the
// spine root, so the fold multiplies the sum the addition node folds to
// and that node keeps both operands at full weight (FR-016, T066).
auto scaledCompositeScenario() -> void
{
  using sg::counters::Expression;
  using sg::counters::Scope;
  const auto core = *System::local().object("package-1/core-3");
  const auto work = core.counter<Events>("instructions");
  const auto cycle = core.counter<Events>("cycles");
  check(work.has_value() && cycle.has_value(),
        "the scripted core serves the two leaves the composite spans");
  const Expression<Events> a {*work};
  const Expression<Events> b {*cycle};
  const auto sum = a + b;
  const auto scaled = 3.0 * sum;
  auto compiled = compile(System::local(), scaled, a, b);
  if (!compiled.has_value()) {
    fail("the scaled composite plan compiles");
  }
  Scope window {*compiled};
  window.start();
  window.finish();
  check(
    sameDouble(window.metric(scaled).value,
    3.0 * (window.metric(a).value + window.metric(b).value)),
    "a scalar multiple of a composite scales the sum its operands fold "
    "to exactly (FR-016)");
}

// A scalar multiple of a composite whose operands are themselves
// arithmetic: the scale multiplies the composite's folded value, so the
// quotient and the sum keep their own arithmetic (FR-015).
auto scaledQuotientScenario() -> void
{
  using sg::counters::Expression;
  using sg::counters::Scope;
  const auto core = *System::local().object("package-1/core-3");
  const auto work = core.counter<Events>("instructions");
  const auto cycle = core.counter<Events>("cycles");
  check(work.has_value() && cycle.has_value(),
        "the scripted core serves the two leaves the quotient spans");
  const Expression<Events> a {*work};
  const Expression<Events> b {*cycle};
  const auto quotient = a / b;
  const auto sum = a + b;
  const auto doubledQuotient = 2.0 * quotient;
  const auto doubledSum = 2.0 * sum;
  auto compiled = compile(
      System::local(), a, b, quotient, sum, doubledQuotient, doubledSum);
  if (!compiled.has_value()) {
    fail("the scaled quotient plan compiles");
  }
  Scope window {*compiled};
  window.start();
  window.finish();
  // Both scripted sequences are past their explicit points, so the
  // window spans the tail deltas: instructions 2100, cycles 100. The
  // two undoubled folds pin them.
  check(sameDouble(window.metric(quotient).value, 21.0)
            && sameDouble(window.metric(sum).value, 2200.0),
        "the undoubled folds pin the window's scripted deltas (FR-036)");
  // 2 * (2100 / 100) and 2 * (2100 + 100).
  check(sameDouble(window.metric(doubledQuotient).value, 42.0)
            && sameDouble(window.metric(doubledSum).value, 4400.0),
        "a scalar multiple of a composite scales its folded value (FR-015)");
  check(window.metric(doubledQuotient).scaled
    && window.metric(doubledSum).scaled
    && !window.metric(quotient).scaled && !window.metric(sum).scaled,
    "the scaled flag reports a scale the caller applied and no other "
    "(FR-019)");
}

// A scaled expression taken as a spliced operand: the division splices
// the scale node into a position past the three nodes the left operand
// contributed, so the fold reaches it through a remapped left index. The
// scaled spine is the right operand on purpose, because a left operand
// splices at base zero and a remap there changes nothing
// (FR-015, US1 scenario 3).
auto scaledSplicedOperandScenario() -> void
{
  using sg::counters::Expression;
  using sg::counters::Scope;
  const auto scratch = *System::local().object("package-1/splice");
  const auto only = *scratch.counter<Events>("only");
  const auto numerator = *scratch.counter<Events>("numerator");
  const auto scaledOperand = *scratch.counter<Events>("scaled_operand");
  // Every window of this object sees the same deltas, because each
  // leaf's tail step repeats its scripted step: only 200, numerator
  // 2100, scaled_operand 400 (FR-036). The scaled leaf's delta differs
  // from every other leaf of the composition, so a scale node reaching
  // the wrong operand folds a value of its own: node 0 is the leaf
  // `only` at 200, which divides as 2300 / 400 = 5.75.
  const auto sum = only + numerator;
  const auto doubledOperand = 2.0 * Expression<Events> {scaledOperand};
  const auto folded = sum / doubledOperand;
  auto compiled = compile(System::local(), folded);
  if (!compiled.has_value()) {
    fail("the spliced scaled-operand plan compiles");
  }
  Scope window {*compiled};
  window.start();
  window.finish();
  // (200 + 2100) / (2 * 400) = 2300 / 800.
  check(sameDouble(window.metric(folded).value, 2.875),
    "a scaled expression spliced as an operand folds its own "
    "arithmetic exactly (FR-015, US1 scenario 3)");
}

}  // namespace

// A fan-out over every core opens one window per core, so the plan holds
// several groups. Only the group owning the plan's last leaf writes the
// disclosure column, which leaves each earlier group with no column of
// its own (FR-007). A provider reading such a group writes no disclosure
// beside its points.
auto testMultiGroupDisclosure() -> void
{
  const auto allCores = System::local().objects("core");
  check(allCores.has_value() && allCores->size() > 1,
        "the fixture publishes more than one core");
  if (!allCores.has_value() || allCores->size() <= 1) {
    return;
  }
  const auto core = *System::local().object("package-1/core-3");
  const auto cycles = *core.counter<Events>("cycles");
  const auto instructions = *core.counter<Events>("instructions");
  const auto ipc = instructions / cycles;

  auto fanout = compile(System::local(), ipc, *allCores);
  check(fanout.has_value(), "a fan-out over every core compiles");
  if (!fanout.has_value()) {
    return;
  }
  sg::counters::FanoutPlan target = std::move(*fanout);
  auto rec = target.recorder(2);
  rec.sample();
  rec.sample();
  const auto folded = target.fold(ipc, rec.view());
  check(folded.size() == allCores->size(),
        "the fan-out reports one metric per selected core");
}

// A window opened with the default disclosure column writes its leaves
// and writes no disclosure (FR-007).
auto testOpenWithoutDisclosure() -> void
{
  FakeProvider provider;
  provider.addCounter("machine", "quiet", "ops", "opened with no disclosure");
  provider.setPoints("machine", "quiet", {4}, 0);
  const Target where {};
  auto window = provider.open(LeafSet {.addresses = {"machine/quiet"}}, where);
  if (window == nullptr) {
    fail("the fake leaf opens with no disclosure column");
  }
  std::vector<std::uint64_t> columns(1, 0);
  PointSink sink(columns.data(), 1, 1, 1, 0);
  window->readPoints(sink);
  check(columns[0] == 4,
    "a fake sample with no disclosure column writes the leaf alone "
    "(FR-007)");
}

auto main() -> int
{
  sg::test::RdctFallback rdctFallback;
  testOpenWithoutDisclosure();
  testRegistration();
  testTreeWalk();
  testAvailabilityStates();
  testResolutionDiagnostics();
  testCompileZeroReads();
  testScopeExactness();
  testAdditiveAlgebra();
  testConstructionAndFoldEdges();
  testMultiExpressionSplice();
  testMoveAssignment();
  testNestedParentAndSuggestions();
  testFanoutConstructionErrors();
  testPermissionBlockedLeaf();
  testWrap();
  testRatioProduct();
  testRatioRecipe();
  testSharedLeafExponent();
  testFrozenPairRatio();
  testFullRatePairRatio();
  testSeededTail();
  testMultiGroupDisclosure();
  openRefusalScenario();
  groupLeafRefusalScenario();
  scaledCompositeScenario();
  scaledQuotientScenario();
  scaledSplicedOperandScenario();
  std::printf("counters_fake_test: all checks passed\n");
  return rdctFailures == 0 ? 0 : 1;
}
