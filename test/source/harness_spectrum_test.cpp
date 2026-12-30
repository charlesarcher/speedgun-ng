// ============================================================================
// T060, T008, T009: the spectrum kernel of specs/043-fwq-ftq, driven as the
// pure function over a sample span the plan states (US3, module M-E). The
// transform names the strongest periods of a scripted span, keeps a bin
// whose power stands above three times the median of bins 1 through N/2,
// reads at most 65,536 points and names the skipped count (FR-018, SC-002,
// D-5, R-13). The resample turns a scripted FWQ unit-time series into the
// transform input at the median unit time (FR-017, R-12). The kernel reads
// no probe, no seam, no provider and no clock, so every row scripts a span
// and reads the period list back (FR-025). The tone cases stand at or below
// 4,096 points and the suite carries one cap case, the budget R-6 measures
// at the cap. Frameworkless check()/fail() convention, the way
// harness_json_schema_test.cpp carries it.
// ============================================================================

#include <algorithm>
#include <atomic>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <new>
#include <ranges>
#include <tuple>
#include <utility>
#include <vector>

#include "detail/json_fixture.hpp"
#include "detail/spectrum.hpp"

using sg::test::check;
using sg::test::sameValue;

#if defined(__SANITIZE_THREAD__)
#  define SG_TEST_HAS_TSAN 1
#elif defined(__has_feature)
#  if __has_feature(thread_sanitizer)
#    define SG_TEST_HAS_TSAN 1
#  else
#    define SG_TEST_HAS_TSAN 0
#  endif
#else
#  define SG_TEST_HAS_TSAN 0
#endif

#if !SG_TEST_HAS_TSAN
#  if defined(__GNUC__) && !defined(__clang__)
// The counters below pair malloc with free on purpose; GCC 16 names the
// pairing a mismatch, so the diagnostic stands off inside the block.
#    pragma GCC diagnostic push
#    pragma GCC diagnostic ignored "-Wmismatched-new-delete"
#  endif
static std::atomic<std::uint64_t> allocationCount {0};
static std::atomic<std::size_t> firstAllocationBytes {0};
static std::atomic<std::size_t> totalAllocationBytes {0};

auto operator new(std::size_t size) -> void*
{
  if (allocationCount.fetch_add(1) == 0) {
    firstAllocationBytes.store(size);
  }
  totalAllocationBytes.fetch_add(size);
  return std::malloc(size);
}

auto operator new[](std::size_t size) -> void*
{
  if (allocationCount.fetch_add(1) == 0) {
    firstAllocationBytes.store(size);
  }
  totalAllocationBytes.fetch_add(size);
  return std::malloc(size);
}

// The nothrow form stands outside the counters: libstdc++'s sort buffer
// asks for it, and pairing it with the malloc above keeps one allocator
// class on both sides of the pair under ASan.
auto operator new(std::size_t size, const std::nothrow_t&) noexcept -> void*
{
  return std::malloc(size);
}

auto operator delete(void* pointer) noexcept -> void
{
  std::free(pointer);
}

auto operator delete(void* pointer, std::size_t) noexcept -> void
{
  std::free(pointer);
}

auto operator delete[](void* pointer) noexcept -> void
{
  std::free(pointer);
}

auto operator delete[](void* pointer, std::size_t) noexcept -> void
{
  std::free(pointer);
}
#  if defined(__GNUC__) && !defined(__clang__)
#    pragma GCC diagnostic pop
#  endif
#endif

