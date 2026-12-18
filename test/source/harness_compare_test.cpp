// ============================================================================
// T008: the comparison rule grammar of specs/026, over the nine rows of
// the fault table of specs/026-regression-gate/contracts/rule-parse.md
// (FR-004, FR-005, FR-012, FR-015, FR-016, FR-018, FR-019, FR-020,
// FR-021, FR-022, FR-023, FR-024, D-06, D-07, D-08, spec D-15, spec D-21).
//
// One case per fault row: the parse call answers an error, and that error
// text names the field that faulted and the text the call read. Two cases
// cover the accepted forms and answer the fields the text spelled. The
// field words the fault lines must carry are the contract's own:
// "threshold", "aggregate", "direction", "filter".
//
// T009 implements parseCompareRule. The grammar cases read no file; the
// fixture directory the registered command passes serves the
// fixture-driven cases T014 adds to this file. Frameworkless
// check()/fail() convention.
//
// T012: the value resolution and the row selection of
// specs/026-regression-gate/data-model.md E-08 over `ReportData` values
// built in code (FR-011, FR-013, FR-014, FR-015, FR-016, FR-017, FR-032,
// FR-036, FR-038, D-09, D-10, spec D-18, spec D-20). The two internal
// helpers these cases call stand in `source/harness/compare.cpp`; they
// are declared here because the public call that will use them lands at
// T018 and `detail/compare.hpp` carries only the mode-level calls.
//
// T014: the threshold arithmetic and the verdict words of E-09 over a
// matched pair of values: the delta as `c - b` for `LOWER_IS_BETTER` and
// `b - c` for `HIGHER_IS_BETTER`, the relative test over `|b|`, the
// absolute test in the stored unit, "With both thresholds the row
// regresses when both are exceeded", `delta` below zero answering
// `IMPROVED` and zero answering `OK`, and a zero baseline magnitude under
// a relative threshold answering one fault text beside the empty percent
// of D-18 (FR-025, FR-026, FR-027, FR-028, FR-029, FR-030, FR-031,
// spec D-4, D-18, spec D-22). The rule values these cases read come from
// the parse, so the grammar and the arithmetic meet here.
//
// T017: the matching, the validation walk and the version pairing of
// `contracts/compare-call.md` over two `ReportData` values built in code:
// matching by the full instance name ignoring the order the documents hold
// their benchmarks in, the `ADDED` and `REMOVED` entries with no values,
// the `SKIPPED` entry of a result with no readable row, every row of the
// fault table in the order the walk reaches it with the first fault
// stopping the call, and the empty pair answering an empty entry list
// (FR-002, FR-008, FR-009, FR-010, FR-011, FR-035, FR-036, FR-037,
// FR-038, FR-039, FR-040, FR-051, SC-013, D-13, D-19, spec D-20).
//
// T026: the value-kind matrix of specs/026-regression-gate/data-model.md
// E-08 over `ReportData` values built in code. Each name of the value space
// answers its own comparison under each aggregate it accepts, in both
// directions and with each threshold form, over the two row shapes the
// reader answers: the single measured row, where every aggregate answers
// that row's value, and the repeated run, where each aggregate reads the
// record the report carries for its own value. The cells that read a
// counter record and a metric record stand red until T031 lands (SC-003,
// FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-019, FR-025, FR-026,
// FR-027, FR-028, FR-029, FR-030, FR-032, FR-036, D-09, D-10, D-18,
// spec D-18, spec D-21, spec D-22).
//
// T043: the library surface of specs/026. A caller that links the harness
// archive builds two `ReportData` values and its rules in code, calls the
// public `compareReports`, and reads the entry list and the one verdict. The
// cases open no document and build no command line: the entries stand in the
// baseline's run order with the added names after them in the contender's
// order, each carrying both values, the change and the state word, and the
// rule a library caller hands over is the value `parseCompareRule` answers
// with its six fields, or one error naming the fault (SC-007, FR-001,
// FR-002, FR-004, FR-005, FR-033, FR-034, spec D-5).
//
// T038: the noise guard of D-11 over `ReportData` values built in code: the
// warning either document carries, `coefficientOfVariation` held against the
// relative threshold, `sampleStdDev` held against the absolute threshold in
// the stored unit of the value, and a metric `runningRatio` below one, each
// read from either report, beside the value that carries no statistics record
// and stands guarded through the carried warning alone. Each case plants one
// condition in a pair whose two values stand equal, so the reason names the
// condition that fired (SC-006, FR-041, FR-042, FR-043, FR-046, spec D-19).
// ============================================================================

// P2 diagnostic suppression, written justification (constitution I, VIII):
// GCC 16 reports `-Wmaybe-uninitialized` inside libstdc++'s own
// `std::regex` NFA builder (`std_function.h:395` and `:252`, reached from
// `regex_automaton.h`) under `-fsanitize=address` at -O2, the ci-sanitize
// configuration. The reported objects are libstdc++'s, the diagnostic
// names no local variable, and the same translation unit compiles clean
// at -Og, at -O3, under `-fsanitize=thread`, and under
// `-fsanitize=undefined` alone. The file-scope form is required because
// GCC attributes the diagnostic to the system header location, and the
// call site never receives it. The counters library carries the same
// suppression for the same diagnostic over its one `std::regex` use
// (source/counters/linux_pmu/table_parse.cpp, specs/007-counters-and-
// timers); the gate stays on for every other diagnostic and for every
// other translation unit.
#if defined(__GNUC__) && !defined(__clang__)
#  pragma GCC diagnostic ignored "-Wmaybe-uninitialized"
#endif

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <expected>
#include <initializer_list>
#include <optional>
#include <regex>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include <unistd.h>

#include "detail/json_fixture.hpp"
#include "detail/pass_plan.hpp"
#include "detail/rdct_case.hpp"
#include "speedgun-ng/benchmark.hpp"

using sg::test::check;
using sg::test::fail;
using sg::test::sameValue;

// The row selection and the value resolution of E-08, D-09 and D-10,
// defined in `source/harness/compare.cpp` by T013. They are internal to
// the harness archive, so they are declared here, outside
// `detail/compare.hpp`, which carries only the mode-level calls until the
// public comparison call lands at T018.
namespace sg::detail
{
[[nodiscard]] auto selectCompareRow(const sg::BenchmarkResult& result)
    -> const sg::ResultRow*;

[[nodiscard]] auto resolveCompareValue(const sg::BenchmarkResult& result,
                                       const sg::CompareRule& rule)
    -> std::optional<double>;

// The threshold arithmetic and the verdict words of E-09 for one matched
// pair of values, defined in `source/harness/compare.cpp` by T015.
[[nodiscard]] auto compareValues(const sg::CompareRule& rule,
                                 std::string_view name,
                                 double baseline,
                                 double contender)
    -> std::expected<sg::CompareEntry, std::string>;

// The matching, the validation walk and the version pairing of
// `contracts/compare-call.md`, defined in `source/harness/compare.cpp` by
// T017. The public `compareReports` that will wrap it lands at T018.
[[nodiscard]] auto compareReportValues(
    const sg::ReportData& baseline,
    const sg::ReportData& contender,
    const std::vector<sg::CompareRule>& rules,
    bool strict) -> std::expected<sg::CompareResult, std::string>;

// The noise guard of FR-042 to FR-046, the node the comparison calls for
// every comparable slot, defined in `source/harness/compare.cpp` by T016.
[[nodiscard]] auto noiseGuard(const sg::CompareRule& rule,
                              const sg::BenchmarkResult& baseline,
                              const sg::BenchmarkResult& contender,
                              const sg::NoiseWarning* baselineWarning,
                              const sg::NoiseWarning* contenderWarning)
    -> std::optional<std::string>;

// The batch filter of the compare mode (D-12, FR-050), defined in
// `source/harness/compare.cpp` by T022: the four position-indexed lists
// of a loaded value move together.
auto applyBatchFilter(sg::ReportData& report,
                      const std::regex& pattern) -> void;

// The table of FR-053 to FR-056, the node the compare mode calls; its
// declaration stands in `detail/compare.hpp`.
auto printCompareTable(const sg::CompareResult& result,
                       const sg::ReportData& baseline,
                       const sg::ReportData& contender,
                       const std::string& baselinePath,
                       const std::string& contenderPath) -> void;
}  // namespace sg::detail

namespace
{

// FR-005 and the contract postcondition: the fault line names the field
// of the fault and the text read.
auto faultNames(const std::string& error,
                std::string_view text,
                std::string_view field) -> bool
{
  return error.find(field) != std::string::npos
      && error.find(text) != std::string::npos;
}

// One row of the fault table: the parse must answer an error, a value
// stays absent, and that error must name `field` and the text read.
auto faulted(const char* text, const char* field, const char* what) -> void
{
  const auto parsed = sg::parseCompareRule(text);
  if (parsed) {
    fail(what);
    return;
  }
  check(faultNames(parsed.error(), text, field), what);
}

// The fault texts `specs/042-topdown/contracts/topdown-rule.md` states word
// for word. `faulted` reads the field word and the rule text, and both stand in
// the fault of a name outside the value space too, so these rows read the whole
// line.
auto faultTextIs(const char* text, const char* want, const char* what) -> void
{
  const auto parsed = sg::parseCompareRule(text);
  if (parsed) {
    fail(what);
    return;
  }
  if (parsed.error() != want) {
    std::printf(
        "  answered: %s\n  expected: %s\n", parsed.error().c_str(), want);
  }
  check(parsed.error() == want, what);
}

// FR-022, FR-023: a bare number is neither the percent form nor the
// `abs=` form, so the threshold field faults.
auto bareNumberFaultsTheThreshold() -> void
{
  faulted("time:lower:5",
          "threshold",
          "a bare number faults the threshold field (FR-022, FR-023)");
}

// FR-016: only the four aggregate words stand, so the aggregate faults.
auto unknownAggregateFaults() -> void
{
  faulted("time@mode:lower:5%",
          "aggregate",
          "an unknown aggregate word faults the aggregate (FR-016)");
}

// FR-018, spec D-21: a percentile cell holds one value and takes no
// aggregate, so a written suffix faults.
auto writtenSuffixOnAPointFaults() -> void
{
  {
    sg::test::RdctCase cComparePercentileNoAggregate(
        "harness_compare_test",
        "compare.percentile_no_aggregate",
        sg::test::failures);
    faulted("p99@median:lower:10%",
            "aggregate",
            "a written aggregate suffix on a percentile cell faults (FR-018)");
  }
}

// FR-018, spec D-21: the same for a custom statistic.
auto writtenSuffixOnAStatisticFaults() -> void
{
  faulted("stat:peak@mean:lower:5%",
          "aggregate",
          "a written aggregate suffix on a statistic faults (FR-018)");
}

// FR-012: the direction word is required and only two stand.
auto unknownDirectionFaults() -> void
{
  faulted("time:faster:5%",
          "direction",
          "an unknown direction word faults the direction (FR-012)");
}

// D-07: the threshold field carries the percent first, then the `abs=`
// marker, so the reversed order faults the threshold.
auto reversedThresholdOrderFaults() -> void
{
  faulted("time@median:lower:abs=12.5,5%",
          "threshold",
          "the abs= marker before the percent faults the threshold (D-07)");
}

// FR-024: a rule filter is a std::regex over the full instance name, so an
// invalid pattern is a rule fault naming the filter.
auto invalidFilterRegexFaults() -> void
{
  {
    sg::test::RdctCase cCompareFilterRegex(
        "harness_compare_test", "compare.filter_regex", sg::test::failures);
    faulted("time@median:lower:5%:(",
            "filter",
            "an invalid filter regex faults the filter field (FR-024)");
  }
}

// FR-022, FR-023, D-07: the accepted order of the two threshold forms,
// with every field of the value answering the text.
auto percentThenAbsoluteIsAccepted() -> void
{
  constexpr std::string_view kText = "time@median:lower:5%,abs=12.5";
  const auto parsed = sg::parseCompareRule(kText);
  if (!parsed) {
    fail("the percent then the abs= marker parses (FR-022, FR-023, D-07)");
    return;
  }
  check(parsed->text == kText, "the rule keeps the text the call read (D-08)");
  check(parsed->valueName == "time", "the value name is time (FR-013)");
  check(parsed->aggregate == sg::Aggregate::MEDIAN,
        "the written suffix answers MEDIAN (FR-016)");
  check(parsed->direction == sg::Direction::LOWER_IS_BETTER,
        "the direction word answers LOWER_IS_BETTER (FR-012)");
  check(
      parsed->relativeThreshold && sameValue(*parsed->relativeThreshold, 0.05),
      "the percent answers the fraction 0.05 (FR-022)");
  check(
      parsed->absoluteThreshold && sameValue(*parsed->absoluteThreshold, 12.5),
      "the abs= marker answers 12.5 in the stored unit (FR-023, spec D-22)");
  check(parsed->filter.empty(), "the rule wrote no filter (FR-024)");
}

// FR-020, D-06, spec D-15: the escaped colon stands inside the label, and
// the value name carries the prefix plus the unescaped label.
auto escapedColonInLabelIsAccepted() -> void
{
  constexpr std::string_view kText = "counter:cache\\:misses@mean:higher:2%";
  const auto parsed = sg::parseCompareRule(kText);
  if (!parsed) {
    fail("the escaped colon inside a counter label parses (FR-020, D-06)");
    return;
  }
  check(parsed->text == kText, "the rule keeps the text the call read (D-08)");
  {
    sg::test::RdctCase cComparePrefixedLabel(
        "harness_compare_test", "compare.prefixed_label", sg::test::failures);
    check(parsed->valueName == "counter:cache:misses",
        "the value name is the prefix plus the unescaped label (FR-015, "
        "FR-020, E-01)");
  }
}

// FR-020, D-15: the comma, the at sign and the backslash each stand inside
// a label behind a backslash, and the value name carries the prefix plus the
// unescaped label. The colon case stands above; these three close the set.
auto escapedCommaAtSignAndBackslashInLabelAreAccepted() -> void
{
  sg::test::RdctCase cCompareEscapedLabel(
      "harness_compare_test", "compare.escaped_label", sg::test::failures);

  constexpr std::string_view kCommaText = "metric:read\\,write@max:higher:1%";
  const auto comma = sg::parseCompareRule(kCommaText);
  if (!comma) {
    fail("the escaped comma inside a metric label parses (FR-020, D-15)");
    return;
  }
  check(comma->text == kCommaText,
        "the rule keeps the text the call read (D-08)");
  check(comma->valueName == "metric:read,write",
        "the value name is the prefix plus the unescaped label (FR-015, "
        "FR-020, E-01)");
  check(comma->aggregate == sg::Aggregate::MAX,
        "the written suffix answers MAX (FR-016)");
  check(comma->direction == sg::Direction::HIGHER_IS_BETTER,
        "the direction word answers HIGHER_IS_BETTER (FR-012)");

  constexpr std::string_view kAtText = "stat:cache\\@hit:lower:3%";
  const auto at = sg::parseCompareRule(kAtText);
  if (!at) {
    fail("the escaped at sign inside a statistic label parses (FR-020, D-15)");
    return;
  }
  check(at->text == kAtText, "the rule keeps the text the call read (D-08)");
  check(at->valueName == "stat:cache@hit",
        "the value name is the prefix plus the unescaped label (FR-015, "
        "FR-020, E-01)");
  check(!at->aggregate,
        "a statistic name carries one value and writes no aggregate "
        "(FR-018, spec D-21)");

  constexpr std::string_view kSlashText = "counter:a\\\\b@median:lower:2%";
  const auto slash = sg::parseCompareRule(kSlashText);
  if (!slash) {
    fail("the escaped backslash inside a counter label parses (FR-020, D-15)");
    return;
  }
  check(slash->text == kSlashText,
        "the rule keeps the text the call read (D-08)");
  check(slash->valueName == "counter:a\\b",
        "the value name is the prefix plus the unescaped label (FR-015, "
        "FR-020, E-01)");
}

// The value names of the resolution cases carry the aggregate their `@`
// suffix would have written; the parse writes MEDIAN for every value the
// report holds as a statistics record (FR-016, spec D-21).
constexpr std::optional<sg::Aggregate> kMedian {sg::Aggregate::MEDIAN};
constexpr std::optional<sg::Aggregate> kMean {sg::Aggregate::MEAN};
constexpr std::optional<sg::Aggregate> kMin {sg::Aggregate::MIN};
constexpr std::optional<sg::Aggregate> kMax {sg::Aggregate::MAX};

// One result built in code: these cases resolve values, so no document
// is read and no fixture is needed (FR-071 covers the fixture documents).
auto makeResult() -> sg::BenchmarkResult
{
  sg::BenchmarkResult result;
  result.name = "bm";
  result.suite = "bm";
  result.caseName = "bm";
  return result;
}

// One row of the given kind, carrying the two time columns.
auto addRow(sg::BenchmarkResult& result,
            const sg::RowKind kind,
            const double realTime,
            const double cpuTime) -> sg::ResultRow&
{
  auto& row = result.rows.emplace_back();
  row.kind = kind;
  row.timePerIterationNs = realTime;
  row.cpuTimePerIterationNs = cpuTime;
  return row;
}

// One statistics record carrying the four aggregates a rule can read; the
// two disclosure fields stay at their defaults (FR-016).
auto statsOf(const double mean,
             const double median,
             const double min,
             const double max) -> sg::Statistics
{
  return sg::Statistics {
      .samples = 2, .mean = mean, .median = median, .min = min, .max = max};
}

// The value one rule names in one result (E-08).
auto valueOf(const sg::BenchmarkResult& result,
             const char* valueName,
             const std::optional<sg::Aggregate> aggregate)
    -> std::optional<double>
{
  sg::CompareRule rule;
  rule.text = valueName;
  rule.valueName = valueName;
  rule.aggregate = aggregate;
  rule.relativeThreshold = 0.05;
  return sg::detail::resolveCompareValue(result, rule);
}

// The resolution answers one number.
auto answers(const sg::BenchmarkResult& result,
             const char* valueName,
             const std::optional<sg::Aggregate> aggregate,
             const double expected,
             const char* what) -> void
{
  const auto value = valueOf(result, valueName, aggregate);
  if (!value.has_value()) {
    fail(what);
    return;
  }
  check(sameValue(*value, expected), what);
}

// The resolution answers no value: the missing value that FR-036 and
// FR-038 turn into the fault line (FR-036, FR-038, spec D-18).
auto answersNothing(const sg::BenchmarkResult& result,
                    const char* valueName,
                    const std::optional<sg::Aggregate> aggregate,
                    const char* what) -> void
{
  check(!valueOf(result, valueName, aggregate).has_value(), what);
}

// FR-013: `time` names the column the result's primary flag selects,
// while `real_time` and `cpu_time` name their own columns whichever the
// primary is. The two time columns of each row hold different values, so
// a name that reads the other column fails.
auto timeFollowsThePrimaryFlag() -> void
{
  auto cpuPrimary = makeResult();
  cpuPrimary.primaryIsCpu = true;
  static_cast<void>(addRow(cpuPrimary, sg::RowKind::REPETITION, 1000.0, 250.0));
  answers(cpuPrimary,
          "time",
          kMedian,
          250.0,
          "time names the cpu column when the primary is cpu (FR-013)");
  {
    sg::test::RdctCase cCompareTimeNames(
        "harness_compare_test", "compare.time_names", sg::test::failures);
    answers(cpuPrimary,
            "real_time",
            kMedian,
            1000.0,
            "real_time names the real column under a cpu primary (FR-013)");
  }
  answers(cpuPrimary,
          "cpu_time",
          kMedian,
          250.0,
          "cpu_time names the cpu column under a cpu primary (FR-013)");

  auto realPrimary = makeResult();
  realPrimary.primaryIsCpu = false;
  static_cast<void>(
      addRow(realPrimary, sg::RowKind::REPETITION, 1000.0, 250.0));
  answers(realPrimary,
          "time",
          kMedian,
          1000.0,
          "time names the real column when the primary is real (FR-013)");
  answers(realPrimary,
          "real_time",
          kMedian,
          1000.0,
          "real_time names the real column under a real primary (FR-013)");
  answers(realPrimary,
          "cpu_time",
          kMedian,
          250.0,
          "cpu_time names the cpu column under a real primary (FR-013)");
}

// FR-014, D-10: `p<point>` reads the chosen row's cell of column 0 at the
// point's index in `percentilePoints`. The second column holds other
// values, so a read of the wrong column fails; a point the result does
// not report and a cell that answers nothing are missing values.
auto percentileCellReadsColumnZero() -> void
{
  auto result = makeResult();
  result.percentilePoints = {50.0, 99.0};
  auto& row = addRow(result, sg::RowKind::REPETITION, 1000.0, 250.0);
  row.percentiles = {
      {sg::PercentileValue {true, 500.0}, sg::PercentileValue {true, 990.0}},
      {sg::PercentileValue {true, 11.0}, sg::PercentileValue {true, 22.0}}};
  {
    sg::test::RdctCase cComparePercentileCell(
        "harness_compare_test", "compare.percentile_cell", sg::test::failures);
    answers(result,
            "p99",
            std::nullopt,
            990.0,
            "p99 reads the column 0 cell of the 99 point (FR-014, D-10)");
  }
  answers(result,
          "p50",
          std::nullopt,
          500.0,
          "p50 reads the column 0 cell of the 50 point (FR-014, D-10)");
  answersNothing(
      result,
      "p90",
      std::nullopt,
      "a point the result does not report answers no value " "(FR-038)");

  auto gap = makeResult();
  gap.percentilePoints = {99.0};
  auto& gapRow = addRow(gap, sg::RowKind::REPETITION, 1000.0, 250.0);
  gapRow.percentiles = {{sg::PercentileValue {false, 0.0}}};
  answersNothing(
      gap,
      "p99",
      std::nullopt,
      "a percentile cell that answers nothing is a missing value " "(FR-014)");
}

// FR-016, FR-032, D-09: when an aggregate row stands it is the row the
// comparison reads, and the aggregate comes from the statistics record
// that row carries. The row's own columns hold other values, so a read of
// the record, the row's statistics, answers where the row itself fails.
auto aggregateRowIsReadWhenOneStands() -> void
{
  auto result = makeResult();
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1000.0, 250.0));
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1200.0, 300.0));
  auto& aggregate = addRow(result, sg::RowKind::AGGREGATE, 777.0, 888.0);
  aggregate.timeStats = statsOf(300.0, 250.0, 100.0, 900.0);
  const auto* const row = sg::detail::selectCompareRow(result);
  check(row != nullptr && row->kind == sg::RowKind::AGGREGATE,
        "the aggregate row is the row the comparison reads when one stands "
        "(FR-032, D-09)");
  answers(result,
          "time",
          kMedian,
          250.0,
          "the default aggregate reads the median of the record (FR-016)");
  answers(result,
          "time",
          kMean,
          300.0,
          "the mean aggregate reads the mean of the record (FR-016)");
  answers(result,
          "time",
          kMin,
          100.0,
          "the min aggregate reads the min of the record (FR-016)");
  answers(result,
          "time",
          kMax,
          900.0,
          "the max aggregate reads the max of the record (FR-016)");
}

