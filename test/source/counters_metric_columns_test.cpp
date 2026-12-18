// Test-only metric column order and duplicate merge over the fixture table.
//
// The product case product.metrics.column_path runs this binary. The table
// and provider are the existing test fixture seam in test/source/detail.

#include <cstdio>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "speedgun-ng/counters.hpp"

#include "detail/internal.hpp"
#include "detail/metric_fixture.hpp"

namespace
{

using Column = sg::detail::MetricColumn;

auto column(std::string_view name) -> Column
{
  auto definition =
      sg::counters::detail::metricDefinition(sg::test::fixtureTable(),
                                             sg::test::fixtureEvents(),
                                             sg::test::fixtureHost(),
                                             name);
  auto view = sg::counters::detail::metricViewResponse(definition);
  return sg::detail::metricColumnFor(std::string(name), view, {});
}

auto columns(const std::vector<std::string>& names,
             const bool merge) -> std::vector<Column>
{
  std::vector<Column> out;
  for (const auto& name : names) {
    auto next = column(name);
    bool taken = false;
    for (const auto& existing : out) {
      taken = taken || existing.label == next.label;
    }
    if (!merge || !taken) {
      out.push_back(std::move(next));
    }
  }
  return out;
}

auto labelList(const std::vector<Column>& values) -> std::string
{
  std::string text;
  for (const auto& value : values) {
    if (value.unavailable) {
      std::fprintf(
          stderr, "unavailable metric column: %s\n", value.label.c_str());
      return {};
    }
    if (!text.empty()) {
      text += ',';
    }
    text += value.label;
  }
  return text;
}

}  // namespace

auto main() -> int
{
  if (!sg::test::registerMetricHost()) {
    return 1;
  }
  const auto ordered = labelList(columns({"cpi", "l2_mpi"}, false));
  const auto repeated = labelList(columns({"cpi", "cpi"}, true));
  if (ordered.empty() || repeated.empty()) {
    return 1;
  }
  std::printf("order=%s\n", ordered.c_str());
  std::printf("duplicate=%s\n", repeated.c_str());
  return 0;
}