namespace
{

// The step the transform reads, the median unit time an FWQ run at a 1 us
// unit time answers (FR-017).
constexpr std::uint64_t kStepNs = 1000;

constexpr double kTwoPi = 6.28318530717958647692528676655900577;

// One planted bin of a span: the cosine of bin `bin` of `points` samples,
// the period `points * kStepNs / bin` ns. A period that stands at an exact
// bin of the span reads with no leakage, so the row names the period the
// span carries (FR-018, R-7).
struct Plant
{
  std::uint64_t bin = 0;
  double amplitude = 0.0;
};

auto planted(const std::size_t points,
             const std::vector<Plant>& plants) -> std::vector<double>
{
  std::vector<double> samples(points, 0.0);
  for (const Plant& plant : plants) {
    for (std::size_t n = 0; n < points; ++n) {
      samples[n] += plant.amplitude
          * std::cos(kTwoPi * static_cast<double>(plant.bin)
                     * static_cast<double>(n) / static_cast<double>(points));
    }
  }
  return samples;
}

// The period of one bin of a span, the reading the kernel states (FR-019).
constexpr auto binPeriodNs(const std::uint64_t points,
                           const std::uint64_t bin) -> std::uint64_t
{
  return (points * kStepNs) / bin;
}

// The transform is a pure function of its samples and step, so a later call
// with the same input answers the same result. The cases below repeat some
// inputs, and the 20,000-point and 65,536-point spans cost most of the run
// under the coverage build. The cache keeps one real call per distinct
// input. The allocation check and the second call of each determinism pair
// still call the transform directly.
auto dftPeriodsOnce(const std::vector<double>& samples,
                    const std::uint64_t stepNs) -> sg::detail::SpectrumResult
{
  static std::vector<
      std::pair<std::pair<std::uint64_t, std::vector<std::uint64_t>>,
                sg::detail::SpectrumResult>>
      cache;
  std::vector<std::uint64_t> bits;
  bits.reserve(samples.size());
  for (const double sample : samples) {
    bits.push_back(std::bit_cast<std::uint64_t>(sample));
  }
  const auto key = std::make_pair(stepNs, std::move(bits));
  for (const auto& entry : cache) {
    if (entry.first == key) {
      return entry.second;
    }
  }
  auto answer = sg::detail::dftPeriods(samples, stepNs);
  cache.emplace_back(key, answer);
  return answer;
}

// FR-018: a pure tone names its own period, strongest, at the head.
auto aPureToneNamesItsPeriod() -> void
{
  constexpr std::uint64_t kPoints = 1024;
  constexpr std::uint64_t kBin = 64;
  const auto samples = planted(kPoints, {Plant {kBin, 1.0}});
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == kPoints, "the transform reads every point (FR-018)");
  check(answer.skippedPoints == 0,
        "a span at the cap's floor skips no point (FR-018)");
  check(answer.stepNs == kStepNs,
        "the answer carries the step it read (FR-017)");
  check(answer.periods.size() <= sg::detail::kSpectrumTop,
        "the list stands at or below the five-entry cut (FR-018)");
  if (!answer.periods.empty()) {
    const auto& head = answer.periods.front();
    check(head.periodNs == binPeriodNs(kPoints, kBin),
          "the head names the planted 16 us period (FR-018, FR-019)");
    check(sameValue(head.powerRatio, 1.0),
          "the head carries the strongest power (FR-019)");
  }
}

// FR-017: one span of N bin powers is allocated before the loop and nothing
// is allocated inside the loop. A constant zero span makes the observable
// allocations deterministic: the N-bin power span, then the N/2-bin sorted
// workspace after the loop.
auto theTransformAllocatesOneSpanBeforeItsLoop() -> void
{
  constexpr std::uint64_t kPoints = 1024;
  const std::vector<double> samples(kPoints, 0.0);
#if !SG_TEST_HAS_TSAN
  allocationCount.store(0);
  firstAllocationBytes.store(0);
  totalAllocationBytes.store(0);
#endif
  const auto answer = sg::detail::dftPeriods(samples, kStepNs);
  check(answer.points == kPoints, "the transform reads every point (FR-018)");
#if !SG_TEST_HAS_TSAN
  check(firstAllocationBytes.load() == kPoints * sizeof(double),
        "the transform allocates one span of N bins before its loop");
  check(allocationCount.load() == 2
            && totalAllocationBytes.load()
                == (kPoints + kPoints / 2) * sizeof(double),
        "the transform allocates one span of N bins before its loop and "
        "nothing inside it");
#endif
}