// FR-032, D-09: with no aggregate row, the single measured row is the row
// the comparison reads.
auto singleMeasuredRowStandsWhenNoneStands() -> void
{
  auto result = makeResult();
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1000.0, 250.0));
  const auto* const row = sg::detail::selectCompareRow(result);
  check(row != nullptr && row->kind == sg::RowKind::REPETITION,
        "the single measured row is the row the comparison reads (FR-032, "
        "D-09)");
  answers(result, "time", kMedian, 250.0,
          "the single row answers the median aggregate with its value "
          "(FR-017, FR-032)");
}

// FR-017, spec D-18: a run with one row and no statistics record answers
// every aggregate with that row's value. The row carries a record of
// other numbers, so a read of the record instead fails.
auto singleRowAnswersEveryAggregateWithItsValue() -> void
{
  auto result = makeResult();
  auto& row = addRow(result, sg::RowKind::REPETITION, 1000.0, 250.0);
  row.timeStats = statsOf(999.0, 888.0, 666.0, 777.0);
  {
    sg::test::RdctCase cCompareSingleRowAggregate(
        "harness_compare_test",
        "compare.single_row_aggregate",
        sg::test::failures);
    answers(result, "time", kMedian, 250.0,
          "a single row answers the median aggregate with its own value "
          "(FR-017)");
  }
  answers(
      result,
      "time",
      kMean,
      250.0,
      "a single row answers the mean aggregate with its own value " "(FR-017)");
  answers(
      result,
      "time",
      kMin,
      250.0,
      "a single row answers the min aggregate with its own value " "(FR-017)");
  answers(
      result,
      "time",
      kMax,
      250.0,
      "a single row answers the max aggregate with its own value " "(FR-017)");
}

// spec D-18, FR-036: the report holds a statistics record for the primary
// time column only, so an aggregate named on the other time column of a
// repeated run is a missing value while the primary column reads its
// record.
auto aggregateOnAColumnWithNoRecordIsMissing() -> void
{
  auto result = makeResult();
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1000.0, 250.0));
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1200.0, 300.0));
  auto& aggregate = addRow(result, sg::RowKind::AGGREGATE, 777.0, 888.0);
  aggregate.timeStats = statsOf(300.0, 250.0, 100.0, 900.0);
  answers(
      result,
      "cpu_time",
      kMean,
      300.0,
      "cpu_time names the record of the primary column (FR-016, spec D-18)");
  answersNothing(result, "real_time", kMean,
                 "real_time with an aggregate over a repeated run whose "
                 "primary is cpu is a missing value (spec D-18, FR-036)");
  answersNothing(result, "real_time", kMedian,
                 "the default aggregate on the column with no record is a "
                 "missing value (FR-016, spec D-18)");
}

// FR-015, E-08: a counter column reads `counters` at the label's index in
// `counterLabels` and its record in `counterStats`; a metric column reads
// `metrics` at the index in `metricLabels` and its record in the row's
// `metricStats`; a custom statistic reads `statisticValues` and carries no
// record. The counter label holds a colon, the form the rule text escapes.
auto labelledColumnsReadTheirOwnRecords() -> void
{
  auto result = makeResult();
  result.counterLabels = {"cache:misses"};
  result.counterStats = {statsOf(40.0, 41.0, 30.0, 50.0)};
  result.metricLabels = {"work"};
  result.statisticValues = {
      sg::StatisticValue {"peak", sg::StatUnit::TIME, 33.0}};
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1000.0, 250.0));
  auto& aggregate = addRow(result, sg::RowKind::AGGREGATE, 777.0, 888.0);
  aggregate.counters = {7.0};
  aggregate.metrics = {sg::MetricValue {.value = 12.0, .pass = {}}};
  aggregate.metricStats = {statsOf(15.0, 16.0, 10.0, 20.0)};
  answers(result, "counter:cache:misses", kMean, 40.0,
          "a counter label with an aggregate reads the counter's record "
          "(FR-015, FR-016, E-08)");
  answers(result,
          "counter:cache:misses",
          std::nullopt,
          7.0,
          "a counter label reads the row's column (FR-015, E-08)");
  answers(result, "metric:work", kMean, 15.0,
          "a metric label with an aggregate reads the metric's record "
          "(FR-015, FR-016, E-08)");
  answers(result,
          "metric:work",
          std::nullopt,
          12.0,
          "a metric label reads the row's value (FR-015, E-08)");
  answers(result,
          "stat:peak",
          std::nullopt,
          33.0,
          "a statistic name reads the statistic's value (FR-015, E-08)");
  answersNothing(
      result,
      "stat:absent",
      std::nullopt,
      "a statistic name the result does not carry answers no value " "(FR-"
                                                                     "036)");
  answersNothing(
      result,
      "counter:absent",
      std::nullopt,
      "a counter label the result does not carry answers no value " "(FR-036)");
}

// FR-011, spec D-20: a result whose rows hold no row a rule can read - a
// complexity fit entry, a non-measured outcome, a result with no row -
// answers no value, which is the entry the caller marks SKIPPED.
auto noReadableRowAnswersNothing() -> void
{
  auto fit = makeResult();
  auto& bigO = addRow(fit, sg::RowKind::BIG_O, 0.0, 0.0);
  bigO.fit.quantity = "time";
  bigO.fit.coefficient = 12.0;
  static_cast<void>(addRow(fit, sg::RowKind::RMS, 0.0, 0.0));
  check(sg::detail::selectCompareRow(fit) == nullptr,
        "a complexity fit result holds no readable row (FR-011, spec D-20)");
  answersNothing(
      fit,
      "time",
      kMedian,
      "a complexity fit result answers no value (FR-011, spec D-20)");

  auto skipped = makeResult();
  skipped.outcome = sg::RunOutcome::SKIPPED;
  skipped.reason = "the run was interrupted";
  static_cast<void>(addRow(skipped, sg::RowKind::REPETITION, 1000.0, 250.0));
  check(sg::detail::selectCompareRow(skipped) == nullptr,
        "a non-measured outcome holds no readable row (FR-011)");

  auto empty = makeResult();
  check(sg::detail::selectCompareRow(empty) == nullptr,
        "a result with no row holds no readable row (FR-011, spec D-20)");

  auto pair = makeResult();
  static_cast<void>(addRow(pair, sg::RowKind::REPETITION, 1000.0, 250.0));
  static_cast<void>(addRow(pair, sg::RowKind::REPETITION, 1200.0, 300.0));
  {
    sg::test::RdctCase cCompareAggregateRow(
        "harness_compare_test", "compare.aggregate_row", sg::test::failures);
    check(sg::detail::selectCompareRow(pair) == nullptr,
        "two measured rows with no aggregate row hold no single readable row "
        "(FR-032, D-09)");
  }
}

// One rule of the grammar, the form the gate reads and the arithmetic
// consumes (FR-022, FR-023, spec D-22).
auto ruleOf(const char* text) -> sg::CompareRule
{
  const auto parsed = sg::parseCompareRule(text);
  if (!parsed) {
    fail("the rule text of the threshold case parses");
    return {};
  }
  return *parsed;
}

// The entry one rule answers for one matched pair, or the fault text
// (E-09).
auto verdictOf(const sg::CompareRule& rule,
               const double baseline,
               const double contender)
    -> std::expected<sg::CompareEntry, std::string>
{
  return sg::detail::compareValues(rule, "bm", baseline, contender);
}

// One matched pair answers one state word and the two change numbers; an
// absent number is the `null` the document writes and the `n/a` the table
// prints (E-02, E-09, D-18).
auto pairAnswers(const char* ruleText,
                 const double baseline,
                 const double contender,
                 const sg::CompareState state,
                 const std::optional<double> percent,
                 const std::optional<double> absolute,
                 const char* what) -> void
{
  const auto entry = verdictOf(ruleOf(ruleText), baseline, contender);
  if (!entry) {
    fail(what);
    return;
  }
  check(entry->state == state, what);
  check(entry->changePercent.has_value() == percent.has_value()
            && (!percent.has_value()
                || sameValue(*entry->changePercent, *percent)),
        what);
  check(entry->changeAbsolute.has_value() == absolute.has_value()
            && (!absolute.has_value()
                || sameValue(*entry->changeAbsolute, *absolute)),
        what);
}

// FR-025, spec D-4: the delta runs forward for a lower-is-better value and
// backward for a higher-is-better one, so the sign of the change and the
// state word agree (E-02).
auto deltaRunsForwardForLowerAndBackwardForHigher() -> void
{
  {
    sg::test::RdctCase cCompareDeltaDirection(
        "harness_compare_test", "compare.delta_direction", sg::test::failures);
    pairAnswers("time@median:lower:5%",
                100.0,
                150.0,
                sg::CompareState::REGRESSED,
                50.0,
                50.0,
                "a lower-is-better delta is the contender minus the baseline "
                "and " "regresses (FR-025, FR-026)");
  }
  pairAnswers("time@median:higher:5%", 100.0, 150.0,
              sg::CompareState::IMPROVED, -50.0, -50.0,
              "a higher-is-better delta is the baseline minus the contender "
              "(FR-025, FR-029)");

  const auto rule = ruleOf("time@median:lower:5%");
  const auto entry = verdictOf(rule, 100.0, 150.0);
  if (!entry) {
    fail("the matched pair answers an entry (E-02)");
    return;
  }
  check(entry->name == "bm" && entry->ruleText == rule.text
            && entry->baseline && sameValue(*entry->baseline, 100.0)
            && entry->contender && sameValue(*entry->contender, 150.0),
        "the entry carries the name, the rule text and the two values in the "
        "stored unit (E-02, spec D-22)");
}

// FR-026: the relative test divides the delta by the magnitude of the
// baseline, so a negative baseline still measures its change against a
// positive magnitude.
auto relativeTestDividesByTheBaselineMagnitude() -> void
{
  {
    sg::test::RdctCase cCompareRelativeTest(
        "harness_compare_test", "compare.relative_test", sg::test::failures);
    pairAnswers("time@median:lower:40%", -200.0, -100.0,
              sg::CompareState::REGRESSED, 50.0, 100.0,
              "the relative test divides the delta by the magnitude of a "
              "negative baseline (FR-026)");
  }
  pairAnswers("time@median:lower:60%",
              -200.0,
              -100.0,
              sg::CompareState::OK,
              50.0,
              100.0,
              "a relative change under the threshold answers OK (FR-030)");
}

// FR-027, spec D-22: the absolute test stands in the stored unit of the
// value, so the number the `abs=` marker spelled is a number of
// nanoseconds per iteration.
auto absoluteTestStandsInTheStoredUnit() -> void
{
  {
    sg::test::RdctCase cCompareAbsoluteTest(
        "harness_compare_test", "compare.absolute_test", sg::test::failures);
    pairAnswers("time@median:lower:abs=10", 100.0, 115.0,
              sg::CompareState::REGRESSED, 15.0, 15.0,
              "a delta over the abs= threshold regresses in the stored unit "
              "(FR-027, spec D-22)");
  }
  pairAnswers("time@median:lower:abs=10",
              100.0,
              108.0,
              sg::CompareState::OK,
              8.0,
              8.0,
              "a delta under the abs= threshold answers OK (FR-030)");
}

// spec D-4, FR-028: with both thresholds the row regresses only when both
// are exceeded, so an absolute floor stops a large relative change on a
// tiny value.
auto bothThresholdsNeedBothExceeded() -> void
{
  pairAnswers("time@median:lower:5%,abs=20", 100.0, 112.0,
              sg::CompareState::OK, 12.0, 12.0,
              "a relative change the absolute threshold never reaches answers "
              "OK (FR-028, spec D-4)");
  pairAnswers("time@median:lower:20%,abs=5", 100.0, 112.0,
              sg::CompareState::OK, 12.0, 12.0,
              "an absolute change the relative threshold never reaches answers "
              "OK (FR-028, spec D-4)");
  {
    sg::test::RdctCase cCompareBothThresholds(
        "harness_compare_test", "compare.both_thresholds", sg::test::failures);
    pairAnswers("time@median:lower:5%,abs=20", 100.0, 130.0,
              sg::CompareState::REGRESSED, 30.0, 30.0,
              "with both thresholds the row regresses when both are exceeded "
              "(FR-028, spec D-4)");
  }
}

// FR-029, FR-030: a delta below zero never regresses and answers
// `IMPROVED`, and a delta of zero answers `OK`.
auto improvementAndZeroAnswerTheirWords() -> void
{
  {
    sg::test::RdctCase cCompareImproved(
        "harness_compare_test", "compare.improved", sg::test::failures);
    pairAnswers("time@median:lower:5%,abs=20",
                100.0,
                90.0,
                sg::CompareState::IMPROVED,
                -10.0,
                -10.0,
                "a delta below zero answers IMPROVED (FR-029)");
  }
  pairAnswers("time@median:higher:5%,abs=20",
              100.0,
              110.0,
              sg::CompareState::IMPROVED,
              -10.0,
              -10.0,
              "a higher-is-better delta below zero answers IMPROVED (FR-029)");
  {
    sg::test::RdctCase cCompareOkWord(
        "harness_compare_test", "compare.ok_word", sg::test::failures);
    pairAnswers("time@median:lower:5%",
                100.0,
                100.0,
                sg::CompareState::OK,
                0.0,
                0.0,
                "a delta of zero answers OK (FR-030)");
  }
}

// FR-031: a zero baseline magnitude under a rule that carries a relative
// threshold is a fault naming the benchmark and the value, in one line.
auto zeroBaselineUnderARelativeThresholdFaults() -> void
{
  for (const char* const text :
       {"time@median:lower:5%", "time@median:lower:5%,abs=20"})
  {
    const auto entry = verdictOf(ruleOf(text), 0.0, 5.0);
    if (entry) {
      fail("a zero baseline under a relative threshold faults (FR-031)");
      continue;
    }
    {
      sg::test::RdctCase cCompareZeroBaseline(
          "harness_compare_test", "compare.zero_baseline", sg::test::failures);
      check(entry.error().find("bm") != std::string::npos
              && entry.error().find("time") != std::string::npos
              && entry.error().find('\n') == std::string::npos,
          "the zero-baseline fault names the benchmark and the value in one "
          "line (FR-031)");
    }
  }
}

// D-18: with the absolute threshold alone the absolute test answers alone,
// the row still regresses or clears, and the percent stands empty: the
// table prints `n/a` and the document writes `null`.
auto zeroBaselineWithAnAbsoluteThresholdAnswersAlone() -> void
{
  pairAnswers("time@median:lower:abs=10", 0.0, 15.0,
              sg::CompareState::REGRESSED, std::nullopt, 15.0,
              "a zero baseline with the absolute threshold alone regresses on "
              "that test and leaves the percent empty (D-18, FR-027)");
  pairAnswers("time@median:lower:abs=10", 0.0, 5.0, sg::CompareState::OK,
              std::nullopt, 5.0,
              "a zero baseline under the abs= threshold answers OK with an "
              "empty percent (D-18, FR-030)");
}