// FR-018: two tones rank strongest first, each with its power relative to
// the strongest bin.
auto twoTonesRankStrongestFirst() -> void
{
  constexpr std::uint64_t kPoints = 1024;
  const auto samples = planted(kPoints, {Plant {32, 2.0}, Plant {64, 1.0}});
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.periods.size() >= 2, "the two tones stand kept (FR-018)");
  if (answer.periods.size() >= 2) {
    check(answer.periods[0].periodNs == binPeriodNs(kPoints, 32),
          "the louder 32 us tone stands first (FR-018)");
    check(answer.periods[1].periodNs == binPeriodNs(kPoints, 64),
          "the quieter 16 us tone stands second (FR-018)");
    check(sameValue(answer.periods[0].powerRatio, 1.0),
          "the head carries the strongest power (FR-019)");
    check(sameValue(answer.periods[1].powerRatio, 0.25),
          "the quieter tone carries a quarter of the power (FR-019)");
  }
}

// FR-018, SC-002: a constant series leaves every bin of 1 through N/2 at
// zero power, so the strict comparison against three times the median
// keeps nothing and the list stands empty.
auto aConstantSeriesAnswersAnEmptyList() -> void
{
  const std::vector<double> samples(1024, 0.0);
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == 1024, "the transform reads the whole span (FR-018)");
  check(answer.periods.empty(),
        "a constant series names no period (FR-018, SC-002)");
}

// FR-018, SC-002, R-7: a constant at 1000.0 stands level across the span,
// so the window mean stands removed ahead of the bin loop, bins 1 through
// N/2 read equal power, the floor the recurrence leaves reads zero, and the
// strict compare against three times the median keeps nothing.
auto aNonzeroConstantAnswersAnEmptyList() -> void
{
  const std::vector<double> samples(1024, 1000.0);
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == 1024, "the transform reads the whole span (FR-018)");
  check(answer.periods.empty(),
        "a constant series at 1000.0 names no period (FR-018, SC-002)");
}

// FR-018: a one-sample span leaves no bin, so the list stands empty.
auto oneSampleAnswersAnEmptyList() -> void
{
  const std::vector<double> samples {1000.0};
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == 1, "the transform reads the one point (FR-018)");
  check(answer.skippedPoints == 0, "a one-point span skips no point (FR-018)");
  check(answer.periods.empty(), "a one-sample span names no period (FR-018)");
}

// FR-018, FR-025: a span at or below the cap reads every point.
auto theCapReadsEveryPoint() -> void
{
  constexpr std::uint64_t kPoints = 4096;
  constexpr std::uint64_t kBin = 256;
  const auto samples = planted(kPoints, {Plant {kBin, 1.0}});
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == kPoints,
        "a span below the cap of 65,536 reads every point (FR-018, FR-025)");
  check(answer.skippedPoints == 0,
        "a span below the cap skips no point (FR-018, FR-025)");
  check(!answer.periods.empty(), "the tone stands kept (FR-018)");
  if (!answer.periods.empty()) {
    check(answer.periods.front().periodNs == binPeriodNs(kPoints, kBin),
          "the head names the planted 16 us period (FR-018)");
  }
}

// FR-018, FR-025: a 70,000-point span reads as its last 65,536 points and
// discloses the 4,464 points the read skipped.
auto aLongerSeriesDisclosesTheSkippedCount() -> void
{
  constexpr std::size_t kSpan = 70000;
  constexpr std::uint64_t kPoints = 65536;
  constexpr std::uint64_t kBin = 4096;
  std::vector<double> samples;
  samples.reserve(kSpan);
  for (std::size_t n = 0; n < kSpan; ++n) {
    samples.push_back(std::cos(kTwoPi * static_cast<double>(kBin * kStepNs)
                               * static_cast<double>(n)
                               / static_cast<double>(kPoints * kStepNs)));
  }
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == kPoints,
        "the transform reads the cap of 65,536 points (FR-018, FR-025)");
  check(answer.skippedPoints == kSpan - kPoints,
        "the answer names the 4,464 skipped points (FR-018, FR-025)");
  check(!answer.periods.empty(), "the tone of the last window stands kept");
  if (!answer.periods.empty()) {
    check(answer.periods.front().periodNs == binPeriodNs(kPoints, kBin),
          "the head names the 16 us period of the last window (FR-018)");
  }
}