// A report built in code: the comparison reads the values a load call
// would answer, so these cases read no document (FR-006, FR-007). The
// version of a document stands too, since the pairing reads it; the cases
// that own the pairing answer a version of their own (D-13).
auto makeReport(std::vector<sg::BenchmarkResult> results) -> sg::ReportData
{
  sg::ReportData report;
  report.results = std::move(results);
  report.schemaVersion = "1.0";
  return report;
}

// One measured benchmark whose single row is the row the comparison reads,
// with the given primary (cpu) time per iteration.
auto measured(const char* name, const double primaryTime) -> sg::BenchmarkResult
{
  auto result = makeResult();
  result.name = name;
  static_cast<void>(
      addRow(result, sg::RowKind::REPETITION, 1000.0, primaryTime));
  return result;
}

// One measured benchmark reporting the 99 point of the primary column at
// `cell`.
auto pointResult(const char* name, const double cell) -> sg::BenchmarkResult
{
  auto result = makeResult();
  result.name = name;
  result.percentilePoints = {99.0};
  auto& row = addRow(result, sg::RowKind::REPETITION, 1000.0, 100.0);
  row.percentiles = {{sg::PercentileValue {true, cell}}};
  return result;
}

// One complexity fit result: its rows hold the fit and no row a rule can
// read (PC-6, spec D-20).
auto fitResult(const char* name) -> sg::BenchmarkResult
{
  auto result = makeResult();
  result.name = name;
  auto& bigO = addRow(result, sg::RowKind::BIG_O, 0.0, 0.0);
  bigO.fit.quantity = "time";
  bigO.fit.coefficient = 12.0;
  static_cast<void>(addRow(result, sg::RowKind::RMS, 0.0, 0.0));
  return result;
}

// The rules of one comparison, each text through the grammar so the parse
// and the comparison meet here (FR-004).
auto rulesOf(std::initializer_list<const char*> texts)
    -> std::vector<sg::CompareRule>
{
  std::vector<sg::CompareRule> rules;
  for (const char* const text : texts) {
    rules.push_back(ruleOf(text));
  }
  return rules;
}

// One comparison of two loaded-shaped values (E-03).
auto compared(const sg::ReportData& baseline,
              const sg::ReportData& contender,
              const std::vector<sg::CompareRule>& rules,
              const bool strict)
    -> std::expected<sg::CompareResult, std::string>
{
  return sg::detail::compareReportValues(baseline, contender, rules, strict);
}

// One row of the fault table of `contracts/compare-call.md`: the call
// answers one line naming what that row says it names, and no partial
// entries reach the caller (FR-003, FR-051).
auto faultRow(const sg::ReportData& baseline,
              const sg::ReportData& contender,
              std::initializer_list<const char*> ruleTexts,
              std::initializer_list<std::string_view> mustName,
              const char* what) -> void
{
  const auto answer = compared(baseline, contender, rulesOf(ruleTexts), false);
  if (answer.has_value()) {
    fail(what);
    return;
  }
  check(answer.error().find('\n') == std::string::npos, what);
  for (const std::string_view needle : mustName) {
    check(answer.error().find(needle) != std::string::npos, what);
  }
}

// The entry at `index`, checked by name, rule text and state word.
auto entryAt(const std::expected<sg::CompareResult, std::string>& answer,
             const std::size_t index,
             const char* name,
             const char* ruleText,
             const sg::CompareState state,
             const char* what) -> void
{
  if (!answer.has_value() || index >= answer->entries.size()) {
    fail(what);
    return;
  }
  const sg::CompareEntry& entry = answer->entries[index];
  check(
      entry.name == name && entry.ruleText == ruleText && entry.state == state,
      what);
}

// An entry holding no values: the two value columns and the two change
// columns all stand empty (E-02).
auto carriesNoValues(const sg::CompareEntry& entry) -> bool
{
  return !entry.baseline.has_value() && !entry.contender.has_value()
      && !entry.changePercent.has_value() && !entry.changeAbsolute.has_value();
}

// FR-008, FR-010: the pair matches by the full instance name, so two
// documents holding the same names in another order still match and answer
// no ADDED or REMOVED row. FR-002, E-03: one entry per benchmark per rule,
// in the baseline's run order.
auto matchingIgnoresTheDocumentOrder() -> void
{
  sg::test::RdctCase cCompareOrderIgnored(
      "harness_compare_test", "compare.order_ignored", sg::test::failures);

  const auto baseline =
      makeReport({measured("a", 100.0), measured("b", 200.0)});
  const auto contender =
      makeReport({measured("b", 200.0), measured("a", 100.0)});
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a reordered pair compares (FR-010)");
    return;
  }
  {
    sg::test::RdctCase cCompareMatchNames(
        "harness_compare_test", "compare.match_names", sg::test::failures);
    check(answer->entries.size() == 2,
          "one entry per matched benchmark and rule (FR-001, E-03)");
  }
  entryAt(answer,
          0,
          "a",
          "time@median:lower:5%",
          sg::CompareState::OK,
          "the baseline's run order leads the entries (FR-002)");
  entryAt(answer, 1, "b", "time@median:lower:5%", sg::CompareState::OK,
          "a name the contender holds in another position still matches "
          "(FR-008, FR-010)");
  check(
      answer->entries.front().baseline
          && sameValue(*answer->entries.front().baseline, 100.0)
          && answer->entries.front().contender
          && sameValue(*answer->entries.front().contender, 100.0),
      "the entry carries the two values in the stored unit (E-02, spec D-22)");
  check(answer->passed, "a pair with no change passes (FR-044)");

  const auto twoRules =
      compared(baseline,
               contender,
               rulesOf({"time@median:lower:5%", "real_time:lower:5%"}),
               false);
  if (!twoRules.has_value()) {
    fail("two written rules compare (FR-034)");
    return;
  }
  check(twoRules->entries.size() == 4,
        "two rules answer two entries for one benchmark (FR-001)");
  entryAt(
      twoRules,
      1,
      "a",
      "real_time:lower:5%",
      sg::CompareState::OK,
      "the rules of one benchmark stand together in the entry list " "(FR-"
                                                                     "002)");
  entryAt(twoRules,
          2,
          "b",
          "time@median:lower:5%",
          sg::CompareState::OK,
          "the second benchmark follows the first (FR-002)");
}

// FR-009, FR-002: a name the contender holds alone answers ADDED and a
// name the baseline holds alone answers REMOVED, each with the word and no
// values, and the added names follow the baseline names.
auto addedAndRemovedAnswerTheirWordsWithNoValues() -> void
{
  const auto baseline =
      makeReport({measured("a", 100.0), measured("gone", 100.0)});
  const auto contender =
      makeReport({measured("a", 100.0), measured("new", 300.0)});
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a pair with one name on either side alone compares (FR-009)");
    return;
  }
  check(answer->entries.size() == 3,
        "the unmatched names answer one entry each (FR-009)");
  entryAt(answer,
          1,
          "gone",
          "time@median:lower:5%",
          sg::CompareState::REMOVED,
          "a name the contender lacks answers REMOVED (FR-009)");
  entryAt(answer,
          2,
          "new",
          "time@median:lower:5%",
          sg::CompareState::ADDED,
          "an added name follows the baseline names (FR-002, FR-009)");
  {
    sg::test::RdctCase cCompareAddedRemoved(
        "harness_compare_test", "compare.added_removed", sg::test::failures);
    check(carriesNoValues(answer->entries[1])
              && carriesNoValues(answer->entries[2]),
          "the ADDED and REMOVED entries carry no values (E-02)");
  }
}

// D-19: a pair sharing no benchmark name matched nothing, which answers an
// empty entry list and passes; a written filter reaching a name on one side
// alone does not turn that into the fault of FR-040.
auto anEmptyPairAnswersAnEmptyEntryList() -> void
{
  const auto baseline = makeReport({measured("a", 100.0)});
  const auto contender = makeReport({measured("b", 100.0)});
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a pair sharing no name compares (D-19)");
    return;
  }
  check(answer->entries.empty(),
        "the empty pair answers an empty entry list (D-19)");
  check(answer->passed, "the empty pair passes (D-19)");

  const auto empty = compared(
      makeReport({}), makeReport({}), rulesOf({"time@median:lower:5%"}), false);
  if (!empty.has_value()) {
    fail("two reports holding no benchmark compare (D-19)");
    return;
  }
  check(empty->entries.empty(),
        "two reports holding no benchmark answer no entry (D-19)");

  const auto filtered =
      compared(baseline, contender, rulesOf({"time@median:lower:5%:a"}), false);
  if (!filtered.has_value()) {
    fail("a filter reaching one side alone compares (D-19)");
    return;
  }
  check(filtered->entries.empty(),
        "a scope holding no pair answers no entry and no fault (D-19, FR-040)");
}

// FR-051, D-13, SC-013: the two schemaVersion majors must agree, the
// pairing check stands first inside the call, and the fault names both
// versions. A text that states no major holds no major to share, so it
// faults the pair from either side.
auto aSchemaMajorMismatchFaultsFirst() -> void
{
  auto baseline = makeReport({measured("a", 100.0)});
  auto contender = makeReport({measured("a", 100.0)});
  baseline.schemaVersion = "1.0";
  contender.schemaVersion = "2.0";
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (answer.has_value()) {
    fail("a schema major mismatch faults (FR-051, D-13)");
    return;
  }
  check(answer.error().find("1.0") != std::string::npos
            && answer.error().find("2.0") != std::string::npos
            && answer.error().find('\n') == std::string::npos,
        "the version fault names both versions in one line (SC-013, D-13)");

  // The pairing stands before the rule walk, so a rule that would fault on
  // its own filter never reaches the answer.
  const auto both = compared(
      baseline, contender, rulesOf({"time@median:lower:5%:nomatch"}), false);
  check(!both.has_value() && both.error().find("1.0") != std::string::npos
            && both.error().find("nomatch") == std::string::npos,
        "the version pairing stands first in the walk (D-13)");

  // No dot, an empty major, an empty minor and the empty text of a value no
  // document produced each state no major (specs/026 D-13).
  const auto readable = makeReport({measured("a", 100.0)});
  for (const char* const text : {"1", ".1", "1.", ""}) {
    auto unreadable = makeReport({measured("a", 100.0)});
    unreadable.schemaVersion = text;
    const auto refusal = compared(
        unreadable, readable, rulesOf({"time@median:lower:5%"}), false);
    const auto other = compared(
        readable, unreadable, rulesOf({"time@median:lower:5%"}), false);
    check(!refusal.has_value() && !other.has_value(),
          "a version text that states no major faults the pair from either "
          "side (FR-051, D-13)");
  }
}

// D-13, SC-013: the pairing reads the major alone, so the 1.0 baseline of
// 0.15.0 compares against the 1.1 run that carries the pass keys: the minor
// move a key added inside major 1 takes pairs.
auto theSameSchemaMajorComparesAcrossMinors() -> void
{
  auto baseline = makeReport({measured("a", 100.0)});
  auto contender = makeReport({measured("a", 103.0)});
  baseline.schemaVersion = "1.0";
  contender.schemaVersion = "1.1";
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a 1.0 report against a 1.1 one compares (D-13, SC-013)");
    return;
  }
  check(answer->passed && answer->entries.size() == 1,
        "the pair across the minor answers one row and passes (SC-013)");
  entryAt(answer,
          0,
          "a",
          "time@median:lower:5%",
          sg::CompareState::OK,
          "the row of the pair across the minor answers OK (D-13, FR-054)");
}

// FR-039: a written filter that matches no benchmark in either report
// faults, naming the rule and the filter.
auto aFilterSelectingNothingFaults() -> void
{
  const auto pair = makeReport({measured("a", 100.0)});
  {
    sg::test::RdctCase cCompareFilterNothing(
        "harness_compare_test", "compare.filter_nothing", sg::test::failures);
    faultRow(pair,
             pair,
             {"time@median:lower:5%:nomatch"},
             {"time@median:lower:5%:nomatch", "nomatch"},
             "a rule filter matching nothing faults the rule (FR-039)");
  }
}

// FR-036: a value name that matches no value of a matched benchmark stops
// the call with one line naming the rule, the benchmark and the report.
auto aMissingValueFaultsNamingRuleBenchmarkAndReport() -> void
{
  const auto baseline = makeReport({measured("a", 100.0)});
  const auto contender = makeReport({measured("a", 100.0)});
  faultRow(baseline,
           contender,
           {"counter:absent@mean:higher:5%"},
           {"counter:absent@mean:higher:5%", "a", "baseline"},
           "a counter label the report lacks is a missing value (FR-036)");
}

// FR-038: a percentile point one report lacks counts as a missing value,
// and the fault names the report that lacks it.
auto aPercentilePointOneReportLacksFaults() -> void
{
  const auto baseline = makeReport({pointResult("a", 990.0)});
  const auto contender = makeReport({measured("a", 100.0)});
  {
    sg::test::RdctCase cComparePercentileMissing("harness_compare_test",
                                                 "compare.percentile_missing",
                                                 sg::test::failures);
    faultRow(
        baseline,
        contender,
        {"p99:lower:5%"},
        {"p99:lower:5%", "a", "contender"},
        "a percentile point the contender lacks is a missing value (FR-038)");
  }
}

// FR-037: a metric whose availability is not countable counts as a missing
// value, and the fault names the report that carries it.
auto anUncountableMetricCountsAsAMissingValue() -> void
{
  auto clean = makeResult();
  clean.name = "a";
  clean.metricLabels = {"work"};
  auto& cleanRow = addRow(clean, sg::RowKind::REPETITION, 1000.0, 100.0);
  cleanRow.metrics = {sg::MetricValue {.value = 12.0, .pass = {}}};

  auto gapped = makeResult();
  gapped.name = "a";
  gapped.metricLabels = {"work"};
  auto& gappedRow = addRow(gapped, sg::RowKind::REPETITION, 1000.0, 100.0);
  gappedRow.metrics = {
      sg::MetricValue {.value = 12.0,
                       .availability = sg::counters::Availability::GAP,
                       .pass = {}}};

  {
    sg::test::RdctCase cCompareUncountable(
        "harness_compare_test", "compare.uncountable", sg::test::failures);
    faultRow(
        makeReport({clean}),
        makeReport({gapped}),
        {"metric:work:lower:5%"},
        {"metric:work:lower:5%", "a", "contender"},
        "a metric that is not countable counts as a missing value (FR-037)");
  }
}

// FR-040, spec D-20: a rule whose whole filtered scope holds only results
// with no readable row faults, naming the rule and a benchmark of that
// scope.
auto aScopeOfOnlyUnreadableResultsFaults() -> void
{
  const auto baseline = makeReport({fitResult("family")});
  const auto contender = makeReport({fitResult("family")});
  {
    sg::test::RdctCase cCompareScopeUnreadable(
        "harness_compare_test", "compare.scope_unreadable", sg::test::failures);
    faultRow(baseline,
             contender,
             {"time@median:lower:5%"},
             {"time@median:lower:5%", "family"},
             "a scope holding only results with no readable row faults "
             "(FR-040, " "spec D-20)");
  }
}

// FR-011, spec D-20: inside a scope that also holds readable results, a
// result with no readable row answers SKIPPED with no values and does not
// fail the run.
auto anUnreadableResultAnswersSkippedBesideAReadableOne() -> void
{
  const auto baseline = makeReport({fitResult("family"), measured("a", 100.0)});
  const auto contender =
      makeReport({fitResult("family"), measured("a", 100.0)});
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a scope mixing a fit result and a readable one compares (spec D-20)");
    return;
  }
  check(answer->entries.size() == 2,
        "the fit result still answers an entry (FR-011)");
  entryAt(answer,
          0,
          "family",
          "time@median:lower:5%",
          sg::CompareState::SKIPPED,
          "a result with no readable row answers SKIPPED (FR-011, spec D-20)");
  entryAt(
      answer,
      1,
      "a",
      "time@median:lower:5%",
      sg::CompareState::OK,
      "the readable benchmark of the same scope still compares (spec D-20)");
  {
    sg::test::RdctCase cCompareSkippedEntry(
        "harness_compare_test", "compare.skipped_entry", sg::test::failures);
    check(carriesNoValues(answer->entries.front()),
          "the SKIPPED entry carries no values (E-02)");
  }
  check(answer->passed, "a SKIPPED row does not fail the run (spec D-20)");
}

// FR-031: a zero baseline magnitude under a rule that carries a relative
// threshold is the fault row of the contract's table, naming the rule and
// the benchmark, and no entry reaches the caller.
auto aZeroBaselineUnderARelativeThresholdFaults() -> void
{
  const auto baseline = makeReport({measured("a", 0.0)});
  const auto contender = makeReport({measured("a", 5.0)});
  faultRow(baseline,
           contender,
           {"time@median:lower:5%"},
           {"time@median:lower:5%", "a"},
           "a zero baseline under a relative threshold faults (FR-031)");
}

// FR-003, FR-035: the walk covers every rule over its whole scope before
// any value is compared, so the fault the table lists first is the one the
// call answers, and only that one.
auto theFirstFaultOfTheWalkStopsTheCall() -> void
{
  // Inside one rule's walk the filter row stands before the missing-value
  // row, so a rule that selects nothing answers its own fault even though
  // the value it names is missing as well.
  const auto pair = makeReport({measured("a", 100.0)});
  const auto filterFirst = compared(
      pair, pair, rulesOf({"counter:absent@mean:higher:5%:nomatch"}), false);
  {
    sg::test::RdctCase cCompareFirstFault(
        "harness_compare_test", "compare.first_fault", sg::test::failures);
    check(!filterFirst.has_value()
              && filterFirst.error().find("selects no benchmark")
                  != std::string::npos
              && filterFirst.error().find("finds no") == std::string::npos,
          "the filter fault outranks the missing-value fault and stops the "
          "call (SG-HARN-REPORTING-120)");
    // The missing-value row outranks the zero-baseline row, even when the
    // zero baseline belongs to the benchmark the walk reads first.
    const auto zeroBase =
        makeReport({pointResult("z", 0.0), pointResult("m", 500.0)});
    const auto zeroContender =
        makeReport({pointResult("z", 0.0), measured("m", 100.0)});
    const auto walk =
        compared(zeroBase, zeroContender, rulesOf({"p99:lower:5%"}), false);
    check(!walk.has_value() && walk.error().find("m") != std::string::npos
              && walk.error().find("cannot measure") == std::string::npos,
          "the walk finds the missing value before any comparison finds the "
          "zero baseline (SG-HARN-REPORTING-120)");
  }
}

// FR-041, FR-044, FR-045: a warning the report carries marks the row
// NOISY with its reason, that row does not fail the run while strict
// stands off, and the same pair fails when strict stands.
auto aCarriedWarningMarksTheRowNoisy() -> void
{
  auto baseline = makeReport({measured("a", 100.0)});
  const auto contender = makeReport({measured("a", 100.0)});
  baseline.noiseWarnings = {sg::NoiseWarning {.spinning = 1}};
  const auto lenient =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!lenient.has_value()) {
    fail("a pair whose report carries a warning compares (FR-041)");
    return;
  }
  {
    sg::test::RdctCase cCompareNoisyReason(
        "harness_compare_test", "compare.noisy_reason", sg::test::failures);
    entryAt(lenient,
            0,
            "a",
            "time@median:lower:5%",
            sg::CompareState::NOISY,
            "a carried warning marks the row NOISY (FR-041)");
    check(!lenient->entries.front().reason.empty(),
          "the NOISY row names the reason that fired (FR-044)");
    check(lenient->entries.front().baseline.has_value()
              && lenient->entries.front().contender.has_value(),
          "a NOISY row keeps its two values (E-02)");
  }
  {
    sg::test::RdctCase cCompareStrictOff(
        "harness_compare_test", "compare.strict_off", sg::test::failures);
    check(lenient->passed,
          "a NOISY row does not fail the run while strict stands off (FR-044)");

    const auto strict =
        compared(baseline, contender, rulesOf({"time@median:lower:5%"}), true);
    check(
        strict.has_value() && !strict->passed,
        "strict moves the verdict for a NOISY row and no other word (FR-045)");
  }
}

// FR-044: a REGRESSED row fails the verdict.
auto aRegressionFailsTheVerdict() -> void
{
  const auto baseline = makeReport({measured("a", 100.0)});
  const auto contender = makeReport({measured("a", 200.0)});
  const auto answer =
      compared(baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a regressed pair compares (FR-026)");
    return;
  }
  entryAt(answer,
          0,
          "a",
          "time@median:lower:5%",
          sg::CompareState::REGRESSED,
          "a change over the threshold answers REGRESSED (FR-026)");
  check(!answer->passed, "a REGRESSED row fails the verdict (FR-044)");
}

// T038: the noise guard of D-11. Each case below plants one condition in one
// report of a pair whose two values stand equal, so the state word can only
// move through the guard, and reads the reason for the condition that fired
// (SC-006, FR-041, FR-042, FR-043, FR-046, spec D-19).

// One repeated run whose aggregate record carries the two noise fields the
// guard reads, with the primary time value standing at `median` (FR-042).
auto recorded(const char* name,
              const double median,
              const double coefficientOfVariation,
              const double sampleStdDev) -> sg::BenchmarkResult
{
  auto result = makeResult();
  result.name = name;
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1000.0, median));
  static_cast<void>(addRow(result, sg::RowKind::REPETITION, 1000.0, median));
  auto& aggregate = addRow(result, sg::RowKind::AGGREGATE, 0.0, 0.0);
  aggregate.timeStats =
      sg::Statistics {.samples = 2,
                      .mean = median,
                      .median = median,
                      .sampleStdDev = sampleStdDev,
                      .coefficientOfVariation = coefficientOfVariation,
                      .min = median,
                      .max = median};
  return result;
}

// One measured run carrying one metric column whose value stands at `value`
// beside the running ratio the disclosure carries (FR-043).
auto metricRun(const char* name,
               const double value,
               const double runningRatio) -> sg::BenchmarkResult
{
  auto result = makeResult();
  result.name = name;
  result.metricLabels = {"work"};
  auto& row = addRow(result, sg::RowKind::REPETITION, 1000.0, 100.0);
  row.metrics = {sg::MetricValue {
      .value = value, .runningRatio = runningRatio, .pass = {}}};
  return result;
}

// One repeated run carrying one attached statistic beside the time record of
// the same run: the value the report summarizes nowhere (FR-046, spec D-18).
auto statisticRun(const char* name,
                  const double statistic,
                  const double coefficientOfVariation) -> sg::BenchmarkResult
{
  auto result = recorded(name, 100.0, coefficientOfVariation, 0.0);
  result.statisticValues = {
      sg::StatisticValue {"peak", sg::StatUnit::TIME, statistic}};
  return result;
}

// The guard fired: the pair answers one NOISY row that keeps its two values
// and passes while strict stands off, and its reason names every condition
// the case planted (FR-041, FR-042, FR-043, FR-044, SC-006).
auto guardMarks(const sg::ReportData& baseline,
                const sg::ReportData& contender,
                const char* ruleText,
                const double baselineValue,
                const double contenderValue,
                std::initializer_list<std::string_view> needles,
                const char* what) -> void
{
  const auto answer = compared(baseline, contender, rulesOf({ruleText}), false);
  if (!answer.has_value() || answer->entries.size() != 1) {
    fail(what);
    return;
  }
  const sg::CompareEntry& entry = answer->entries.front();
  check(entry.state == sg::CompareState::NOISY, what);
  check(entry.baseline.has_value() && entry.contender.has_value()
            && sameValue(*entry.baseline, baselineValue)
            && sameValue(*entry.contender, contenderValue),
        what);
  for (const std::string_view needle : needles) {
    check(entry.reason.find(needle) != std::string::npos, what);
  }
  check(answer->passed, what);
}

// The guard stayed aside: the pair answers the verdict word of its values and
// carries no reason, which is what makes each marking case a live probe
// (FR-042, FR-044, FR-046).
auto guardStaysAside(const sg::ReportData& baseline,
                     const sg::ReportData& contender,
                     const char* ruleText,
                     const sg::CompareState state,
                     const char* what) -> void
{
  const auto answer = compared(baseline, contender, rulesOf({ruleText}), false);
  if (!answer.has_value() || answer->entries.size() != 1) {
    fail(what);
    return;
  }
  check(answer->entries.front().state == state, what);
  check(answer->entries.front().reason.empty(), what);
}

// FR-041, spec D-19: the warning either document carries marks the row by
// itself, and the reason names the side that carried it.
auto aCarriedWarningOnEitherReportNamesTheWarning() -> void
{
  auto baselineWarning = makeReport({measured("a", 100.0)});
  baselineWarning.noiseWarnings = {sg::NoiseWarning {.spinning = 1}};
  guardMarks(baselineWarning,
             makeReport({measured("a", 100.0)}),
             "time@median:lower:5%",
             100.0,
             100.0,
             {"noise warning", "baseline"},
             "a baseline warning marks the row by itself (FR-041)");

  auto contenderWarning = makeReport({measured("a", 100.0)});
  contenderWarning.noiseWarnings = {sg::NoiseWarning {.sharesOneCpu = true}};
  guardMarks(makeReport({measured("a", 100.0)}),
             contenderWarning,
             "time@median:lower:5%",
             100.0,
             100.0,
             {"noise warning", "contender"},
             "a contender warning marks the row by itself (FR-041, spec D-19)");
}

// FR-042, spec D-19: the coefficient of variation of the value's own record
// stands against the relative threshold, and either report over its bound is
// enough to mark the row.
auto aCoefficientOfVariationOverTheRelativeThresholdMarksTheRow() -> void
{
  guardMarks(
      makeReport({recorded("a", 100.0, 0.2, 1.0)}),
      makeReport({recorded("a", 100.0, 0.0, 1.0)}),
      "time@median:lower:5%",
      100.0,
      100.0,
      {"coefficient of variation", "relative", "baseline"},
      "a baseline record over the relative threshold marks the row (FR-042)");
  guardMarks(makeReport({recorded("a", 100.0, 0.0, 1.0)}),
             makeReport({recorded("a", 100.0, 0.2, 1.0)}),
             "time@median:lower:5%",
             100.0,
             100.0,
             {"coefficient of variation", "relative", "contender"},
             "a contender record over the relative threshold marks the row "
             "(FR-042, spec D-19)");
  guardStaysAside(
      makeReport({recorded("a", 100.0, 0.01, 1.0)}),
      makeReport({recorded("a", 100.0, 0.02, 1.0)}),
      "time@median:lower:5%",
      sg::CompareState::OK,
      "two records under the relative threshold leave the word alone (FR-042)");
  // spec D-19 pairs each field with the threshold it matches, so a record
  // over the relative bound answers an absolute-only rule with nothing.
  guardStaysAside(makeReport({recorded("a", 100.0, 0.9, 1.0)}),
                  makeReport({recorded("a", 100.0, 0.9, 1.0)}),
                  "time@median:lower:abs=50",
                  sg::CompareState::OK,
                  "a coefficient of variation stands aside of an absolute-only "
                  "rule (spec D-19)");
  // D-11: the guard runs before the verdict words, so a row that would
  // regress answers NOISY while its two values stand in the columns.
  guardMarks(makeReport({recorded("a", 100.0, 0.2, 1.0)}),
             makeReport({measured("a", 200.0)}),
             "time@median:lower:5%",
             100.0,
             200.0,
             {"coefficient of variation"},
             "the guard answers NOISY over a pair that would regress (FR-042, "
             "FR-044)");
  guardStaysAside(
      makeReport({recorded("a", 100.0, 0.0, 1.0)}),
      makeReport({measured("a", 200.0)}),
      "time@median:lower:5%",
      sg::CompareState::REGRESSED,
      "the same pair without an over-bound record answers REGRESSED (FR-026)");
}

// FR-042, spec D-22: the sample standard deviation of the value's own record
// stands against the absolute threshold in the stored unit of the value, and
// either report over its bound is enough.
auto aSampleStdDevOverTheAbsoluteThresholdMarksTheRow() -> void
{
  {
    sg::test::RdctCase cCompareNoisyStddev(
        "harness_compare_test", "compare.noisy_stddev", sg::test::failures);
    guardMarks(
        makeReport({recorded("a", 100.0, 0.0, 100.0)}),
        makeReport({recorded("a", 100.0, 0.0, 0.0)}),
        "time@median:lower:abs=50",
        100.0,
        100.0,
        {"sample standard deviation", "absolute", "baseline"},
        "a baseline record over the absolute threshold marks the row (FR-042)");
  }
  guardMarks(makeReport({recorded("a", 100.0, 0.0, 0.0)}),
             makeReport({recorded("a", 100.0, 0.0, 75.0)}),
             "time@median:lower:abs=50",
             100.0,
             100.0,
             {"sample standard deviation", "absolute", "contender"},
             "a contender record over the absolute threshold marks the row "
             "(FR-042, spec D-19)");
  // The bound is a number in the stored unit: 50 marks the record of 75
  // above and leaves the records of 40 and 49 alone.
  guardStaysAside(
      makeReport({recorded("a", 100.0, 0.0, 40.0)}),
      makeReport({recorded("a", 100.0, 0.0, 49.0)}),
      "time@median:lower:abs=50",
      sg::CompareState::OK,
      "two records under the absolute threshold leave the word alone (FR-042)");
}

// FR-043, spec D-19: a metric column whose running ratio sits below one in
// either report marks the row.
auto aMetricRunningRatioBelowOneMarksTheRow() -> void
{
  {
    sg::test::RdctCase cCompareNoisyRatio(
        "harness_compare_test", "compare.noisy_ratio", sg::test::failures);
    guardMarks(makeReport({metricRun("a", 2.0, 0.5)}),
               makeReport({metricRun("a", 2.0, 1.0)}),
               "metric:work:lower:5%",
               2.0,
               2.0,
               {"running ratio", "baseline"},
               "a baseline metric ratio below one marks the row (FR-043)");
  }
  guardMarks(
      makeReport({metricRun("a", 2.0, 1.0)}),
      makeReport({metricRun("a", 2.0, 0.25)}),
      "metric:work:lower:5%",
      2.0,
      2.0,
      {"running ratio", "contender"},
      "a contender metric ratio below one marks the row (FR-043, spec D-19)");
  guardStaysAside(
      makeReport({metricRun("a", 2.0, 1.0)}),
      makeReport({metricRun("a", 2.0, 1.0)}),
      "metric:work:lower:5%",
      sg::CompareState::OK,
      "two metric columns at a full ratio leave the word alone (FR-043)");
}

// FR-046: a value the report summarizes nowhere carries no statistics record,
// so the record of another column of the same run stands aside of its guard
// and the carried warning guards it on its own.
auto aValueWithNoRecordIsGuardedByTheCarriedWarningAlone() -> void
{
  guardStaysAside(
      makeReport({statisticRun("a", 10.0, 0.9)}),
      makeReport({statisticRun("a", 10.0, 0.9)}),
      "stat:peak:lower:5%",
      sg::CompareState::OK,
      "a statistic value reads no record of the run it stands in (FR-046)");
  auto warned = makeReport({statisticRun("a", 10.0, 0.9)});
  warned.noiseWarnings = {sg::NoiseWarning {.runnableCpus = 3}};
  {
    sg::test::RdctCase cCompareNoRecordGuard(
        "harness_compare_test", "compare.no_record_guard", sg::test::failures);
    guardMarks(
        warned,
        makeReport({statisticRun("a", 10.0, 0.9)}),
        "stat:peak:lower:5%",
        10.0,
        10.0,
        {"noise warning", "baseline"},
        "a carried warning guards a value that carries no record (FR-046)");
  }
}

// The seven numbers one matrix result carries, one for each name of the
// value space that stands in a row or in the statistic list (E-08).
struct MatrixValues
{
  double realTime;
  double cpuTime;
  double point;
  double counter;
  double metric;
  double timeStatistic;
  double percentageStatistic;
};

// The three statistics records a repeated run's report carries: the primary
// time column, one counter column and one metric column (E-08, spec D-18).
// Each record keeps its coefficient of variation and its standard deviation
// inside every threshold the matrix writes, so the noise guard of D-11
// stands aside of these cases.
struct MatrixRecords
{
  sg::Statistics time;
  sg::Statistics counter;
  sg::Statistics metric;
};

// One result carrying a value of every name of the value space: the two
// time columns, the 99 point of the primary column, one counter column, one
// metric column and the two attached statistics with their units (E-08,
// FR-013, FR-014, FR-015).
auto matrixResult(const char* name,
                  const MatrixValues& values) -> sg::BenchmarkResult
{
  auto result = makeResult();
  result.name = name;
  result.counterLabels = {"bytes"};
  result.metricLabels = {"work"};
  result.statisticValues = {
      sg::StatisticValue {"peak", sg::StatUnit::TIME, values.timeStatistic},
      sg::StatisticValue {
          "busy", sg::StatUnit::PERCENTAGE, values.percentageStatistic}};
  auto& row =
      addRow(result, sg::RowKind::REPETITION, values.realTime, values.cpuTime);
  result.percentilePoints = {99.0};
  row.percentiles = {{sg::PercentileValue {true, values.point}}};
  row.counters = {values.counter};
  row.metrics = {sg::MetricValue {.value = values.metric, .pass = {}}};
  return result;
}

// The single-row shape: one measured row and no aggregate row, so every
// aggregate answers that row's value (FR-017, D-09).
auto singleMatrix(const char* name,
                  const MatrixValues& values) -> sg::BenchmarkResult
{
  return matrixResult(name, values);
}

// The repeated shape: two measured rows and the aggregate row the runner
// leaves behind them, which carries the three records and holds no value of
// its own in the time, percentile, counter or metric columns (FR-032,
// D-09, source/harness/runner.cpp:2163 to :2264). The measured rows carry
// numbers no field of a record holds, so a read of a row in place of the
// record fails the cell that names the record.
auto repeatedMatrix(const char* name,
                    const MatrixValues& values,
                    const MatrixRecords& records) -> sg::BenchmarkResult
{
  auto result = matrixResult(name, values);
  static_cast<void>(
      addRow(result, sg::RowKind::REPETITION, values.realTime, values.cpuTime));
  auto& aggregate = addRow(result, sg::RowKind::AGGREGATE, 0.0, 0.0);
  aggregate.timeStats = records.time;
  aggregate.metricStats = {records.metric};
  result.counterStats = {records.counter};
  return result;
}

// One cell of the matrix: the rule text, the case name the run prints, the
// state word the entry answers and the two change numbers (E-02, E-09).
struct MatrixCell
{
  const char* ruleText;
  const char* what;
  sg::CompareState state;
  std::optional<double> percent;
  std::optional<double> absolute;
};

// One cell over one matched pair: the rule answers exactly one entry, and
// that entry carries the rule text, the state word and the two change
// numbers of the cell, each double read through `sameValue` (E-02, E-03,
// E-08, E-09, SC-003).
auto cellAnswers(const sg::ReportData& baseline,
                 const sg::ReportData& contender,
                 const MatrixCell& cell,
                 const char* shape) -> void
{
  const auto answer =
      compared(baseline, contender, rulesOf({cell.ruleText}), false);
  if (!answer.has_value() || answer->entries.size() != 1) {
    std::printf(
        "%s over the %s shape answers %s\n",
        cell.ruleText,
        shape,
        answer.has_value() ? "no single entry" : answer.error().c_str());
    fail(cell.what);
    return;
  }
  const sg::CompareEntry& entry = answer->entries.front();
  check(entry.ruleText == cell.ruleText && entry.state == cell.state,
        cell.what);
  check(entry.changePercent.has_value() == cell.percent.has_value()
            && (!cell.percent.has_value()
                || sameValue(*entry.changePercent, *cell.percent)),
        cell.what);
  check(entry.changeAbsolute.has_value() == cell.absolute.has_value()
            && (!cell.absolute.has_value()
                || sameValue(*entry.changeAbsolute, *cell.absolute)),
        cell.what);
}