// FR-018, FR-025: a six-tone span keeps five entries, strongest first, and
// the sixth period stands out of the list.
auto sixTonesKeepFiveEntries() -> void
{
  constexpr std::uint64_t kPoints = 4096;
  const auto samples = planted(kPoints,
                               {Plant {8, 6.0},
                                Plant {16, 5.0},
                                Plant {32, 4.0},
                                Plant {64, 3.0},
                                Plant {128, 2.0},
                                Plant {256, 1.0}});
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.periods.size() == sg::detail::kSpectrumTop,
        "the list cuts at five entries (FR-018, FR-025)");
  const std::uint64_t expected[5] = {binPeriodNs(kPoints, 8),
                                     binPeriodNs(kPoints, 16),
                                     binPeriodNs(kPoints, 32),
                                     binPeriodNs(kPoints, 64),
                                     binPeriodNs(kPoints, 128)};
  for (std::size_t rank = 0; rank < answer.periods.size() && rank < 5; ++rank) {
    check(answer.periods[rank].periodNs == expected[rank],
          "the ranks read the five strongest periods in order (FR-018)");
  }
  for (const auto& period : answer.periods) {
    check(period.periodNs != binPeriodNs(kPoints, 256),
          "the sixth tone stands out of the list (FR-018, FR-025)");
  }
  for (std::size_t rank = 1; rank < answer.periods.size(); ++rank) {
    const double standing = answer.periods[rank].powerRatio;
    const double ahead = answer.periods[rank - 1].powerRatio;
    check(standing <= ahead, "the list ranks strongest first (FR-018)");
  }
}

// The span that pins the median's domain: 251 points give 125 bins, an
// odd count with no Nyquist bin, so adding bin 0 changes the median index.
// Bins 1 through 63
// carry one cosine, bin 8 carries a tone of power ten times that level,
// and bins 64 through 125 carry sixteen times that level. The median over
// bins 1 through N/2 is the tone's power, so three times it drops the
// whole list; adding bin 0 shifts the median down to the low power, so
// the tone and the high bins stand kept (FR-018, R-7).
auto medianDomainSpan() -> std::vector<double>
{
  constexpr std::size_t kPoints = 251;
  constexpr std::uint64_t kToneBin = 8;
  std::vector<double> samples(kPoints, 0.0);
  for (std::size_t n = 0; n < kPoints; ++n) {
    const double at = static_cast<double>(n);
    for (std::uint64_t bin = 1; bin <= kPoints / 2; ++bin) {
      double amplitude = 4.0;
      if (bin <= 63) {
        amplitude = 1.0;
      }
      if (bin == kToneBin) {
        amplitude = std::sqrt(10.0);
      }
      samples[n] += amplitude
          * std::cos(kTwoPi * static_cast<double>(bin) * at
                     / static_cast<double>(kPoints));
    }
  }
  return samples;
}

// FR-018: the median stands over bins 1 through N/2, the DC bin out. The
// span gives an empty list only when bin 0 stays out of the median.
auto theMedianStandsOverBinsOneToHalf() -> void
{
  constexpr std::uint64_t kPoints = 251;
  const auto samples = medianDomainSpan();
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == kPoints,
        "the median-domain window reads 251 points (FR-018)");
  check(answer.periods.empty(),
        "the median of bins 1 through N/2 drops the tone when bin 0 stands out "
        "(FR-018)");
}

// FR-018: a bin whose power stands below three times the median of bins 1
// through N/2 stands dropped. The flat span leaves every bin of 1 through
// N/2 - 1 at one level, so the threshold reads three times that level and
// the tone at twice the level stands dropped.
auto aBinBelowTheThresholdStandsDropped() -> void
{
  constexpr std::size_t kPoints = 256;
  std::vector<double> samples(kPoints, 0.0);
  for (std::size_t n = 0; n < kPoints; ++n) {
    const double at = static_cast<double>(n);
    for (std::uint64_t bin = 1; bin < kPoints / 2; ++bin) {
      samples[n] += std::cos(kTwoPi * static_cast<double>(bin) * at
                             / static_cast<double>(kPoints));
    }
    samples[n] += std::sin(kTwoPi * 8.0 * at / static_cast<double>(kPoints));
  }
  const auto answer = dftPeriodsOnce(samples, kStepNs);

  check(answer.points == kPoints, "the transform reads the flat span (FR-018)");
  check(answer.periods.empty(),
        "a bin at twice the median level stands dropped (FR-018)");
}