// SC-003, E-08: the single-row shape. Each name answers its own comparison
// under each aggregate it accepts, in both directions and with each
// threshold form, and each aggregate answers the value of the one row the
// result carries (FR-013 to FR-018, FR-025 to FR-030, FR-032, D-09, D-10,
// D-18, spec D-21, spec D-22).
auto everyValueNameAnswersUnderASingleRow() -> void
{
  constexpr MatrixValues kBase {.realTime = 1000.0,
                                .cpuTime = 400.0,
                                .point = 900.0,
                                .counter = 40.0,
                                .metric = 12.0,
                                .timeStatistic = 30.0,
                                .percentageStatistic = 40.0};
  constexpr MatrixValues kContender {.realTime = 1100.0,
                                     .cpuTime = 440.0,
                                     .point = 990.0,
                                     .counter = 44.0,
                                     .metric = 13.2,
                                     .timeStatistic = 33.0,
                                     .percentageStatistic = 44.0};
  const auto baseline = makeReport({singleMatrix("bm", kBase)});
  const auto contender = makeReport({singleMatrix("bm", kContender)});
  constexpr MatrixCell kCells[] {
      {"time@median:lower:5%",
       "the median primary time answers the row value (FR-017)",
       sg::CompareState::REGRESSED,
       10.0,
       40.0},
      {"time@mean:lower:5%,abs=100",
       "the mean primary time keeps the floor (FR-028)",
       sg::CompareState::OK,
       10.0,
       40.0},
      {"time@min:higher:5%",
       "the min primary time read backward improves (FR-029)",
       sg::CompareState::IMPROVED,
       -10.0,
       -40.0},
      {"time@max:higher:abs=20",
       "the max primary time alone improves (FR-027)",
       sg::CompareState::IMPROVED,
       -10.0,
       -40.0},
      {"real_time@median:lower:5%",
       "real_time names its own column (FR-013)",
       sg::CompareState::REGRESSED,
       10.0,
       100.0},
      {"cpu_time@mean:lower:5%",
       "cpu_time names its own column (FR-013, FR-017)",
       sg::CompareState::REGRESSED,
       10.0,
       40.0},
      {"p99:lower:5%",
       "the 99 point answers its cell (FR-014, D-10)",
       sg::CompareState::REGRESSED,
       10.0,
       90.0},
      {"p99:higher:abs=50",
       "the 99 point read backward improves (FR-027)",
       sg::CompareState::IMPROVED,
       -10.0,
       -90.0},
      {"counter:bytes@median:lower:5%",
       "the counter label answers its column (FR-015)",
       sg::CompareState::REGRESSED,
       10.0,
       4.0},
      {"counter:bytes@mean:higher:abs=10",
       "the counter label read backward improves (FR-027)",
       sg::CompareState::IMPROVED,
       -10.0,
       -4.0},
      {"metric:work@median:lower:5%,abs=1",
       "the metric label regresses past both (FR-028)",
       sg::CompareState::REGRESSED,
       10.0,
       1.2},
      {"metric:work@max:higher:5%",
       "the metric label read backward improves (FR-029)",
       sg::CompareState::IMPROVED,
       -10.0,
       -1.2},
      {"stat:peak:lower:5%",
       "a TIME statistic answers one value (FR-018)",
       sg::CompareState::REGRESSED,
       10.0,
       3.0},
      {"stat:busy:higher:abs=2",
       "a PERCENTAGE statistic answers percent points (D-22)",
       sg::CompareState::IMPROVED,
       -10.0,
       -4.0}};
  for (const MatrixCell& cell : kCells) {
    cellAnswers(baseline, contender, cell, "single-row");
  }
  faultRow(baseline,
           contender,
           {"counter:Bytes:lower:5%"},
           {"counter:Bytes", "bm", "baseline"},
           "a counter label in another case matches nothing (FR-019)");
}

// SC-003, E-08, FR-016: the repeated shape. The aggregate row stands, so
// each aggregate reads the record the report carries for its own value:
// `timeStats` for the primary time column, `counterStats` at the counter
// label's index and `metricStats` at the metric label's index, and the time
// column with no record is a missing value (FR-013, FR-015, FR-016, FR-018,
// FR-025 to FR-029, FR-032, FR-036, D-09, spec D-18, spec D-22).
auto everyAggregateReadsTheRecordOfItsValue() -> void
{
  const MatrixRecords kBaseRecords {
      .time = sg::Statistics {.samples = 2,
                              .mean = 410.0,
                              .median = 400.0,
                              .sampleStdDev = 8.0,
                              .coefficientOfVariation = 0.02,
                              .min = 380.0,
                              .max = 460.0},
      .counter = sg::Statistics {.samples = 2,
                                 .mean = 40.0,
                                 .median = 40.0,
                                 .sampleStdDev = 0.5,
                                 .coefficientOfVariation = 0.0125,
                                 .min = 38.0,
                                 .max = 42.0},
      .metric = sg::Statistics {.samples = 2,
                                .mean = 12.1,
                                .median = 12.0,
                                .sampleStdDev = 0.2,
                                .coefficientOfVariation = 0.0165,
                                .min = 11.5,
                                .max = 13.0}};
  const MatrixRecords kContenderRecords {
      .time = sg::Statistics {.samples = 2,
                              .mean = 451.0,
                              .median = 440.0,
                              .sampleStdDev = 8.8,
                              .coefficientOfVariation = 0.02,
                              .min = 418.0,
                              .max = 506.0},
      .counter = sg::Statistics {.samples = 2,
                                 .mean = 44.0,
                                 .median = 44.0,
                                 .sampleStdDev = 0.55,
                                 .coefficientOfVariation = 0.0125,
                                 .min = 41.8,
                                 .max = 46.2},
      .metric = sg::Statistics {.samples = 2,
                                .mean = 13.31,
                                .median = 13.2,
                                .sampleStdDev = 0.22,
                                .coefficientOfVariation = 0.0165,
                                .min = 12.65,
                                .max = 14.3}};
  constexpr MatrixValues kBase {.realTime = 1007.0,
                                .cpuTime = 397.0,
                                .point = 907.0,
                                .counter = 41.0,
                                .metric = 12.5,
                                .timeStatistic = 30.0,
                                .percentageStatistic = 40.0};
  constexpr MatrixValues kContender {.realTime = 1107.0,
                                     .cpuTime = 437.0,
                                     .point = 997.0,
                                     .counter = 41.5,
                                     .metric = 12.9,
                                     .timeStatistic = 33.0,
                                     .percentageStatistic = 44.0};
  const auto baseline = makeReport({repeatedMatrix("bm", kBase, kBaseRecords)});
  const auto contender =
      makeReport({repeatedMatrix("bm", kContender, kContenderRecords)});
  constexpr MatrixCell kCells[] {
      {"time@median:lower:5%",
       "the median aggregate reads the time record (FR-016)",
       sg::CompareState::REGRESSED,
       10.0,
       40.0},
      {"time@mean:lower:5%,abs=100",
       "the mean aggregate reads the time record (FR-028)",
       sg::CompareState::OK,
       10.0,
       41.0},
      {"time@min:higher:5%",
       "the min aggregate reads the time record (FR-029)",
       sg::CompareState::IMPROVED,
       -10.0,
       -38.0},
      {"time@max:lower:5%",
       "the max aggregate reads the time record (FR-026)",
       sg::CompareState::REGRESSED,
       10.0,
       46.0},
      {"cpu_time@mean:lower:5%",
       "cpu_time reads the primary record (spec D-18)",
       sg::CompareState::REGRESSED,
       10.0,
       41.0},
      {"counter:bytes@median:lower:5%",
       "the counter label reads its record (FR-016, E-08)",
       sg::CompareState::REGRESSED,
       10.0,
       4.0},
      {"counter:bytes@mean:higher:abs=10",
       "the counter record read backward improves (FR-027)",
       sg::CompareState::IMPROVED,
       -10.0,
       -4.0},
      {"counter:bytes@min:lower:5%,abs=1",
       "the counter record min regresses past both (FR-028)",
       sg::CompareState::REGRESSED,
       10.0,
       3.8},
      {"metric:work@median:lower:5%,abs=1",
       "the metric label reads its record (FR-016, E-08)",
       sg::CompareState::REGRESSED,
       10.0,
       1.2},
      {"metric:work@max:higher:5%",
       "the metric record max read backward improves (FR-029)",
       sg::CompareState::IMPROVED,
       -10.0,
       -1.3},
      {"stat:peak:lower:5%",
       "a TIME statistic answers beside an aggregate (D-21)",
       sg::CompareState::REGRESSED,
       10.0,
       3.0},
      {"stat:busy:higher:abs=2",
       "a PERCENTAGE statistic answers beside an aggregate",
       sg::CompareState::IMPROVED,
       -10.0,
       -4.0}};
  for (const MatrixCell& cell : kCells) {
    cellAnswers(baseline, contender, cell, "repeated");
  }
  faultRow(baseline,
           contender,
           {"real_time@median:lower:5%"},
           {"real_time", "bm", "baseline"},
           "an aggregate on a column with no record is missing (D-18)");
}

// The public call of the harness archive, the one a library caller reaches
// (FR-001).
auto libraryCall(const sg::ReportData& baseline,
                 const sg::ReportData& contender,
                 const std::vector<sg::CompareRule>& rules,
                 const bool strict)
    -> std::expected<sg::CompareResult, std::string>
{
  return sg::compareReports(
      baseline, contender, rules, sg::CompareOptions {.strict = strict});
}

// The entry list as the name and the rule text of every entry, joined in the
// order the call answers them (E-03, FR-002).
auto entryOrder(const sg::CompareResult& result) -> std::string
{
  std::string order;
  for (const sg::CompareEntry& entry : result.entries) {
    if (!order.empty()) {
      order += "; ";
    }
    order += entry.name;
    order += ' ';
    order += entry.ruleText;
  }
  return order;
}

// SC-007, FR-001, FR-002: two rules over a pair sharing two names and adding
// two more answer one entry per benchmark per rule, the baseline's run order
// first and the added names after in the contender's order, each entry
// carrying both values and both change numbers beside its state word, and the
// result carries one verdict for the whole table.
auto theLibraryCallAnswersTheEntriesAndTheVerdict() -> void
{
  const auto baseline =
      makeReport({measured("first", 100.0), measured("second", 100.0)});
  const auto contender = makeReport({measured("second", 120.0),
                                     measured("first", 100.0),
                                     measured("late", 300.0),
                                     measured("early", 400.0)});
  const auto answer =
      libraryCall(baseline,
                  contender,
                  rulesOf({"time@median:lower:5%", "real_time:lower:5%"}),
                  false);
  if (!answer.has_value()) {
    fail("a library caller compares two report values (FR-001)");
    return;
  }
  {
    sg::test::RdctCase cCompareEntryOrder(
        "harness_compare_test", "compare.entry_order", sg::test::failures);
    check(entryOrder(*answer)
            == "first time@median:lower:5%; first real_time:lower:5%; "
               "second time@median:lower:5%; second real_time:lower:5%; "
               "late time@median:lower:5%; late real_time:lower:5%; "
               "early time@median:lower:5%; early real_time:lower:5%",
        "one entry per benchmark per rule, the baseline's run order first and "
        "the added names after in the contender's order (FR-001, FR-002)");
  }
  if (answer->entries.size() != 8) {
    fail("the entry list holds one entry per benchmark per rule (FR-002)");
    return;
  }

  const sg::CompareEntry& regressed = answer->entries[2];
  check(regressed.state == sg::CompareState::REGRESSED,
        "a change over the threshold answers REGRESSED (FR-026)");
  {
    sg::test::RdctCase cCompareEntryValues(
        "harness_compare_test", "compare.entry_values", sg::test::failures);
    check(regressed.baseline && sameValue(*regressed.baseline, 100.0)
              && regressed.contender && sameValue(*regressed.contender, 120.0),
          "the entry carries both values in the stored unit (E-02, spec D-22)");
    check(regressed.changePercent && sameValue(*regressed.changePercent, 20.0)
              && regressed.changeAbsolute
              && sameValue(*regressed.changeAbsolute, 20.0),
          "the entry carries the change as a percent and in the stored unit "
          "(E-02, FR-025)");
    check(answer->entries[1].state == sg::CompareState::OK
              && answer->entries[1].baseline
              && sameValue(*answer->entries[1].baseline, 1000.0)
              && answer->entries[1].contender
              && sameValue(*answer->entries[1].contender, 1000.0),
          "the second rule reads its own column for the same benchmark "
          "(FR-013, " "FR-034)");
    check(answer->entries[4].state == sg::CompareState::ADDED
              && carriesNoValues(answer->entries[4]),
          "a name the contender holds alone answers ADDED with no values "
          "(FR-009, " "E-02)");
    check(
        !answer->passed,
        "one REGRESSED row moves the single verdict to false (FR-001, FR-044)");
  }

  const auto clean = libraryCall(
      baseline,
      makeReport({measured("first", 100.0), measured("second", 100.0)}),
      rulesOf({"time@median:lower:5%"}),
      false);
  check(
      clean.has_value() && clean->passed,
      "a pair with no regression answers one verdict of true (FR-001, FR-044)");
}

// FR-033, spec D-5, FR-034: a library caller that names no rule is compared
// under the default rule, and a caller that names rules replaces it.
auto theLibraryCallAppliesTheDefaultRuleToAnEmptyRuleList() -> void
{
  const auto baseline = makeReport({measured("a", 100.0)});
  const auto contender = makeReport({measured("a", 110.0)});
  const auto defaulted = libraryCall(baseline, contender, {}, false);
  if (!defaulted.has_value()) {
    fail("a comparison that names no rule answers a result (FR-033)");
    return;
  }
  {
    sg::test::RdctCase cCompareDefaultRule(
        "harness_compare_test", "compare.default_rule", sg::test::failures);
    check(defaulted->entries.size() == 1,
          "the empty rule list answers the entries of one rule (FR-033)");
    entryAt(defaulted,
            0,
            "a",
            "time@median:lower:5%",
            sg::CompareState::REGRESSED,
            "the default rule reads the 10% change (FR-033, spec D-5)");
    check(!defaulted->passed, "the default rule moves the verdict (FR-044)");
  }

  const auto named = libraryCall(
      baseline, contender, rulesOf({"time@median:lower:20%"}), false);
  if (!named.has_value()) {
    fail("a named rule compares (FR-034)");
    return;
  }
  {
    sg::test::RdctCase cCompareNamedRuleOnly(
        "harness_compare_test", "compare.named_rule_only", sg::test::failures);
    check(named->entries.size() == 1,
          "one named rule answers one entry (FR-034)");
    entryAt(named,
            0,
            "a",
            "time@median:lower:20%",
            sg::CompareState::OK,
            "a named rule replaces the default (FR-034)");
    check(named->passed, "the verdict follows the named rule (FR-044)");
  }
}

// FR-004, FR-005: the one parse call answers the fields a library caller
// compares with, and a text it cannot read answers one line naming the field
// of the fault and the text read.
auto aLibraryRuleCarriesItsParsedFieldsIntoTheComparison() -> void
{
  constexpr auto kText = "time@max:lower:5%,abs=5:second";
  const auto parsed = sg::parseCompareRule(kText);
  if (!parsed.has_value()) {
    fail("a rule with both thresholds and a filter parses (FR-022, FR-023, "
         "FR-024)");
    return;
  }
  {
    sg::test::RdctCase cCompareParseFields(
        "harness_compare_test", "compare.parse_fields", sg::test::failures);
    check(parsed->text == kText,
          "the rule keeps the text the call read (D-08)");
  }
  {
    sg::test::RdctCase cCompareRuleFields(
        "harness_compare_test", "compare.rule_fields", sg::test::failures);
    check(parsed->valueName == "time",
          "the value name is time (SG-HARN-REPORTING-097)");
    const auto higherRule =
        sg::parseCompareRule("counter:cache\\:misses@mean:higher:2%");
    check(higherRule.has_value()
              && higherRule->direction == sg::Direction::HIGHER_IS_BETTER,
          "the direction word answers HIGHER_IS_BETTER "
          "(SG-HARN-REPORTING-097)");
    check(higherRule.has_value() && higherRule->filter.empty(),
          "the rule wrote no filter (SG-HARN-REPORTING-097)");
    check(
        parsed->direction == sg::Direction::LOWER_IS_BETTER,
        "the direction word answers LOWER_IS_BETTER " "(SG-HARN-REPORTING-"
                                                      "097)");
  }
  {
    sg::test::RdctCase cCompareThresholdForms(
        "harness_compare_test", "compare.threshold_forms", sg::test::failures);
    check(parsed->relativeThreshold
              && sameValue(*parsed->relativeThreshold, 0.05),
          "the percent answers the fraction 0.05 (FR-022)");
    check(
        parsed->absoluteThreshold && sameValue(*parsed->absoluteThreshold, 5.0),
        "the abs= marker answers 5 in the stored unit (FR-023, spec D-22)");
    const auto relativeRule =
        sg::parseCompareRule("counter:cache\\:misses@mean:higher:2%");
    check(relativeRule.has_value() && relativeRule->relativeThreshold
              && sameValue(*relativeRule->relativeThreshold, 0.02),
          "the percent answers the fraction 0.02 (SG-HARN-REPORTING-107)");
    check(relativeRule.has_value() && !relativeRule->absoluteThreshold,
          "the rule wrote no abs= threshold (SG-HARN-REPORTING-107)");
  }
  {
    sg::test::RdctCase cComparePrefixFirst(
        "harness_compare_test", "compare.prefix_first", sg::test::failures);
    check(parsed->filter == "second",
          "the filter holds the text after the threshold field (FR-024)");
  }

  const auto baseline =
      makeReport({measured("first", 100.0), measured("second", 100.0)});
  const auto contender =
      makeReport({measured("first", 100.0), measured("second", 104.0)});
  const auto answer = libraryCall(baseline, contender, {*parsed}, false);
  if (!answer.has_value()) {
    fail("the parsed rule compares the pair (FR-004)");
    return;
  }
  check(answer->entries.size() == 1,
        "the rule filter scopes the pair to one benchmark (FR-024)");
  if (answer->entries.size() != 1) {
    return;
  }
  const sg::CompareEntry& entry = answer->entries.front();
  check(entry.name == "second" && entry.ruleText == kText
            && entry.state == sg::CompareState::OK,
        "the filtered entry names the matched benchmark and carries the whole "
        "rule text (FR-024, D-08)");
  check(entry.baseline && sameValue(*entry.baseline, 100.0)
            && entry.contender && sameValue(*entry.contender, 104.0)
            && entry.changePercent && sameValue(*entry.changePercent, 4.0)
            && entry.changeAbsolute && sameValue(*entry.changeAbsolute, 4.0),
        "the parsed thresholds read the pair under the rule's own aggregate "
        "(FR-017, FR-030)");
  check(answer->passed,
        "a change under both thresholds passes (FR-028, FR-044)");

  const auto bad = sg::parseCompareRule("time@median:lower:5%,abs");
  {
    sg::test::RdctCase cCompareParseError(
        "harness_compare_test", "compare.parse_error", sg::test::failures);
    check(!bad.has_value()
            && faultNames(bad.error(), "time@median:lower:5%,abs", "threshold")
            && bad.error().find('\n') == std::string::npos,
        "a rule text the parse cannot read answers one line naming the "
        "threshold field and the text read (FR-005)");
  }
}

// FR-002, FR-024, FR-034: a rule whose filter admits one benchmark stands
// beside a rule that admits the whole pair, so the entry list holds three
// rows and each carries the text of the rule that answered it.
auto aFilteredRuleBesideAnUnfilteredRuleAnswersItsOwnRows() -> void
{
  const auto baseline =
      makeReport({measured("bmGate", 100.0), measured("bmGateFit", 200.0)});
  const auto contender =
      makeReport({measured("bmGate", 101.0), measured("bmGateFit", 201.0)});
  const auto answer = libraryCall(
      baseline,
      contender,
      rulesOf({"time@median:lower:5%", "time@median:lower:5%:^bmGate$"}),
      false);
  if (!answer.has_value()) {
    fail("a filtered rule beside an unfiltered rule answers a comparison "
         "(FR-024, FR-034)");
    return;
  }
  check(entryOrder(*answer)
            == "bmGate time@median:lower:5%; "
               "bmGate time@median:lower:5%:^bmGate$; "
               "bmGateFit time@median:lower:5%",
        "the rules of one benchmark stand together and a filtered rule "
        "answers only the benchmark its filter admits (FR-002, FR-024)");
  check(answer->passed,
        "a change under both thresholds passes (FR-028, FR-044)");
}

// FR-051, D-08: a caller that builds a rule in code can carry a filter the
// regex library refuses, and the public call answers one fault line.
auto aHandBuiltRuleWithAnUnreadableFilterAnswersOneFault() -> void
{
  const auto baseline = makeReport({measured("first", 100.0)});
  const auto contender = makeReport({measured("first", 104.0)});
  const sg::CompareRule handBuilt {.text = "time@median:lower:5%:(",
                                   .valueName = "time",
                                   .aggregate = sg::Aggregate::MEDIAN,
                                   .direction = sg::Direction::LOWER_IS_BETTER,
                                   .relativeThreshold = 5.0,
                                   .absoluteThreshold = std::nullopt,
                                   .filter = "("};
  const auto answer = libraryCall(baseline, contender, {handBuilt}, false);
  check(!answer.has_value()
            && faultNames(answer.error(),
                          "time@median:lower:5%:(",
                          "no regular expression"),
        "a rule built in code whose filter the regex library refuses answers "
        "one fault naming the rule and the filter (FR-051, D-08)");
}

// FR-030, D-08: a rule built in code whose jitter value name the
// grammar would refuse answers the same fault the parse answers: one
// line naming the rule and the unreadable field (D-08).
auto aHandBuiltRuleWithAnUnreadableJitterNameFaults() -> void
{
  const auto baseline = makeReport({measured("first", 100.0)});
  const auto contender = makeReport({measured("first", 104.0)});
  const sg::CompareRule handBuilt {.text = "jitter:zz:p99Ns:lower:abs=1",
                                   .valueName = "jitter:zz:p99Ns",
                                   .aggregate = std::nullopt,
                                   .direction = sg::Direction::LOWER_IS_BETTER,
                                   .relativeThreshold = 1.0,
                                   .absoluteThreshold = 1.0,
                                   .filter = ""};
  const auto answer = libraryCall(baseline, contender, {handBuilt}, false);
  check(!answer.has_value()
            && faultNames(answer.error(),
                          "jitter:zz:p99Ns:lower:abs=1",
                          "zz"),
        "a rule built in code whose jitter name the grammar refuses answers "
        "one fault naming the rule and the cpu token (FR-030, D-08)");
}

// FR-008, FR-009, SC-003: a name that stands at the start of another name
// pairs with nothing, so the pair answers one REMOVED row beside one ADDED
// row.
auto aPrefixOfAnotherNamePairsWithNothing() -> void
{
  const auto baseline =
      makeReport({measured("bmGate/8", 100.0), measured("bmGate/16", 100.0)});
  const auto contender =
      makeReport({measured("bmGate/8", 100.0), measured("bmGate/80", 100.0)});
  const auto answer = libraryCall(
      baseline, contender, rulesOf({"time@median:lower:5%"}), false);
  if (!answer.has_value()) {
    fail("a pair of prefix-sharing names answers a comparison (FR-008)");
    return;
  }
  check(entryOrder(*answer)
            == "bmGate/8 time@median:lower:5%; bmGate/16 "
               "time@median:lower:5%; bmGate/80 time@median:lower:5%",
        "a name that stands at the start of another name pairs with nothing, "
        "so the shared name answers one row and the two others answer one "
        "each (FR-008, FR-010, SC-003)");
  check(answer->entries.size() == 3
            && answer->entries[1].state == sg::CompareState::REMOVED
            && answer->entries[2].state == sg::CompareState::ADDED,
        "the name one report holds alone answers its own state word (FR-009, "
        "FR-010)");
  check(answer->entries.size() == 3 && carriesNoValues(answer->entries[1])
            && carriesNoValues(answer->entries[2]),
        "the two rows carry no values (E-02, FR-009)");
}

// FR-003, FR-035: a rule that would answer rows stands beside a rule whose
// value no report of the pair carries, and the call answers one fault.
auto aValidRuleBesideAFaultyRuleAnswersOneFault() -> void
{
  const auto baseline = makeReport({measured("first", 100.0)});
  const auto contender = makeReport({measured("first", 104.0)});
  const auto answer =
      libraryCall(baseline,
                  contender,
                  rulesOf({"time@median:lower:5%", "counter:bytes:lower:5%"}),
                  false);
  check(!answer.has_value()
            && faultNames(answer.error(),
                          "counter:bytes:lower:5%",
                          "first"),
        "a rule whose value a report lacks answers one fault naming the rule "
        "and the benchmark, and no entry reaches the caller (FR-003, FR-035, "
        "FR-036)");
}

auto tableShapesCapture() -> std::string
{
  auto base = makeResult();
  base.name = "a";
  base.statisticValues = {
      sg::StatisticValue {"peak", sg::StatUnit::TIME, 33.0},
      sg::StatisticValue {"share", sg::StatUnit::PERCENTAGE, 4.0}};
  static_cast<void>(addRow(base, sg::RowKind::REPETITION, 1000.0, 100.0));
  auto other = makeResult();
  other.name = "b";
  other.timeUnit = static_cast<sg::TimeUnit>(42);
  static_cast<void>(addRow(other, sg::RowKind::REPETITION, 1000.0, 100.0));

  sg::ReportData baseline;
  baseline.results = {base, other};
  sg::ReportData contender;
  contender.results = {measured("a", 103.0), measured("new", 300.0)};

  // One entry: with `value` the cells print scaled numbers, without it
  // the table prints `n/a`.
  const auto entryOf = [](const char* name,
                          const char* ruleText,
                          const sg::CompareState state = sg::CompareState::OK,
                          const double value = 0.0) -> sg::CompareEntry
  {
    auto entry = sg::CompareEntry {};
    entry.name = name;
    entry.ruleText = ruleText;
    entry.state = state;
    if (value > 0.0) {
      entry.baseline = value;
      entry.contender = value + 3.0;
      entry.changePercent = 3.0;
      entry.changeAbsolute = 3.0;
    }
    return entry;
  };
  const sg::CompareResult comparison {
      {entryOf("a", "time@median:lower:5%", sg::CompareState::OK, 100.0),
       entryOf("a", "counter:bytes:lower:5%", sg::CompareState::OK, 7.0),
       entryOf("a", "stat:peak:lower:5%", sg::CompareState::OK, 30.0),
       entryOf("a", "stat:share:higher:5%", sg::CompareState::OK, 30.0),
       entryOf("a", "stat:missing:lower:5%", sg::CompareState::OK, 30.0),
       entryOf("a", "p50:lower:5%", sg::CompareState::OK, 30.0),
       entryOf("a", "real_time:lower:5%", sg::CompareState::OK, 100.0),
       entryOf("a", "cpu_time:lower:5%", sg::CompareState::OK, 100.0),
       entryOf("new", "time@median:lower:5%", sg::CompareState::ADDED),
       entryOf("gone", "counter:x:lower:5%", sg::CompareState::REMOVED),
       entryOf("b", "garbage", sg::CompareState::SKIPPED),
       entryOf("b",
               "time@median:lower:5%",
               static_cast<sg::CompareState>(42),
               100.0)},
      true};

  constexpr const char* const kTableCapture =
      "harness_compare_table_capture.txt";
  const int savedOut = dup(STDOUT_FILENO);
  if (std::freopen(kTableCapture, "w", stdout) == nullptr) {
    fail("the table capture opens");
    return {};
  }
  sg::detail::printCompareTable(
      comparison, baseline, contender, "base.json", "contender.json");
  std::fflush(stdout);
  if (dup2(savedOut, STDOUT_FILENO) < 0) {
    fail("the table capture closes");
    return {};
  }
  close(savedOut);
  return sg::test::readText(kTableCapture);
}