// Exact double identity: -Werror=float-equal rules out `==`, and the
// reference rows are copies of the answer rows, so the pair stands equal
// or the order breaks.
auto exactSame(const double left, const double right) -> bool
{
  return !(left < right) && !(right < left);
}

// FR-018: the reference order the one sort must answer. The transform once
// ran two stable passes over the kept bins: the period pass first, the power
// pass keeping the period order for a tie. Run over the returned rows, the
// pair answers power descending, then period ascending, then the row order
// the period carries.
auto referenceTwoPassOrder(std::vector<sg::detail::SpectrumPeriod> rows)
    -> std::vector<sg::detail::SpectrumPeriod>
{
  std::ranges::stable_sort(rows,
                           std::less<> {},
                           [](const sg::detail::SpectrumPeriod& item)
                           { return item.periodNs; });
  std::ranges::stable_sort(rows,
                           std::greater<> {},
                           [](const sg::detail::SpectrumPeriod& item)
                           { return item.powerRatio; });
  return rows;
}

// FR-018: the one sort in the transform answers the two stable passes over
// every input shape the cases plant, and over the five tie shapes a crafted
// span stands for: equal power with an equal period, equal power with a
// different period, a different power with an equal period, and the two
// underflow-band shapes at an amplitude of 1e-150.
auto theOneSortAnswersTheTwoStablePassesOrder() -> void
{
  std::vector<std::vector<double>> inputs = {
      planted(1024, {Plant {64, 1.0}}),
      planted(1024, {Plant {32, 2.0}, Plant {64, 1.0}}),
      planted(4096, {Plant {256, 1.0}}),
      planted(4096,
              {Plant {8, 6.0},
               Plant {16, 5.0},
               Plant {32, 4.0},
               Plant {64, 3.0},
               Plant {128, 2.0},
               Plant {256, 1.0}}),
      medianDomainSpan(),
      std::vector<double>(1024, 0.0),
      std::vector<double>(1024, 1000.0),
      std::vector<double> {1000.0},
  };
  {
    constexpr std::size_t kPoints = 256;
    std::vector<double> flat(kPoints, 0.0);
    for (std::size_t n = 0; n < kPoints; ++n) {
      const double at = static_cast<double>(n);
      for (std::uint64_t bin = 1; bin < kPoints / 2; ++bin) {
        flat[n] += std::cos(kTwoPi * static_cast<double>(bin) * at
                            / static_cast<double>(kPoints));
      }
      flat[n] += std::sin(kTwoPi * 8.0 * at / static_cast<double>(kPoints));
    }
    inputs.push_back(flat);
  }
  {
    constexpr std::size_t kSpan = 70000;
    constexpr std::uint64_t kPoints = 65536;
    constexpr std::uint64_t kBin = 4096;
    std::vector<double> longer;
    longer.reserve(kSpan);
    for (std::size_t n = 0; n < kSpan; ++n) {
      longer.push_back(std::cos(kTwoPi * static_cast<double>(kBin * kStepNs)
                                * static_cast<double>(n)
                                / static_cast<double>(kPoints * kStepNs)));
    }
    inputs.push_back(std::move(longer));
  }
  // The crafted ties: a 20,000-point span at a 1,000 ns step puts bins 7997
  // and 8000 on one period (2,500 ns), and bin 7900 on its own.
  const auto tieEqualPeriod =
      planted(20000, {Plant {7997, 1.0}, Plant {8000, 1.0}});
  const auto tieEqualPower =
      planted(20000, {Plant {7997, 1.0}, Plant {7900, 1.0}});
  const auto tiePower = planted(20000, {Plant {7997, 2.0}, Plant {8000, 1.0}});
  // The underflow-band ties: at an amplitude of 1e-150 the recurrence's
  // squares land near the denormal floor, and two bins' powers round to one
  // value, so the sort's tie branches stand under the coverage build. One
  // shape plants the adjacent bins 100 and 101; the other plants the
  // period-collision triple 7997, 8000, and 7900.
  const auto tieUnderflowAdjacent =
      planted(20000, {Plant {100, 1e-150}, Plant {101, 1e-150}});
  const auto tieUnderflowCollision = planted(
      20000,
      {Plant {7997, 1e-150}, Plant {8000, 1e-150}, Plant {7900, 1e-150}});
  inputs.insert(inputs.end(),
                {tieEqualPeriod,
                 tieEqualPower,
                 tiePower,
                 tieUnderflowAdjacent,
                 tieUnderflowCollision});
  for (const std::vector<double>& samples : inputs) {
    const auto answer = dftPeriodsOnce(samples, kStepNs);
    const auto reference = referenceTwoPassOrder(answer.periods);
    for (std::size_t rank = 0; rank < reference.size(); ++rank) {
      check(answer.periods[rank].periodNs == reference[rank].periodNs
                && exactSame(answer.periods[rank].powerRatio,
                             reference[rank].powerRatio),
            "the one sort and the two stable passes answer one order");
    }
  }
  // The crafted shapes stand, and the two near-equal-power rows keep their
  // place at the head whatever rounding decides between them: one period
  // for two rows, two periods on equal power, and the louder row first on
  // the shared period.
  const auto equal = dftPeriodsOnce(tieEqualPeriod, kStepNs);
  check(equal.periods.size() >= 2
            && equal.periods[0].periodNs == equal.periods[1].periodNs
            && equal.periods[0].periodNs == binPeriodNs(20000, 7997)
            && sameValue(equal.periods[0].powerRatio,
                         equal.periods[1].powerRatio),
        "the crafted equal-period tie stands two rows of one period");
  const auto power = dftPeriodsOnce(tieEqualPower, kStepNs);
  check(power.periods.size() >= 2
            && ((power.periods[0].periodNs == binPeriodNs(20000, 7997)
                 && power.periods[1].periodNs == binPeriodNs(20000, 7900))
                || (power.periods[0].periodNs == binPeriodNs(20000, 7900)
                    && power.periods[1].periodNs == binPeriodNs(20000, 7997)))
            && power.periods[0].periodNs != power.periods[1].periodNs
            && sameValue(power.periods[0].powerRatio,
                         power.periods[1].powerRatio),
        "the crafted equal-power tie stands two rows on two periods");
  const auto mixed = dftPeriodsOnce(tiePower, kStepNs);
  check(mixed.periods.size() >= 2
            && mixed.periods[0].periodNs == mixed.periods[1].periodNs
            && mixed.periods[0].powerRatio > mixed.periods[1].powerRatio,
        "the crafted mixed tie ranks the louder row first on one period");
  // The underflow-band ties: the two crafted shapes stand the sort's tie
  // branches up under the coverage build, where the denormal-band squares
  // round two bins' powers to one value. The answer keeps power descending
  // on every build and stands row for row across two calls; where two
  // adjacent rows carry one power exactly, the shorter period stands first;
  // where power and period both stand equal the rows are indistinguishable
  // in the answer, and the reference pass over the inputs fixes the
  // position order the stable sorts keep.
  const std::vector<std::vector<double>> underflow = {tieUnderflowAdjacent,
                                                      tieUnderflowCollision};
  for (const std::vector<double>& shape : underflow) {
    const auto answer = dftPeriodsOnce(shape, kStepNs);
    const auto again = sg::detail::dftPeriods(shape, kStepNs);
    check(answer.periods.size() == again.periods.size(),
          "the second call answers the same row count (FR-018)");
    for (std::size_t rank = 0; rank < answer.periods.size(); ++rank) {
      check(answer.periods[rank].periodNs == again.periods[rank].periodNs
                && exactSame(answer.periods[rank].powerRatio,
                             again.periods[rank].powerRatio),
            "the second answer stands row for row like the first (FR-018)");
    }
    for (std::size_t rank = 0; rank + 1 < answer.periods.size(); ++rank) {
      check(answer.periods[rank].powerRatio
                >= answer.periods[rank + 1].powerRatio,
            "the underflow tie answers power descending (FR-018)");
      if (exactSame(answer.periods[rank].powerRatio,
                    answer.periods[rank + 1].powerRatio))
      {
        check(
            answer.periods[rank].periodNs <= answer.periods[rank + 1].periodNs,
            "one power answers the shorter period first (FR-018)");
      }
    }
  }
  // The collision pair: bins 7997 and 8000 of a 20,000-point span name one
  // period, and the two rows stand adjacent on that period with one ratio
  // inside the house tolerance.
  const auto collision = dftPeriodsOnce(tieUnderflowCollision, kStepNs);
  check(collision.periods.size() >= 2
            && collision.periods[0].periodNs == collision.periods[1].periodNs
            && collision.periods[0].periodNs == binPeriodNs(20000, 7997)
            && sameValue(collision.periods[0].powerRatio,
                         collision.periods[1].powerRatio),
        "the underflow collision pair stands two rows of one period");
  // The composite key answers the tie space directly: hand-built rows stand
  // up power descending, period ascending on one power, and position
  // ascending on one power and period, on every build.
  const std::vector<std::tuple<double, std::uint64_t>> tieRows = {
      {2.0, 3000}, {5.0, 2500}, {2.0, 2500}, {1.0, 999}, {5.0, 2500}};
  std::vector<std::size_t> tieOrder(tieRows.size());
  for (std::size_t position = 0; position < tieRows.size(); ++position) {
    tieOrder[position] = position;
  }
  std::ranges::sort(
      tieOrder,
      [&](std::size_t left, std::size_t right)
      {
        return sg::detail::spectrumCompositeKey(
                   std::get<0>(tieRows[left]), std::get<1>(tieRows[left]), left)
            < sg::detail::spectrumCompositeKey(std::get<0>(tieRows[right]),
                                               std::get<1>(tieRows[right]),
                                               right);
      });
  check((tieOrder == std::vector<std::size_t> {1, 4, 2, 0, 3}),
        "the composite key answers power descending, the shorter period "
        "first on one power, and the earlier position first on one power "
        "and period (FR-018)");
}