// FR-055: the three divisors of the unit a report declares scale the value
// cells and the absolute change of the table.
auto theTableScalesEveryDeclaredUnit() -> void
{
  const auto entryOf = [](const double value,
                          const double change) -> sg::CompareEntry
  {
    auto entry = sg::CompareEntry {};
    entry.name = "a";
    entry.ruleText = "time@median:lower:5%";
    entry.state = sg::CompareState::OK;
    entry.baseline = value;
    entry.contender = value + change;
    entry.changePercent = 0.3;
    entry.changeAbsolute = change;
    return entry;
  };
  const auto measuredWithUnit =
      [](const char* name, const sg::TimeUnit unit) -> sg::BenchmarkResult
  {
    auto result = measured(name, 1000.0);
    result.timeUnit = unit;
    return result;
  };
  constexpr const char* const kScaleCapture =
      "harness_compare_scale_capture.txt";
  const int savedOut = dup(STDOUT_FILENO);
  if (std::freopen(kScaleCapture, "w", stdout) == nullptr) {
    fail("the scale capture opens");
    return;
  }
  for (const sg::TimeUnit unit : {sg::TimeUnit::MICROSECONDS,
                                  sg::TimeUnit::MILLISECONDS,
                                  sg::TimeUnit::SECONDS})
  {
    const double divisor = unit == sg::TimeUnit::MICROSECONDS
        ? 1'000.0
        : (unit == sg::TimeUnit::MILLISECONDS ? 1'000'000.0 : 1'000'000'000.0);
    sg::ReportData baseline;
    baseline.results = {measuredWithUnit("a", unit)};
    sg::ReportData contender;
    contender.results = {measuredWithUnit("a", unit)};
    const sg::CompareResult comparison {{entryOf(divisor, divisor * 0.003)},
                                        true};
    sg::detail::printCompareTable(
        comparison, baseline, contender, "base.json", "contender.json");
  }
  std::fflush(stdout);
  if (dup2(savedOut, STDOUT_FILENO) < 0) {
    fail("the scale capture closes");
    return;
  }
  close(savedOut);
  const std::string printed = sg::test::readText(kScaleCapture);
  const std::string shapes = tableShapesCapture();
  const auto lineWithShapes =
      [&shapes](const std::string& needle) -> std::string
  {
    const std::size_t at = shapes.find(needle);
    if (at == std::string::npos) {
      return {};
    }
    const std::size_t end = shapes.find('\n', at);
    return shapes.substr(at, end - at);
  };
  {
    sg::test::RdctCase cCompareTableUnits(
        "harness_compare_test", "compare.table_units", sg::test::failures);
    check(printed.find("1.000 us") != std::string::npos
            && printed.find("+0.003 us") != std::string::npos
            && printed.find("1.000 ms") != std::string::npos
            && printed.find("+0.003 ms") != std::string::npos
            && printed.find("1.000 s") != std::string::npos
            && printed.find("+0.003 s") != std::string::npos,
        "the table divides the value cells and the absolute change by the "
        "unit the baseline declares (FR-055)");
    check(printed.find(" ns") == std::string::npos,
          "a declared unit replaces the nanosecond label (FR-055)");
    check(lineWithShapes("stat:peak").find("ns") != std::string::npos
              && lineWithShapes("stat:share").find("ns") == std::string::npos,
          "a statistic of the time unit prints scaled and one of another "
          "unit prints unscaled (SG-HARN-REPORTING-140)");
    check(lineWithShapes("counter:bytes").find("ns") == std::string::npos
              && lineWithShapes("real_time").find("ns") != std::string::npos
              && lineWithShapes("cpu_time").find("ns") != std::string::npos,
          "a counter column prints unscaled and the two named time columns "
          "print scaled (SG-HARN-REPORTING-140)");
    check(lineWithShapes("garbage").find("n/a") != std::string::npos,
          "a rule text the parse refuses prints its cells with no unit "
          "(SG-HARN-REPORTING-140)");
    check(shapes.find("42") == std::string::npos
              && lineWithShapes("time@median:lower:5%").find("ns")
                     != std::string::npos,
          "a time unit outside the four prints under the nanosecond guard "
          "(SG-HARN-REPORTING-140)");
  }
}

// T055: the grammar corners the fault table had not reached. A percentile
// name whose point does not read answers the value-name fault through
// each of the four ways the number test refuses: no text at all, a first
// character that is no digit, a spelling `std::from_chars` reads whole
// but the grammar does not allow, and a magnitude it refuses outright. A
// prefix that names nothing, a name outside the seven, an unreadable
// threshold in each shape, a rule that stops before the direction word
// and before the threshold field, and a backslash at the end of a label
// or before a plain character answer their own faults (FR-004, FR-005,
// FR-013, FR-018, FR-019, FR-022, FR-023, FR-024).
//
// T057 adds the two rows of `contracts/topdown-rule.md`: the top-down prefix
// that names nothing, and a written aggregate on a node that carries one value
// (FR-037, FR-018).
auto theGrammarFaultsEveryUnreadableCorner() -> void
{
  faulted(
      "p:", "value name", "a percentile name with no point faults (FR-018)");
  faulted("px:lower:5%",
          "value name",
          "a percentile name whose point is no number faults (FR-018)");
  faulted("p1e5:lower:5%",
          "value name",
          "a percentile point the grammar does not allow faults (FR-023)");
  faulted("p1e400:lower:5%",
          "value name",
          "a percentile point no number reads faults (FR-023)");
  faulted("p9e999:lower:5%",
          "value name",
          "a percentile point past the range of a double faults (FR-023)");
  faulted("p5x:lower:5%",
          "value name",
          "a percentile point with text after the digits faults (FR-023)");
  faulted(
      "p99999999999999999999999999999999999999999999999999999999999999999999999"
      "999999999999999999999999999999999999999999999999999999999999999999999999"
      "999999999999999999999999999999999999999999999999999999999999999999999999"
      "999999999999999999999999999999999999999999999999999999999999999999999999"
      "999999999999999999999999999999999999999999999999999999999999999999999999"
      "99999999999999999999999999999999999999999:lower:5%",
      "value name",
      "a percentile point past every double faults (FR-023)");
  faulted("counter::lower:5%",
          "value name",
          "a prefix that names nothing faults (FR-015)");
  faulted("topdown:",
          "value name",
          "the top-down prefix that names nothing faults (FR-037, FR-015)");
  faultTextIs("topdown:",
              "the value name of the rule 'topdown:' is not readable: the "
              "'topdown:' prefix names nothing",
              "that line names the prefix it refuses (FR-037)");
  faulted("topdown:backend_bound@median:lower:5%",
          "aggregate",
          "a written aggregate on a top-down node faults (FR-037, FR-018)");
  faultTextIs("topdown:backend_bound@median:lower:5%",
              "the aggregate of the rule "
              "'topdown:backend_bound@median:lower:5%' is not readable: this "
              "value carries one value and takes no aggregate",
              "that line names the one value a node carries (FR-018)");
  faulted(
      "foo:lower:5%", "value name", "a name outside the seven faults (FR-013)");
  faulted("time@median:lower:x%",
          "threshold",
          "a percent with no number faults (FR-022)");
  faulted("time@median:lower:5x%",
          "threshold",
          "a percent number followed by a stray character faults (FR-023)");
  faulted("time@median:lower:1e400%",
          "threshold",
          "a percent past the range of a double faults (FR-022)");
  faulted("time@median:lower::",
          "threshold",
          "an empty threshold field faults (FR-022)");
  faulted("time@median:lower:5%,abs=1,2",
          "threshold",
          "two commas in the threshold field fault (FR-023, D-07)");
  faulted("time@median:lower",
          "threshold",
          "a rule that stops before the threshold field faults (FR-022)");
  faulted("time",
          "direction",
          "a rule that stops before the direction word faults (FR-012)");
  faulted("counter:ab\\", "direction",
          "a backslash at the end of a label stands inside it and the "
          "missing direction faults (FR-019, FR-012)");
}

// T055: the three accepted shapes the parse table had not carried: the
// default aggregate with no `@`, an empty filter after the last colon,
// and a backslash before a character that stands in no escape pair, the
// backslash kept inside the label (FR-016, FR-019, FR-024).
//
// T057 adds the two rules SC-13 names, read with the dotted node name and the
// threshold whole (FR-037, SC-13).
auto theGrammarAcceptsTheRemainingShapes() -> void
{
  const auto bare = sg::parseCompareRule("time:lower:5%");
  {
    sg::test::RdctCase cCompareDefaultAggregate("harness_compare_test",
                                                "compare.default_aggregate",
                                                sg::test::failures);
    check(bare.has_value() && bare->valueName == "time"
              && bare->aggregate == sg::Aggregate::MEDIAN
              && bare->filter.empty(),
          "a rule with no aggregate suffix defaults to the median (FR-016)");
    const auto emptyFilter = sg::parseCompareRule("time@median:lower:5%:");
    check(emptyFilter.has_value() && emptyFilter->filter.empty(),
          "a rule with an empty filter field parses with an empty filter "
          "(FR-024)");
    const auto meanRule =
        sg::parseCompareRule("counter:cache\\:misses@mean:higher:2%");
    check(meanRule.has_value() && meanRule->aggregate == sg::Aggregate::MEAN,
          "the written suffix answers MEAN (SG-HARN-REPORTING-101)");
    const auto maxRule = sg::parseCompareRule("time@max:lower:5%,abs=5:second");
    check(maxRule.has_value() && maxRule->aggregate == sg::Aggregate::MAX,
          "the written suffix answers MAX (SG-HARN-REPORTING-101)");
  }
  const auto plainEscape = sg::parseCompareRule("counter:a\\xb:lower:5%");
  check(plainEscape.has_value() && plainEscape->valueName == "counter:a\\xb",
        "a backslash before a plain character stands inside the label "
        "(FR-019)");
  const auto levelOne =
      sg::parseCompareRule("topdown:backend_bound:higher:abs=5");
  check(levelOne.has_value() && levelOne->valueName == "topdown:backend_bound"
            && levelOne->direction == sg::Direction::HIGHER_IS_BETTER
            && !levelOne->aggregate.has_value()
            && !levelOne->relativeThreshold.has_value()
            && levelOne->absoluteThreshold.has_value()
            && sameValue(*levelOne->absoluteThreshold, 5.0),
        "the level-1 rule names its node whole, takes no aggregate, and reads "
        "the abs= bound (FR-037, FR-023, SC-13)");
  const auto deeper =
      sg::parseCompareRule("topdown:intel.tma_l1_bound:lower:10%");
  check(deeper.has_value()
            && deeper->valueName == "topdown:intel.tma_l1_bound"
            && deeper->direction == sg::Direction::LOWER_IS_BETTER
            && !deeper->aggregate.has_value()
            && !deeper->absoluteThreshold.has_value()
            && deeper->relativeThreshold.has_value()
            && sameValue(*deeper->relativeThreshold, 0.1),
        "the dotted node name reads whole through one split, and the percent "
        "reads as a fraction (FR-037, FR-022, SC-13)");
}

// T055: the value sites no earlier case reached: the primary fold of a
// row answering a gap state, a metric label the result does not carry, a
// hand-built name outside the seven forms, a percentile name with no
// readable point, a row that carries no percentile columns at all, and a
// percentile column shorter than the point list the result declares
// (FR-013, FR-014, FR-036, FR-038).
auto theUnreadableValueSitesAnswerNothing() -> void
{
  auto gap = makeResult();
  auto& gapRow = addRow(gap, sg::RowKind::REPETITION, 1000.0, 250.0);
  gapRow.timeAvailability = sg::counters::Availability::GAP;
  answersNothing(
      gap,
      "time",
      kMedian,
      "the primary fold answering a gap state answers no value " "(FR-036)");

  auto plain = makeResult();
  plain.metricLabels = {"work"};
  static_cast<void>(addRow(plain, sg::RowKind::REPETITION, 1000.0, 250.0));
  answersNothing(
      plain,
      "metric:nosuch",
      std::nullopt,
      "a metric label the result does not carry answers no " "value (FR-036)");
  answersNothing(
      plain,
      "px",
      std::nullopt,
      "a percentile name with no readable point answers no " "value (FR-014)");
  answersNothing(plain,
                 "median",
                 std::nullopt,
                 "a name outside the seven forms answers no value " "(FR-013)");

  auto noColumns = makeResult();
  noColumns.percentilePoints = {50.0};
  static_cast<void>(addRow(noColumns, sg::RowKind::REPETITION, 1000.0, 250.0));
  answersNothing(
      noColumns,
      "p50",
      std::nullopt,
      "a row that carries no percentile columns answers no " "cell (FR-038)");

  auto thin = makeResult();
  thin.percentilePoints = {50.0, 99.0};
  auto& thinRow = addRow(thin, sg::RowKind::REPETITION, 1000.0, 250.0);
  thinRow.percentiles = {{sg::PercentileValue {true, 240.0}}};
  answersNothing(thin, "p99", std::nullopt,
                 "a percentile column shorter than the point list answers "
                 "no cell (FR-038)");
}

// T055: the guard reads no account for a result that holds no readable
// row, reads no running ratio for a metric label the result does not
// carry, and joins every condition that fired into one reason with one
// separator (FR-044, FR-046, SC-006).
auto theGuardAnswersTheNoRowTheAbsentLabelAndTheJoin() -> void
{
  check(!sg::detail::noiseGuard(ruleOf("time@median:lower:5%"),
                                fitResult("a"),
                                fitResult("a"),
                                nullptr,
                                nullptr)
             .has_value(),
        "a result with no readable row guards nothing (FR-046)");

  auto noLabels = measured("a", 100.0);
  check(!sg::detail::noiseGuard(ruleOf("metric:work:lower:5%"), noLabels,
                                noLabels, nullptr, nullptr)
             .has_value(),
        "a metric label the result does not carry guards no running ratio "
        "(FR-043, FR-046)");

  const sg::NoiseWarning warning {3, 16, true};
  const auto joined = sg::detail::noiseGuard(ruleOf("time@median:lower:5%"),
                                             recorded("a", 100.0, 0.2, 1.0),
                                             recorded("a", 100.0, 0.0, 1.0),
                                             &warning,
                                             nullptr);
  check(joined.has_value() && joined->find("; ") != std::string::npos
            && joined->find("noise warning") != std::string::npos
            && joined->find("coefficient of variation") != std::string::npos,
        "a carried warning and a coefficient of variation over the "
        "relative threshold join into one reason (SC-006)");
}

// T055: strict stands over the verdict, and a row that carries one stays
// untouched: a clean pair under strict answers a passing verdict, the other
// side of the flip that turns a NOISY row into a failure (FR-044, FR-045).
auto strictStandsOffForARowThatCarriesAVerdict() -> void
{
  const auto answer =
      sg::detail::compareReportValues(makeReport({measured("a", 100.0)}),
                                      makeReport({measured("a", 100.0)}),
                                      rulesOf({"time@median:lower:5%"}),
                                      true);
  check(answer.has_value() && answer->passed && answer->entries.size() == 1
            && answer->entries.front().state == sg::CompareState::OK,
        "strict over a clean pair answers a passing verdict (FR-045)");
}

// T055: the batch filter drops the results the pattern misses and moves
// the four position-indexed lists together, the shape only a drop before
// a kept entry reaches (D-12, FR-050).
auto theBatchFilterDropsAndMovesTheLists() -> void
{
  sg::ReportData report;
  report.results = {measured("keep", 100.0),
                    measured("drop", 100.0),
                    measured("keep2", 100.0)};
  report.rowRaw.resize(3);
  report.contextRaw.resize(3);
  report.noiseWarnings.resize(3);
  report.noiseWarnings[2] = sg::NoiseWarning {1, 2, true};
  sg::detail::applyBatchFilter(report, std::regex("keep"));
  check(report.results.size() == 2 && report.results[0].name == "keep"
            && report.results[1].name == "keep2" && report.rowRaw.size() == 2
            && report.contextRaw.size() == 2 && report.noiseWarnings.size() == 2
            && report.noiseWarnings[1].has_value(),
        "the filter keeps a leading match in place, drops the missed result "
        "and moves the later kept entry and its warning into place (D-12, "
        "FR-050)");
}

// T055: the table shapes no fixture pair reached: a name only the
// contender holds, a name neither report holds, a statistic printed in
// its own unit and one printed unscaled, a statistic the report does not
// carry, a percentile cell, a rule text that does not parse, a state
// word outside the seven and a time unit outside the four (FR-053 to
// FR-056).
auto theTablePrintsTheShapesNoFixtureCarries() -> void
{
  const std::string printed = tableShapesCapture();

  std::size_t rows = 0;
  for (const char* needle : {"time@median:lower:5%",
                             "counter:bytes:lower:5%",
                             "stat:peak:lower:5%",
                             "stat:share:higher:5%",
                             "stat:missing:lower:5%",
                             "p50:lower:5%",
                             "real_time:lower:5%",
                             "cpu_time:lower:5%",
                             "counter:x:lower:5%",
                             "garbage"})
  {
    if (printed.find(needle) == std::string::npos) {
      fail(needle);
      return;
    }
  }
  for (const char line : printed) {
    rows += line == '\n';
  }
  const auto lineWith = [&printed](const std::string& needle) -> std::string
  {
    const std::size_t at = printed.find(needle);
    if (at == std::string::npos) {
      return {};
    }
    const std::size_t end = printed.find('\n', at);
    return printed.substr(at, end - at);
  };
  {
    sg::test::RdctCase cCompareTableRows(
        "harness_compare_test", "compare.table_rows", sg::test::failures);
    check(rows == 15,
          "the table prints one row per entry under the three header lines "
          "(FR-053)");
    const std::string row = lineWith("100.000 ns");
    check(!row.empty() && row.find("103.000 ns") != std::string::npos
              && row.find("+3.000%") != std::string::npos
              && row.find("OK") != std::string::npos,
          "the row carries both values, the change and the state (FR-053)");
  }
  {
    sg::test::RdctCase cCompareTableStates(
        "harness_compare_test", "compare.table_states", sg::test::failures);
    check(printed.find("unknown") != std::string::npos,
          "a state word outside the seven prints the guard's word, so the "
          "seven words are the only state words the table carries (FR-054)");
  }
}

// specs/024 FR-038: the pass disclosure stands on the entry, beside the method
// that collected the values a rule reads. It names no value and no rule, so
// two runs answer the same rows and the same verdict whether they disclose
// three passes or none: the comparison of specs/026 reads a document that
// carries the fields and one written before them (FR-038, FR-051, FR-054).
auto thePassDisclosureStaysOutOfTheComparison() -> void
{
  auto quiet = measured("bm", 100.0);
  auto passes = measured("bm", 100.0);
  passes.metricMethod = sg::MetricMethod::PASSES;
  passes.passCount = 3;
  passes.passSpread = sg::detail::passSpread({100.0, 104.0, 118.0});

  const auto cleared =
      compared(makeReport({quiet}),
               makeReport({quiet}),
               rulesOf({"time@median:lower:5%", "real_time:lower:5%"}),
               false);
  const auto disclosed =
      compared(makeReport({passes}),
               makeReport({passes}),
               rulesOf({"time@median:lower:5%", "real_time:lower:5%"}),
               false);
  if (!cleared.has_value() || !disclosed.has_value()) {
    std::printf("  %s\n",
                cleared.has_value() ? disclosed.error().c_str()
                                    : cleared.error().c_str());
    fail("two reports that disclose their passes stop the comparison");
    return;
  }
  check(disclosed->passed == cleared->passed
            && disclosed->entries.size() == cleared->entries.size(),
        "the pass disclosure moves no verdict and adds no row (FR-038)");
  for (std::size_t index = 0; index < disclosed->entries.size(); ++index) {
    const sg::CompareEntry& one = disclosed->entries[index];
    const sg::CompareEntry& other = cleared->entries[index];
    check(one.name == other.name && one.ruleText == other.ruleText
              && one.state == other.state && one.baseline == other.baseline
              && one.contender == other.contender
              && one.changePercent == other.changePercent
              && one.changeAbsolute == other.changeAbsolute,
          "the row of a multi-pass run answers the row of the same run with "
          "the disclosure cleared (FR-038, FR-054)");
  }
}

// specs/048 T032, FR-025, FR-028: one probe fold of these cases carries
// the three attribution figures beside the standing stats.
auto attributionFold(const std::uint32_t cpu,
                     const std::optional<std::uint64_t> smiDelta,
                     const std::optional<std::uint64_t> nmiDelta,
                     const std::uint64_t smiGapCount) -> sg::JitterEntryFold
{
  sg::JitterEntryFold fold;
  fold.cpu = cpu;
  fold.stats.smiDelta = smiDelta;
  fold.stats.nmiDelta = nmiDelta;
  fold.stats.smiGapCount = smiGapCount;
  return fold;
}

// The entry of these cases with the given probe folds attached, the
// carrier the bare prefix reads (specs/027 FR-031).
auto withFolds(sg::BenchmarkResult result,
               std::vector<sg::JitterEntryFold> folds) -> sg::BenchmarkResult
{
  result.jitterFolds = std::move(folds);
  return result;
}

// One tracer cpu of a detector record, with the three figures the run
// read. A figure left absent stands for a buffer that held no detector
// line (specs/048 FR-027).
auto tracerCpu(const std::uint32_t cpu,
               const std::optional<std::uint64_t> maxGapNs,
               const std::optional<std::uint64_t> gapCount,
               const std::optional<std::uint64_t> nmiCount)
    -> sg::PrecheckTracerCpuRecord
{
  sg::PrecheckTracerCpuRecord record;
  record.cpu = cpu;
  record.maxGapNs = maxGapNs;
  record.gapCount = gapCount;
  record.nmiCount = nmiCount;
  return record;
}

// One report whose pre-check record carries the detector record of the
// given tracer cpus (specs/048 FR-028). A report left alone carries no
// pre-check at all.
auto withTracer(sg::ReportData report,
                std::vector<sg::PrecheckTracerCpuRecord> cpus) -> sg::ReportData
{
  sg::PrecheckTracerRecord tracer;
  tracer.engine = "hwlat";
  tracer.cpus = std::move(cpus);
  sg::PrecheckRecord record;
  record.tracer = std::move(tracer);
  report.precheck = std::move(record);
  return report;
}

// The value one entry carries, read against the figure the case set: the
// house rule against comparing two doubles with `==`.
auto answersValue(const std::optional<double>& value, const double want) -> bool
{
  return value.has_value() && std::fabs(*value - want) <= 1e-9;
}

// FR-028, FR-030: the three attribution names resolve in the four
// standing heads, and a field outside the grown table faults with the
// count word of the 35 rows.
auto theThreeAttributionNamesResolve() -> void
{
  sg::test::RdctCase rdctCase(
      "harness_compare_test", "compare.jitter_fields", sg::test::failures);
  const std::vector<std::string> heads {
      "jitter:0:", "jitter:any:", "jitter:run:0:", "jitter:run:any:"};
  const std::vector<std::string_view> fields {
      "smiDelta", "nmiDelta", "smiGapCount"};
  for (const auto& head : heads) {
    for (const auto field : fields) {
      const std::string text = head + std::string(field) + ":lower:abs=5000";
      const auto rule = sg::parseCompareRule(text);
      check(rule.has_value() && rule->text == text
                && rule->valueName == head + std::string(field),
            "the three attribution names resolve in the four standing heads "
            "(FR-028, FR-030)");
    }
  }
  faultTextIs("jitter:any:smiDeltaX:lower:abs=5",
              "the value name of the rule 'jitter:any:smiDeltaX:lower:abs=5' "
              "is not readable: 'smiDeltaX' names none of the thirty-five "
              "jitter fields",
              "the fault of a field outside the grown table names the 35 "
              "fields (FR-028, FR-038)");
}

// FR-025, FR-028: each of the three names reads its own figure of the
// fold the bare prefix selects, and a change past the bound regresses.
auto theThreeAttributionNamesReadTheFolds() -> void
{
  const auto baseline = makeReport(
      {withFolds(measured("bmGate", 100.0), {attributionFold(0, 4, 2, 1)})});
  const auto contender = makeReport(
      {withFolds(measured("bmGate", 100.0), {attributionFold(0, 9, 2, 6)})});
  const auto answer = compared(baseline,
                               contender,
                               rulesOf({"jitter:any:smiDelta:lower:abs=1",
                                        "jitter:any:nmiDelta:lower:abs=1",
                                        "jitter:any:smiGapCount:lower:abs=1"}),
                               false);
  if (!answer.has_value()) {
    std::printf("  %s\n", answer.error().c_str());
    fail("the three attribution names read the folds of the entry (FR-025, "
         "FR-028)");
    return;
  }
  if (answer->entries.size() != 3) {
    fail("the three attribution rules answer one row each (FR-002)");
    return;
  }
  check(answer->entries[0].state == sg::CompareState::REGRESSED
            && answersValue(answer->entries[0].baseline, 4.0)
            && answersValue(answer->entries[0].contender, 9.0),
        "the SMI delta row carries the two figures of the fold (FR-025, "
        "FR-028)");
  check(answer->entries[1].state == sg::CompareState::OK
            && answersValue(answer->entries[1].baseline, 2.0)
            && answersValue(answer->entries[1].contender, 2.0),
        "the NMI delta row reads its own figure, which stands equal "
        "(FR-025, FR-028)");
  check(answer->entries[2].state == sg::CompareState::REGRESSED
            && answersValue(answer->entries[2].baseline, 1.0)
            && answersValue(answer->entries[2].contender, 6.0),
        "the SMI gap count row reads its own figure (FR-025, FR-028)");
  check(!answer->passed,
        "a change past the bound of an attribution name fails the verdict "
        "(FR-028, FR-044)");
}

// specs/027 FR-031, FR-032, specs/048 FR-028: the `run:` prefix reads the
// run record's folds for an attribution name, and the bare name reads the
// entry's own folds, which these reports leave empty.
auto theRunScopedAttributionNameReadsTheRunRecord() -> void
{
  auto baseline = makeReport({measured("bmGate", 100.0)});
  auto contender = makeReport({measured("bmGate", 100.0)});
  baseline.runJitterStats = std::vector {attributionFold(0, 4, 2, 1)};
  contender.runJitterStats = std::vector {attributionFold(0, 9, 2, 6)};
  const auto moved = compared(baseline,
                              contender,
                              rulesOf({"jitter:run:any:smiDelta:lower:abs=1"}),
                              false);
  if (!moved.has_value()) {
    std::printf("  %s\n", moved.error().c_str());
    fail("the run-scoped attribution name reads the run record (FR-031, "
         "FR-028)");
    return;
  }
  check(moved->entries.size() == 1
            && moved->entries[0].state == sg::CompareState::REGRESSED
            && answersValue(moved->entries[0].baseline, 4.0)
            && answersValue(moved->entries[0].contender, 9.0),
        "the run-scoped row carries the run record's two figures (FR-031, "
        "FR-028)");
  const auto bare = compared(
      baseline, contender, rulesOf({"jitter:any:smiDelta:lower:abs=1"}), false);
  check(!bare.has_value()
            && faultNames(bare.error(),
                          "jitter:any:smiDelta:lower:abs=1",
                          "carry no probe cpu"),
        "the bare attribution name reads the entry, which carries no fold "
        "(FR-031, FR-032)");
}

// specs/048 FR-028, specs/043 FR-032: a fold that carries no attribution
// value reads 0, the standing rule of a series field on a fold that
// carries no series, and the row answers no change.
auto anAbsentAttributionFigureReadsZero() -> void
{
  const auto baseline = makeReport(
      {withFolds(measured("bmGate", 100.0), {attributionFold(0, {}, {}, 0)})});
  const auto contender = makeReport(
      {withFolds(measured("bmGate", 100.0), {attributionFold(0, {}, {}, 0)})});
  const auto answer = compared(baseline,
                               contender,
                               rulesOf({"jitter:any:smiDelta:lower:abs=1",
                                        "jitter:any:nmiDelta:lower:abs=1"}),
                               false);
  if (!answer.has_value()) {
    std::printf("  %s\n", answer.error().c_str());
    fail("an absent attribution figure reads 0 (FR-028)");
    return;
  }
  if (answer->entries.size() != 2) {
    fail("the two absent-figure rules answer one row each (FR-002)");
    return;
  }
  check(answer->passed && answersValue(answer->entries[0].baseline, 0.0)
            && answersValue(answer->entries[0].contender, 0.0)
            && answersValue(answer->entries[1].baseline, 0.0)
            && answersValue(answer->entries[1].contender, 0.0),
        "a fold that carries no figure reads 0 for both names (FR-028)");
}

// specs/027 FR-030, D-11, specs/048 FR-028: `any` answers the largest
// figure of the probe cpus for an attribution name.
auto theWorstCpuAnswersTheLargestAttributionFigure() -> void
{
  const auto baseline = makeReport(
      {withFolds(measured("bmGate", 100.0),
                 {attributionFold(0, 4, 2, 1), attributionFold(1, 11, 2, 1)})});
  const auto contender = makeReport(
      {withFolds(measured("bmGate", 100.0), {attributionFold(0, 20, 2, 1)})});
  const auto answer = compared(
      baseline, contender, rulesOf({"jitter:any:smiDelta:lower:abs=1"}), false);
  if (!answer.has_value()) {
    std::printf("  %s\n", answer.error().c_str());
    fail("the worst cpu answers the largest attribution figure (FR-030, "
         "FR-028)");
    return;
  }
  check(answer->entries.size() == 1
            && answer->entries[0].state == sg::CompareState::REGRESSED
            && answersValue(answer->entries[0].baseline, 11.0)
            && answersValue(answer->entries[0].contender, 20.0),
        "the row carries the largest figure of the two probe cpus (FR-030, "
        "D-11, FR-028)");
}

// specs/048 FR-028: the three detector names resolve in both heads, and
// the three refusals name the head, the cpu token and the aggregate a
// single value takes nowhere.
auto theThreeDetectorNamesResolve() -> void
{
  sg::test::RdctCase rdctCase(
      "harness_compare_test", "compare.hwlat_fields", sg::test::failures);

  struct Case
  {
    const char* text;
    const char* valueName;
  };

  for (const Case item :
       {Case {"hwlat:any:maxGapNs:lower:abs=5", "hwlat:any:maxGapNs"},
        Case {"hwlat:2:gapCount:higher:abs=5", "hwlat:2:gapCount"},
        Case {"hwlat:0:nmiCount:lower:5%", "hwlat:0:nmiCount"},
        Case {"hwlat:any:nmiCount:lower:5%:^bmGate$", "hwlat:any:nmiCount"}})
  {
    const auto rule = sg::parseCompareRule(item.text);
    check(rule.has_value() && rule->text == item.text
              && rule->valueName == item.valueName
              && !rule->aggregate.has_value(),
          "the detector name resolves in its head and carries no aggregate "
          "(FR-028)");
  }
  faultTextIs("hwlat:any:gapCounts:lower:abs=5",
              "the value name of the rule 'hwlat:any:gapCounts:lower:abs=5' "
              "is not readable: 'gapCounts' names none of the three hwlat "
              "figures",
              "the fault of a figure outside the three names the three "
              "(FR-028)");
  faultTextIs("hwlat:x:maxGapNs:lower:abs=5",
              "the value name of the rule 'hwlat:x:maxGapNs:lower:abs=5' is "
              "not readable: 'x' is neither an index nor 'any'",
              "the fault of a cpu token outside the grammar names the token "
              "(FR-028, FR-030)");
  faultTextIs("hwlat:any:maxGapNs@mean:lower:abs=5",
              "the aggregate of the rule 'hwlat:any:maxGapNs@mean:lower:abs=5' "
              "is not readable: this value carries one value and takes no "
              "aggregate",
              "a written aggregate on a detector name faults (FR-028, D-21)");
}

// T090, FR-028, FR-030: the four shapes a detector name carries apart from
// its grammar. A cpu part that stands empty faults on the empty token, the
// word with nothing behind it reaches no detector grammar at all, the word
// behind one blank reaches the standing suffix read, and the word behind an
// aggregate marker reaches it the same way, because the name read ends at the
// marker. The row of the names that resolve stands above this one as its
// control.
auto theDetectorNameWithoutItsPartsFaults() -> void
{
  faultTextIs("hwlat::maxGapNs:lower:abs=5",
              "the value name of the rule 'hwlat::maxGapNs:lower:abs=5' is "
              "not readable: '' is neither an index nor 'any'",
              "the fault of an empty cpu token names the token it found "
              "(T090, FR-028, FR-030)");
  faultTextIs("hwlat",
              "the value name of the rule 'hwlat' is not readable: 'hwlat' is "
              "not a value the report carries",
              "the word with nothing behind it faults on the missing "
              "comparison (T090, FR-004, FR-028)");
  faultTextIs("hwlat lower:abs=5",
              "the value name of the rule 'hwlat lower:abs=5' is not readable: "
              "'hwlat lower' is not a value the report carries",
              "the word behind one blank faults on the standing suffix read "
              "(T090, FR-004, FR-028)");
  faultTextIs("hwlat@median:lower:abs=5",
              "the value name of the rule 'hwlat@median:lower:abs=5' is not "
              "readable: 'hwlat' is not a value the report carries",
              "the word behind an aggregate marker faults on the same name read "
              "(T090, FR-004, FR-028)");
}

// specs/048 FR-028: the detector name reads the tracer record of the
// pre-check. `any` answers the largest figure of the tracer cpus, and a
// named cpu answers its own figure.
auto theDetectorRuleReadsTheTracerRecord() -> void
{
  const auto baseline =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, 100, 3, 1), tracerCpu(1, 250, 7, 2)});
  const auto contender =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, 100, 3, 1), tracerCpu(1, 400, 7, 2)});
  const auto answer = compared(baseline,
                               contender,
                               rulesOf({"hwlat:any:maxGapNs:lower:abs=1",
                                        "hwlat:0:gapCount:lower:abs=1"}),
                               false);
  if (!answer.has_value()) {
    std::printf("  %s\n", answer.error().c_str());
    fail("the detector name reads the tracer record of the pre-check "
         "(FR-028)");
    return;
  }
  if (answer->entries.size() != 2) {
    fail("the two detector rules answer one row each (FR-002)");
    return;
  }
  check(answer->entries[0].state == sg::CompareState::REGRESSED
            && answersValue(answer->entries[0].baseline, 250.0)
            && answersValue(answer->entries[0].contender, 400.0),
        "the largest gap of the tracer cpus rides the row of `any` (FR-028, "
        "D-11)");
  check(answer->entries[1].state == sg::CompareState::OK
            && answersValue(answer->entries[1].baseline, 3.0)
            && answersValue(answer->entries[1].contender, 3.0),
        "the named tracer cpu answers its own gap count (FR-028)");
  check(!answer->passed,
        "a detector figure past the bound fails the verdict (FR-028, FR-044)");
}

// specs/048 FR-028, specs/027 FR-032: a cpu the tracer record does not
// carry, and a report that carries no tracer record, are the standing
// absence shape: one fault naming the rule and the report it looked in.
auto aDetectorNameTheTracerRecordLacksFaults() -> void
{
  const auto baseline =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, 100, 3, 1), tracerCpu(1, 250, 7, 2)});
  const auto absentCpu = compared(
      baseline, baseline, rulesOf({"hwlat:9:nmiCount:lower:abs=1"}), false);
  check(!absentCpu.has_value()
            && faultNames(absentCpu.error(),
                          "hwlat:9:nmiCount:lower:abs=1",
                          "names cpu 9")
            && faultNames(absentCpu.error(),
                          "hwlat:9:nmiCount:lower:abs=1",
                          "baseline report does not carry it"),
        "a tracer cpu the record does not carry faults with the cpu and the "
        "report (FR-028, FR-032)");
  const auto plain = makeReport({measured("bmGate", 100.0)});
  const auto noRecord = compared(
      baseline, plain, rulesOf({"hwlat:any:maxGapNs:lower:abs=1"}), false);
  check(!noRecord.has_value()
            && faultNames(noRecord.error(),
                          "hwlat:any:maxGapNs:lower:abs=1",
                          "contender report carries no tracer record"),
        "a report that carries no tracer record faults with the rule and the "
        "report (FR-028, FR-032)");
  auto stripped = makeReport({measured("bmGate", 100.0)});
  stripped.precheck = sg::PrecheckRecord {};
  const auto noTracer = compared(
      baseline, stripped, rulesOf({"hwlat:any:maxGapNs:lower:abs=1"}), false);
  check(!noTracer.has_value()
            && faultNames(noTracer.error(),
                          "hwlat:any:maxGapNs:lower:abs=1",
                          "contender report carries no tracer record"),
        "a pre-check record that carries no tracer record faults the same way "
        "(T090, FR-028, FR-032)");
}

// specs/048 FR-027, FR-028, contracts/rule-names.md: a tracer cpu whose
// buffer held no detector line carries no figure, and the comparison reads 0
// for it, the standing rule of a fold that carries no value. The run gains no
// status for an absent figure, so each row below answers a value where the
// standing missing-value shape would have answered a fault line.
auto anAbsentDetectorFigureReadsZero() -> void
{
  const auto baseline =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, 100, 3, 1), tracerCpu(1, 250, 7, 2)});
  const auto contender =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, {}, 3, 1), tracerCpu(1, {}, 7, 2)});
  const auto named = compared(
      baseline, contender, rulesOf({"hwlat:0:maxGapNs:lower:abs=1"}), false);
  {
    sg::test::RdctCase cCompareAbsentDetector(
        "harness_compare_test", "compare.absent_detector", sg::test::failures);
    check(named.has_value() && named->entries.size() == 1
              && answersValue(named->entries[0].baseline, 100.0)
              && answersValue(named->entries[0].contender, 0.0),
          "a named tracer cpu whose figure stands absent reads 0 (FR-027, "
          "FR-028)");
    const auto worst = compared(baseline,
                                contender,
                                rulesOf({"hwlat:any:maxGapNs:higher:abs=1"}),
                                false);
    check(worst.has_value() && worst->entries.size() == 1
              && answersValue(worst->entries[0].baseline, 250.0)
              && answersValue(worst->entries[0].contender, 0.0),
          "the largest figure of a report whose cpus carry none reads 0, and "
          "the " "run gains no status (FR-027, FR-028)");
    const auto gapCount = compared(baseline,
                                   contender,
                                   rulesOf({"hwlat:any:gapCount:lower:abs=1"}),
                                   false);
    check(gapCount.has_value() && gapCount->entries.size() == 1
              && answersValue(gapCount->entries[0].contender, 7.0),
          "a figure the same cpus do carry reaches the row beside the absent "
          "one (FR-027, FR-028)");
  }
}

// ---- T079: the three detector lines the rows above leave unread (FR-038,
// SC-002): the third figure of the table, the record that carries no tracer
// cpu, and the name of a rule the parse never read.

// FR-028: the count of non-maskable intercepts reads the way the two figures
// above it read. `any` answers the largest count of the tracer cpus, and a
// named cpu answers its own count. The gap count of the same cpus stands beside
// both rows, so a name that reads no figure clears nothing.
auto theDetectorRuleReadsTheInterceptCount() -> void
{
  const auto baseline =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, 100, 3, 1), tracerCpu(1, 250, 7, 2)});
  const auto contender =
      withTracer(makeReport({measured("bmGate", 100.0)}),
                 {tracerCpu(0, 100, 3, 1), tracerCpu(1, 400, 7, 9)});
  const auto answer = compared(baseline,
                               contender,
                               rulesOf({"hwlat:any:nmiCount:lower:abs=1",
                                        "hwlat:0:nmiCount:lower:abs=1",
                                        "hwlat:any:gapCount:lower:abs=1"}),
                               false);
  if (!answer.has_value()) {
    std::printf("  %s\n", answer.error().c_str());
    fail("the count of non-maskable intercepts reads the tracer record "
         "(T079, FR-028)");
    return;
  }
  check(answer->entries.size() == 3,
        "the three detector rules answer one row each (T079, FR-002)");
  if (answer->entries.size() != 3) {
    return;
  }
  check(answer->entries[0].state == sg::CompareState::REGRESSED
            && answersValue(answer->entries[0].baseline, 2.0)
            && answersValue(answer->entries[0].contender, 9.0),
        "the largest count of the tracer cpus rides the row of `any` (T079, "
        "FR-028, D-11)");
  check(answer->entries[1].state == sg::CompareState::OK
            && answersValue(answer->entries[1].baseline, 1.0)
            && answersValue(answer->entries[1].contender, 1.0),
        "the named tracer cpu answers its own count (T079, FR-028)");
  check(answer->entries[2].state == sg::CompareState::OK
            && answersValue(answer->entries[2].baseline, 7.0)
            && answersValue(answer->entries[2].contender, 7.0),
        "the gap count of the same cpus answers its own row beside the counts "
        "(T079, FR-028)");
  check(!answer->passed,
        "a detector count past the bound fails the verdict (T079, FR-028, "
        "FR-044)");
}

// FR-028, FR-032: the word `any` names the largest figure of the tracer cpus.
// A record that carries no cpu leaves that name with nothing to answer, so the
// call answers one line naming the rule, the worst cpu, and the report it
// looked in, the standing shape of the absence faults of the same head. The
// record that carries one cpu answers its own figure beside that line.
auto theWorstCpuOfARecordThatCarriesNoTracerCpuFaults() -> void
{
  const auto full = withTracer(makeReport({measured("bmGate", 100.0)}),
                               {tracerCpu(0, 100, 3, 1)});
  const auto empty = withTracer(makeReport({measured("bmGate", 100.0)}), {});
  faultRow(full,
           empty,
           {"hwlat:any:maxGapNs:lower:abs=1"},
           {"'hwlat:any:maxGapNs:lower:abs=1'",
            "names the worst cpu",
            "contender report carries no tracer cpu"},
           "a tracer record that carries no cpu faults the name of the worst "
           "cpu " "(T079, FR-028, FR-032)");
  const auto both =
      compared(full, full, rulesOf({"hwlat:any:nmiCount:lower:abs=1"}), false);
  check(both.has_value() && both->entries.size() == 1
            && answersValue(both->entries[0].baseline, 1.0),
        "the record that carries one tracer cpu answers its own figure (T079, "
        "FR-028)");
}

// FR-030, D-08: a rule built in code whose detector name the grammar would
// refuse answers the fault of the walk, the standing shape of the jitter name
// above it. The parse of the same name answers the same words, which stands as
// the control: the walk reads the name the grammar reads.
auto aHandBuiltRuleWithAnUnreadableDetectorNameFaults() -> void
{
  const auto baseline = makeReport({measured("first", 100.0)});
  const auto contender = makeReport({measured("first", 104.0)});
  const sg::CompareRule handBuilt {.text = "hwlat:2:lower:abs=1",
                                   .valueName = "hwlat:2",
                                   .aggregate = std::nullopt,
                                   .direction = sg::Direction::LOWER_IS_BETTER,
                                   .relativeThreshold = 1.0,
                                   .absoluteThreshold = 1.0,
                                   .filter = ""};
  const auto answer = libraryCall(baseline, contender, {handBuilt}, false);
  check(!answer.has_value()
            && faultNames(answer.error(),
                          "hwlat:2:lower:abs=1",
                          "names a detector value that is not readable")
            && faultNames(answer.error(), "hwlat:2:lower:abs=1", "no field"),
        "a rule built in code whose detector name the grammar refuses answers "
        "one fault naming the rule and the name (T079, FR-030, D-08)");
  faultTextIs("hwlat:2",
              "the value name of the rule 'hwlat:2' is not readable: the name "
              "carries no field",
              "the parse of the same name answers the words the walk answers "
              "(T079, FR-028, FR-030)");
  faulted("hwlat:99999999999999999999:nmiCount:lower:abs=1",
          "'99999999999999999999' is neither an index nor 'any'",
          "a cpu token of all digits past the range of an index stands refused "
          "(T079, FR-028)");
}

}  // namespace

auto main() -> int
{
  bareNumberFaultsTheThreshold();
  unknownAggregateFaults();
  writtenSuffixOnAPointFaults();
  writtenSuffixOnAStatisticFaults();
  unknownDirectionFaults();
  reversedThresholdOrderFaults();
  invalidFilterRegexFaults();
  percentThenAbsoluteIsAccepted();
  escapedColonInLabelIsAccepted();
  escapedCommaAtSignAndBackslashInLabelAreAccepted();
  timeFollowsThePrimaryFlag();
  percentileCellReadsColumnZero();
  aggregateRowIsReadWhenOneStands();
  singleMeasuredRowStandsWhenNoneStands();
  singleRowAnswersEveryAggregateWithItsValue();
  aggregateOnAColumnWithNoRecordIsMissing();
  labelledColumnsReadTheirOwnRecords();
  noReadableRowAnswersNothing();
  deltaRunsForwardForLowerAndBackwardForHigher();
  relativeTestDividesByTheBaselineMagnitude();
  absoluteTestStandsInTheStoredUnit();
  bothThresholdsNeedBothExceeded();
  improvementAndZeroAnswerTheirWords();
  zeroBaselineUnderARelativeThresholdFaults();
  zeroBaselineWithAnAbsoluteThresholdAnswersAlone();
  matchingIgnoresTheDocumentOrder();
  addedAndRemovedAnswerTheirWordsWithNoValues();
  anEmptyPairAnswersAnEmptyEntryList();
  aSchemaMajorMismatchFaultsFirst();
  theSameSchemaMajorComparesAcrossMinors();
  aFilterSelectingNothingFaults();
  aMissingValueFaultsNamingRuleBenchmarkAndReport();
  aPercentilePointOneReportLacksFaults();
  anUncountableMetricCountsAsAMissingValue();
  aScopeOfOnlyUnreadableResultsFaults();
  anUnreadableResultAnswersSkippedBesideAReadableOne();
  aZeroBaselineUnderARelativeThresholdFaults();
  theFirstFaultOfTheWalkStopsTheCall();
  aCarriedWarningMarksTheRowNoisy();
  aRegressionFailsTheVerdict();
  aCarriedWarningOnEitherReportNamesTheWarning();
  aCoefficientOfVariationOverTheRelativeThresholdMarksTheRow();
  aSampleStdDevOverTheAbsoluteThresholdMarksTheRow();
  aMetricRunningRatioBelowOneMarksTheRow();
  aValueWithNoRecordIsGuardedByTheCarriedWarningAlone();
  everyValueNameAnswersUnderASingleRow();
  everyAggregateReadsTheRecordOfItsValue();
  theLibraryCallAnswersTheEntriesAndTheVerdict();
  theLibraryCallAppliesTheDefaultRuleToAnEmptyRuleList();
  aLibraryRuleCarriesItsParsedFieldsIntoTheComparison();
  aFilteredRuleBesideAnUnfilteredRuleAnswersItsOwnRows();
  aHandBuiltRuleWithAnUnreadableFilterAnswersOneFault();
  aHandBuiltRuleWithAnUnreadableJitterNameFaults();
  aPrefixOfAnotherNamePairsWithNothing();
  aValidRuleBesideAFaultyRuleAnswersOneFault();
  theTableScalesEveryDeclaredUnit();
  theGrammarFaultsEveryUnreadableCorner();
  theGrammarAcceptsTheRemainingShapes();
  theUnreadableValueSitesAnswerNothing();
  theGuardAnswersTheNoRowTheAbsentLabelAndTheJoin();
  strictStandsOffForARowThatCarriesAVerdict();
  theBatchFilterDropsAndMovesTheLists();
  theTablePrintsTheShapesNoFixtureCarries();
  thePassDisclosureStaysOutOfTheComparison();
  theThreeAttributionNamesResolve();
  theThreeAttributionNamesReadTheFolds();
  {
    sg::test::RdctCase rdctCase1(
        "harness_compare_test", "compare.jitter_no_probe", sg::test::failures);
    theRunScopedAttributionNameReadsTheRunRecord();
  }
  theWorstCpuAnswersTheLargestAttributionFigure();
  theThreeDetectorNamesResolve();
  theDetectorRuleReadsTheTracerRecord();
  theDetectorNameWithoutItsPartsFaults();
  theDetectorRuleReadsTheInterceptCount();
  {
    sg::test::RdctCase cAbsentFigure(
        "harness_compare_test", "compare.absent_figure", sg::test::failures);
    anAbsentAttributionFigureReadsZero();
    anAbsentDetectorFigureReadsZero();
    aDetectorNameTheTracerRecordLacksFaults();
    theWorstCpuOfARecordThatCarriesNoTracerCpuFaults();
  }
  aHandBuiltRuleWithAnUnreadableDetectorNameFaults();
  std::printf(sg::test::failures == 0 ? "ok\n" : "%d checks failed\n",
              sg::test::failures);
  return sg::test::failures == 0 ? 0 : 1;
}