// ---------------------------------------------------------------------------
// The resample path of FR-017 and R-12: the FWQ unit times at the median
// unit time, one sample per whole step of cumulative unit time, each bin
// holding the mean unit time inside it and an empty bin taking the previous
// sample.
// ---------------------------------------------------------------------------

// The nearest-rank 50.0 point of a scripted series, the figure an FWQ run
// takes as the resample step (FR-017, R-5).
auto medianOf(const std::vector<std::uint64_t>& unitTimes) -> std::uint64_t
{
  std::vector<std::uint64_t> sorted = unitTimes;
  std::ranges::sort(sorted);
  return sorted[(sorted.size() - 1) / 2];
}

// FR-017: each bin of one step of cumulative unit time holds the mean unit
// time inside it. A unit time that ends at the bin boundary closes the bin,
// and one that ends inside leaves the bin open.
auto theResampleAveragesEachBin() -> void
{
  const std::vector<std::uint64_t> unitTimes {400, 600, 800, 200, 1000};
  const auto samples = sg::detail::resampleUnitTimes(
      unitTimes, kStepNs, sg::detail::kSpectrumCap);

  check(samples.size() == 3,
        "the resample answers one sample per whole step (FR-017)");
  if (samples.size() == 3) {
    check(sameValue(samples[0], 500.0),
          "the first bin holds the mean of its two unit times (FR-017)");
    check(sameValue(samples[1], 500.0),
          "the second bin holds the mean of its two unit times (FR-017)");
    check(sameValue(samples[2], 1000.0),
          "a unit time that ends at the boundary closes its own bin (FR-017)");
  }
}

// FR-017: a unit time that spans a bin leaves that bin empty, and the empty
// bin takes the previous sample.
auto anEmptyBinTakesThePreviousSample() -> void
{
  const std::vector<std::uint64_t> unitTimes {1000, 2500, 500};
  const auto samples = sg::detail::resampleUnitTimes(
      unitTimes, kStepNs, sg::detail::kSpectrumCap);

  check(samples.size() == 4,
        "the resample answers one sample per whole step (FR-017)");
  if (samples.size() == 4) {
    check(sameValue(samples[0], 1000.0),
          "a filled bin holds its own mean (FR-017)");
    check(sameValue(samples[1], 1000.0),
          "the bin the long unit time leaves empty takes the previous sample "
          "(FR-017)");
    check(sameValue(samples[2], 1000.0),
          "the next empty bin takes the same sample (FR-017)");
    check(
        sameValue(samples[3], 1500.0),
        "the bin the long unit time closes holds the mean of the two (FR-017)");
  }
}

// FR-017: the trailing open bin takes the mean of the unit times that stand
// inside it, and the bins past it take that sample in turn.
auto theTrailingOpenBinTakesItsOwnMean() -> void
{
  const std::vector<std::uint64_t> unitTimes {1000, 1500};
  const auto samples = sg::detail::resampleUnitTimes(
      unitTimes, kStepNs, sg::detail::kSpectrumCap);

  check(samples.size() == 2,
        "the resample answers one sample per whole step (FR-017)");
  if (samples.size() == 2) {
    check(sameValue(samples[0], 1000.0),
          "the closed bin keeps its own mean (FR-017)");
    check(sameValue(samples[1], 1500.0),
          "the trailing open bin takes the mean of the unit time inside it "
          "(FR-017)");
  }

  const auto wide =
      sg::detail::resampleUnitTimes(std::vector<std::uint64_t> {1000, 2500},
                                    kStepNs,
                                    sg::detail::kSpectrumCap);
  check(wide.size() == 3,
        "the resample answers one sample per whole step (FR-017)");
  if (wide.size() == 3) {
    check(sameValue(wide[1], 2500.0) && sameValue(wide[2], 2500.0),
          "the bins past the trailing open bin take that sample (FR-017)");
  }
}

// FR-017: the step stands at the median unit time of the kept series, and
// the cap bounds the count the resample answers.
auto theResampleStepStandsAtTheMedian() -> void
{
  const std::vector<std::uint64_t> unitTimes {1000, 1000, 1000, 1000, 5000};
  const std::uint64_t step = medianOf(unitTimes);
  check(step == 1000, "the median unit time of the series reads 1 us (FR-017)");

  const auto samples =
      sg::detail::resampleUnitTimes(unitTimes, step, sg::detail::kSpectrumCap);
  check(samples.size() == 9,
        "the median step counts nine whole steps of cumulative unit time "
        "(FR-017)");
  if (samples.size() == 9) {
    check(sameValue(samples.front(), 1000.0),
          "the head bin holds its own unit time (FR-017)");
    check(sameValue(samples.back(), 5000.0),
          "the bin the long unit time closes holds it (FR-017)");
  }

  const auto capped = sg::detail::resampleUnitTimes(unitTimes, step, 4);
  check(capped.size() == 4, "the cap bounds the count (FR-017)");
}

}  // namespace

// One case name covers the checks of its scenarios, so the helper runs them
// all and prints one BEGIN and one verdict for the case.
template<typename... Bodies>
auto runSpectrum(const char* token, Bodies... bodies) -> void
{
  const int before = sg::test::failures;
  std::printf("RDCT-CASE %s BEGIN\n", token);
  (bodies(), ...);
  std::printf("RDCT-CASE %s %s\n",
              token,
              sg::test::failures == before ? "PASS" : "FAIL");
  std::fflush(stdout);
}

auto main() -> int
{
  runSpectrum("harness_spectrum_test::spectrum.transform",
              &aPureToneNamesItsPeriod,
              &theTransformAllocatesOneSpanBeforeItsLoop);
  runSpectrum("harness_spectrum_test::spectrum.periods",
              &twoTonesRankStrongestFirst,
              &aConstantSeriesAnswersAnEmptyList,
              &aNonzeroConstantAnswersAnEmptyList,
              &oneSampleAnswersAnEmptyList,
              &theCapReadsEveryPoint,
              &aLongerSeriesDisclosesTheSkippedCount,
              &sixTonesKeepFiveEntries,
              &theOneSortAnswersTheTwoStablePassesOrder);
  runSpectrum("harness_spectrum_test::spectrum.median_domain",
              &theMedianStandsOverBinsOneToHalf,
              &aBinBelowTheThresholdStandsDropped);
  runSpectrum("harness_spectrum_test::spectrum.resample",
              &theResampleAveragesEachBin,
              &anEmptyBinTakesThePreviousSample,
              &theTrailingOpenBinTakesItsOwnMean,
              &theResampleStepStandsAtTheMedian);
  std::printf(sg::test::failures == 0 ? "ok\n" : "%d checks failed\n",
              sg::test::failures);
  return sg::test::failures == 0 ? 0 : 1;
}
