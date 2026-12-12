# speedgun-ng

<p align="center">
  <img src="docs/images/sg.jpg" alt="speedgun-ng" width="280">
</p>

A benchmark framework in the lineage of Google Benchmark, written in
C++23 for Linux, the one supported platform. A benchmark is a function
over a `State` object: you write the loop, register the function, and
read a report of time per iteration.

## What speedgun does

- Draws every time value and every counter value from the counters library of this project.
- Attaches hardware counter metrics to a benchmark, printed beside the timing columns of the same run.
- Guards its public API with design-by-contract checks at the boundaries.

## Quick start

Linux, a C++23 compiler, CMake 3.20 or newer, and autoconf, automake, libtool and patch for the vendored hwloc tree ([docs/pages/building.md](docs/pages/building.md#hwloc) names the packages); a hardware counter or `--os-noise` also needs the rights [docs/pages/building.md](docs/pages/building.md#counter-and-tracer-rights) names. Clone the repository with its submodules (a clone made without `--recurse-submodules` takes `git submodule update --init`), then configure, build, and install the library:
<!-- sg-example: example/quickstart.sh#library -->
```sh
git clone --recurse-submodules https://github.com/charlesarcher/speedgun-ng.git
cd speedgun-ng
cmake -S . -B build -D CMAKE_BUILD_TYPE=Release
cmake --build build -j
cmake --install build --prefix "$HOME/.local"
```

The consumer project's `CMakeLists.txt`, whole: the package and the two targets a benchmark links:
<!-- sg-example: example/quickstart/CMakeLists.txt#package -->
```cmake
cmake_minimum_required(VERSION 3.20)

project(speedgun-ngQuickStart CXX)

find_package(speedgun-ng REQUIRED)

add_executable(first_benchmark first_benchmark.cpp)
target_link_libraries(first_benchmark
                      PRIVATE speedgun-ng::speedgun-ng speedgun-ng::harness)
```

The first benchmark program, whole:
<!-- sg-example: example/first_benchmark.cpp#program -->
```cpp
#include <cstdint>
#include <vector>

#include "speedgun-ng/barrier.hpp"  // sg::doNotOptimize is declared here
#include "speedgun-ng/benchmark.hpp"

auto bmSum(sg::State& state) -> void
{
  std::vector<std::uint64_t> cells(1 << 12, 1);
  std::uint64_t total = 0;
  for (auto _ : state) {
    for (const std::uint64_t cell : cells) {
      total += cell;
    }
    sg::doNotOptimize(total);
  }
}

SG_BENCHMARK(bmSum);

auto main(int argc, char** argv) -> int
{
  return sg::speedgunMain(argc, argv);
}
```

The two files go in a directory of their own beside the clone, `first-benchmark`, which the block below makes and enters. Configure, build, and run it there. The consumer names its own build type: the `build=Release` of the header names the library's build, and a benchmark built with no build type runs unoptimized code:
<!-- sg-example: example/quickstart.sh#consumer -->
```sh
mkdir ../first-benchmark && cp example/quickstart/CMakeLists.txt example/first_benchmark.cpp ../first-benchmark && cd ../first-benchmark
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$HOME/.local"
cmake --build build
./build/first_benchmark
```

Its output on one host's run, with the numbers of that machine:
<!-- sg-sample-output: example/first_benchmark.expected#report -->
```text
speedgun-ng 0.36.0 build=Release
bmSum                    iterations=   1074412  real time/iter (ns)=  658.145  cpu time/iter (ns)=  658.107  overhead floor (ns)=  231.000  endpoint samples=2
```

Check the machine the numbers come from: developer mode (`-D speedgun-ng_DEVELOPER_MODE=ON`) adds the `validate` target, which writes a record of the running host and reads it back.
<!-- sg-example: example/quickstart.sh#validate -->
```sh
cmake --build build --target validate
./build/test/host_record_check --root . --records validation
```

The reader prints one line per record and answers 0 when every record reads `valid`, 2 when a reading says `broken` or `stale` or a refusal names the schema, the mapfile or the record root; `docs/pages/building.md` carries the record path and the four staleness rules. Run `tools/ci/prepush.sh` before you push: [docs/pages/prepush.md](docs/pages/prepush.md) carries the two tiers and the step map.

## How you do it
### The run loop
A benchmark is a function over `State`: the loop body runs once per iteration, and the harness settles how many iterations the run needs.
<!-- sg-example: example/docs/run_loop.cpp#run-loop -->
```cpp
auto bmLoop(sg::State& state) -> void
{
  std::uint64_t total = 0;
  for (auto _ : state) {
    total += 1;
  }
  sg::doNotOptimize(total);
  sg::clobberMemory();
}

SG_BENCHMARK(bmLoop);
```
`doNotOptimize` keeps a value live across the barrier and `clobberMemory` pushes cached values back to memory; `speedgun-ng/barrier.hpp` declares both beside `speedgun-ng/benchmark.hpp`, the pair every snippet below includes.
### Registration
`SG_BENCHMARK` registers a plain function, and its row carries the function name.
<!-- sg-example: example/docs/registration.cpp#registration-macro -->
```cpp
auto bmCells(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmCells);
```
`SG_BENCHMARK_CAPTURE` binds the arguments at registration, and the row names the capture label, `bmAdd/pair`.
<!-- sg-example: example/docs/registration.cpp#capture -->
```cpp
auto bmAdd(sg::State& state, int left, int right) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(left + right);
  }
}

SG_BENCHMARK_CAPTURE(bmAdd, pair, 2, 3);
```
`SG_BENCHMARK_TEMPLATE` registers one instantiation, and the row names it, `bmWidth<std::uint32_t>`.
<!-- sg-example: example/docs/registration.cpp#template -->
```cpp
template<typename Type>
auto bmWidth(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK_TEMPLATE(bmWidth, std::uint32_t);
```
### Argument families and ranges
`arg`, `args`, `range`, `ranges`, `denseRange`, and `argsProduct` build the instance list, `argName` and `argNames` label the positions, and the body reads a position with `state.range(i)`.
<!-- sg-example: example/docs/argument_families.cpp#ranges -->
```cpp
auto bmSquares(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.range(0) * state.range(0));
  }
}

SG_BENCHMARK(bmSquares)
    .argNames({"cells"})
    .arg(32)
    .args({96})
    .argsProduct({{4, 8}})
    .rangeMultiplier(2)
    .range(64, 512)
    .ranges({{4096, 8192}})
    .denseRange(1024, 2048, 512);
```
`argsProduct` takes the product of the lists it carries, `rangeMultiplier(k)` settles the growth factor for the `range` and `ranges` calls that follow it on that family, and every instance prints as its own row, named by its labels. See [argument families](docs/pages/harness.md#argument-families) and [argument access](docs/pages/harness.md#argument-access).
### Fixtures
A `Fixture` subclass holds the state its methods measure, and `setUp` and `tearDown` run around the timed loop.
<!-- sg-example: example/docs/fixtures.cpp#fixture -->
```cpp
class TableFixture : public sg::Fixture
{
public:
  auto setUp(sg::State& state) -> void override
  {
    m_values.assign(3, 1);
    sg::doNotOptimize(&state);
  }

  auto tearDown(sg::State& state) -> void override
  {
    m_values.clear();
    sg::doNotOptimize(&state);
  }

protected:
  std::vector<std::uint64_t> m_values {1, 2, 3};
};
```
`SG_BENCHMARK_F` defines and registers in one step; `SG_BENCHMARK_DEFINE_F` only defines and `SG_BENCHMARK_REGISTER_F` registers it, printing `TableFixture/bmTableRead` and `TableFixture/bmTableSize/1`.
<!-- sg-requires: example/docs/fixtures.cpp#fixture -->
<!-- sg-example: example/docs/fixtures.cpp#fixture-methods -->
```cpp
SG_BENCHMARK_F(TableFixture, bmTableRead)(sg::State& state)
{
  for (auto _ : state) {
    sg::doNotOptimize(m_values.front());
  }
}

SG_BENCHMARK_DEFINE_F(TableFixture, bmTableSize)(sg::State& state)
{
  for (auto _ : state) {
    sg::doNotOptimize(m_values.size());
  }
}

SG_BENCHMARK_REGISTER_F(TableFixture, bmTableSize).argsProduct({{1}});
```
### Run control
`minTime`, `warmupTime`, `iterations`, and `repetitions` bound the measuring window and repeat it.
<!-- sg-example: example/docs/run_control.cpp#run-control -->
```cpp
auto bmFixed(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmFixed)
    .minTime(200'000'000)  // 200 ms, in nanoseconds
    .warmupTime(50'000'000)
    .iterations(1000)
    .repetitions(5);
```
`minTime` and `warmupTime` take nanoseconds in the handle chain, while `--min-time` and `--warmup-time` take seconds on the command line, and each repetition prints a row with an aggregate row at the end of more than one.
### Timing modes
CPU time is the primary time of a run by default, `useRealTime` makes real time the primary time, and `useManualTime` lets the body report each iteration's own time.
<!-- sg-example: example/docs/timing_modes.cpp#timing-modes -->
```cpp
auto bmIo(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmIo).useRealTime().measureProcessCpuTime();

auto bmHand(sg::State& state) -> void
{
  for (auto _ : state) {
    state.setIterationTime(1500);
  }
}

SG_BENCHMARK(bmHand).useManualTime();
```
The primary time is the column the qualification test, the growth rule, and the aggregate statistics read: the CPU column by default, the real column under `useRealTime`, and the sum of the values the body reports through `setIterationTime` under `useManualTime`, which states that time in nanoseconds. `measureProcessCpuTime` leaves the primary time alone and selects the process CPU leaf for the CPU column. See [two time columns](docs/pages/harness.md#two-time-columns), [real time as the primary time](docs/pages/harness.md#real-time-as-the-primary-time), [manual time](docs/pages/harness.md#manual-time), and [the process CPU leaf](docs/pages/harness.md#the-process-cpu-leaf).
### Pause and resume
`pauseTiming` and `resumeTiming` take work out of the timed window, and `ScopedPauseTiming` is the guard that pairs them.
<!-- sg-example: example/docs/pause_and_resume.cpp#paused -->
```cpp
auto bmPaused(sg::State& state) -> void
{
  std::vector<std::uint64_t> scratch(64, 1);
  for (auto _ : state) {
    state.pauseTiming();
    scratch.assign(128, 2);
    state.resumeTiming();
    {
      const sg::ScopedPauseTiming guard {state};
      scratch.shrink_to_fit();
    }
    sg::doNotOptimize(scratch.front());
  }
}

SG_BENCHMARK(bmPaused).iterations(3);
```
A closed pause is subtracted from every time column of the row. The calls stand inside the loop, where the run's sampling window is open, one pause may stand open at a time, and each pause costs one more sample pair. The room for those samples follows the loop: the recorder reserves the pause room the family's previous attempt used, and a pair it cannot hold closes through a running fold that leaves the columns unchanged, with `pause=folded` beside the row. See [pause and resume](docs/pages/harness.md#pause-and-resume).
### The time unit
`unit` sets the unit of one family, and `setDefaultTimeUnit` sets the unit for the families that call no `unit`.
<!-- sg-example: example/docs/time_unit.cpp#time-unit -->
```cpp
auto bmMillis(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

const auto kMillis = sg::registerBenchmark(&bmMillis, "Table/millis")
                         .unit(sg::TimeUnit::MILLISECONDS);

auto configureUnits() -> void
{
  sg::setDefaultTimeUnit(sg::TimeUnit::MICROSECONDS);
}
```
Call `setDefaultTimeUnit` in `main` before `speedgunMain`, and `TimeUnit` names the four scales a column can print in. See [time units](docs/pages/harness.md#time-units).
### Hardware counter metrics
`metricByName` hands back a metric the host's table defines, so the reader names `cpi` rather than composing it.
<!-- sg-example: example/docs/counter_metrics.cpp#metric-lookup -->
```cpp
#include <cstdio>
#include <string>
#include <string_view>

#include "speedgun-ng/counters_metrics.hpp"

auto describeMetric(std::string_view name) -> void
{
  const auto metric = sg::counters::metricByName(name);
  if (!metric.has_value()) {
    std::printf(
        "%s: %s\n", std::string(name).c_str(), metric.error().message.c_str());
    return;
  }
  std::printf("%s: group=%s unit=%s\n",
              std::string(name).c_str(),
              std::string(metric->group).c_str(),
              std::string(metric->unit).c_str());
}
```
`--metric` puts the same metric in a report column, one column per name, in the order the names are given; attaching a composed expression and folding a named metric against a window are at [hardware counter metrics](docs/pages/harness.md#hardware-counter-metrics).
### Multi-pass collection
A metric set wider than the host's published `programmableCounters` limit needs more than one measurement window, and `metricMethod` names how the run collects it: `auto` lets the harness choose, `passes` forces one replay per group of columns, `multiplex` keeps the single kernel-rotated plan.
<!-- sg-requires: example/docs/metric_passes.cpp#metric-passes-includes -->
<!-- sg-example: example/docs/metric_passes.cpp#metric-passes -->
```cpp
auto attachOverLimit(sg::BenchmarkHandle& handle) -> void
{
  using Leaf = sg::counters::Dim<0, 1>;
  const auto cpu = sg::counters::System::local().object("cpu");
  if (!cpu.has_value()) {
    return;
  }
  const auto limit = cpu->programmableCounters().value_or(0);
  for (const auto& entry : cpu->counters() | std::views::filter(isCountable)
           | std::views::take(limit + 1))
  {
    if (const auto leaf = cpu->counter<Leaf>(entry.name); leaf.has_value()) {
      handle.addMetric(sg::counters::Expression<Leaf> {*leaf}, entry.name);
    }
  }
}
```
The example filters counters whose catalog availability is countable before it takes the limit, so it attaches the requested number of counters.
Each pass times its own columns, every metric field carries a `pass=<index>` tag, and a `passes` line discloses the settled `method=`, the pass `count=` and the `spread=`; the split rule, the merge rule, the spread formula and the fallback for a host that publishes no limit are at [multi-pass collection](docs/pages/harness.md#multi-pass-collection).
### Top-down analysis
One call reads the level-1 split of the running CPU's own table.
<!-- sg-example: example/docs/topdown.cpp#topdown -->
```cpp
#include <cstdio>

#include "speedgun-ng/counters_topdown.hpp"

auto printTopdownLevel1(const sg::counters::CpuIdentity& identity) -> void
{
  const auto tree = sg::counters::topdownTree({identity, 1, {}});
  if (!tree.has_value()) {
    std::printf("%s\n", tree.error().message().c_str());
    return;
  }
  for (const auto& node : tree->nodes) {
    std::printf("%s  %s\n", node.name.c_str(), node.vendorName.c_str());
  }
}
```
`example/docs/topdown.cpp` holds the block, and `test/example_run.sh` builds it and reads the row of `bmTopdown`. The figures a run prints come from the acceptance host run recorded in `specs/042-topdown/quickstart.md`, each host answers from its own table, and a host with no source prints the refusal line: [top-down analysis](docs/pages/harness.md#top-down-analysis).
### Skips
`skipWithMessage` ends a run early when the work cannot be done, and `skipWithError` ends it as a failure.
<!-- sg-example: example/docs/skips.cpp#skips -->
```cpp
auto bmGuard(sg::State& state) -> void
{
  if (state.range(0) == 0) {
    state.skipWithMessage("no cells configured");
    return;
  }
  for (auto _ : state) {
    sg::doNotOptimize(state.range(0));
  }
}

SG_BENCHMARK(bmGuard).denseRange(0, 4, 4);
```
The report prints `SKIPPED: <reason>` for the first kind and `FAILED: <reason>` for the second, and `DISABLED_` at the front of an instance name keeps it registered while the run, the `--list` output, and every `--filter` match skip it. See [the `DISABLED_` prefix](docs/pages/harness.md#the-disabled_-prefix).
### The command line
One entry point, `speedgunMain`, reads the command line, and the options are long options alone.
<!-- sg-example: example/docs/command_line.cpp#command-line-read -->
```cpp
auto bmRead(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmRead).argNames({"cells"}).arg(256);
```
`--min-time` and `--warmup-time` take seconds, and a usage error reports one line and exits with status 2.
An option can also come from a file of one option per line named by `--options`, or from a `SPEEDGUN_*` environment variable named after the option, and `--env=off` takes the environment away from one run.
The highest source that sets an option wins: the command line, then the option file, then the environment, then the built-in default.
A run that took an option from a file or the environment, or that ran `--interleave`, prints one line after the version line naming each such option and the value that took effect.
`--threads=1,4` runs every family at one context and then at four, and `--threads=2:16` takes the doubling counts from 2 to 16. A count above 1024, the cpus one cpu mask holds, stops the run with one line and status 2.
`--interleave` runs the selected instances in a random order, and `--interleave=7` fixes the seed that order uses.
`--help` prints one line per option and stops, and `--version` prints the project version and stops; neither runs a benchmark.
### Reading the report
A run prints a version line, then one row per instance and repetition.
<!-- sg-example: example/docs/reading_the_report.cpp#report-fields -->
```cpp
auto bmFill(sg::State& state) -> void
{
  const auto cells = state.range(0);
  std::vector<std::uint64_t> row(static_cast<std::size_t>(cells), 0);
  for (auto _ : state) {
    row.front() = static_cast<std::uint64_t>(cells);
    sg::doNotOptimize(row);
  }
  state.setBytesProcessed(cells * 8);
  state.setLabel("filled");
}

SG_BENCHMARK(bmFill).argsProduct({{8}}).threadRange(1, 2);
```
The row carries `bytes_per_second=` from the byte setter and the `label=` field the label setter gave it, and [Reading a report row](docs/pages/harness.md#reading-a-report-row) shows the full run with the `spread=` statistic and the `BIG_O` and `RMS` pair of the fit.
A row gives `iterations=`, `real time/iter (ns)=`, `cpu time/iter (ns)=`, `overhead floor (ns)=`, and `endpoint samples=`. The floor is the median cost of one sampling window for the run, so a fast loop prints a floor above its own per-iteration time, and the count is the sample pair taken at the window ends, plus one point for
each chunk when the run reports percentiles. With repetitions, a final `AGGREGATE` row gives mean, median, `sd=`, `cv=`, min, max, and `n=`. A threaded result prints its merged row, `bmFill/8/threads:2`, then the disclosure of the contexts it merged: `contexts=2  ctx0=SPIN/NO_PIN  ctx1=SPIN/NO_PIN`.
### User counters
<!-- sg-example: example/docs/user_counters.cpp#counter-column -->
```cpp
auto bmCount(sg::State& state) -> void
{
  const auto cells = static_cast<std::size_t>(state.range(0));
  std::uint64_t sink = 0;
  for (auto _ : state) {
    sink += cells;
    state.setCounter("cells", {static_cast<double>(cells)});
    sg::doNotOptimize(sink);
  }
}

SG_BENCHMARK(bmCount).argsProduct({{64}}).repetitions(3);
```
A counter is a named number the loop reports beside the times, and its flags say how the value scales. A run of `bmCopyCells` prints `cells=` and the `bytes_per_second=` rate beside the two time columns, and its `AGGREGATE` row carries one statistic line for each counter, so `cells mean=` and `bytes_per_second mean=` stand under the built-in ones. Names are capped at `kMaxUserCounters`, sixteen for one benchmark, and a name must be shorter than `kMaxCounterNameBytes`, so 31 characters; both bounds are `SG_REQUIRE` preconditions on `State::setCounter`, and a breach ends the run with the bound in its message. See [user counters](docs/pages/harness.md#user-counters).
### Throughput
<!-- sg-example: example/docs/throughput.cpp#throughput-call -->
```cpp
auto bmScale(sg::State& state) -> void
{
  std::int64_t work = 0;
  for (auto _ : state) {
    work += static_cast<std::int64_t>(state.iterations());
    sg::doNotOptimize(work);
  }
  state.setItemsProcessed(work);
  state.setBytesProcessed(work * 4);
}

SG_BENCHMARK(bmScale).argsProduct({{1}}).repetitions(3);
```
`setBytesProcessed` and `setItemsProcessed` open the two rate counters the harness derives from the time it measured. The row gains `items_per_second=` and `bytes_per_second=` columns, each one the total the call passed divided by the primary time of the run, so a larger argument shows the throughput the loop held. Both calls take the total work of the whole run: a body that works a known amount per iteration passes that amount times `state.iterations()` after the loop, as the example does. See [throughput](docs/pages/harness.md#throughput).
### Labels
A label is a trailing word a run prints after its numbers, so a row says which variant it measured.
<!-- sg-example: example/docs/labels.cpp#labels -->
```cpp
auto bmScanBlocks(sg::State& state) -> void
{
  const auto cells = static_cast<std::size_t>(state.range(0));
  std::vector<std::uint64_t> block(cells, 3);
  for (auto _ : state) {
    std::uint64_t total = 0;
    for (const std::uint64_t cell : block) {
      total += cell;
    }
    sg::doNotOptimize(total);
  }
  state.setLabel("summed");
}

SG_BENCHMARK(bmScanBlocks).argNames({"cells"}).range(256, 4096).repetitions(3);
```
`label=summed` stands last on every row of the family, after the counters, and the `AGGREGATE` row carries the label the repetitions agreed on. See [labels](docs/pages/harness.md#labels).
### Custom statistics
A custom statistic turns the repetition times of one instance into one more named number on its aggregate row.
<!-- sg-example: example/docs/custom_statistics.cpp#custom-statistics -->
```cpp
auto spreadOf(const std::vector<double>& times, double& spread) -> bool
{
  if (times.empty()) {
    return false;
  }
  double lo = times[0];
  double hi = times[0];
  for (const double value : times) {
    lo = value < lo ? value : lo;
    hi = value > hi ? value : hi;
  }
  if (lo <= 0.0) {
    return false;
  }
  spread = (hi - lo) / lo * 100.0;
  return true;
}
```
`BenchmarkHandle::addStatistic("spread", sg::StatUnit::PERCENTAGE, &spreadOf)` attaches the callback to the family. `spread=    0.110` then prints beside the built-in statistics with the percentage unit the registration declared, and the names `mean`, `median`, `sd`, `cv`, `min`, `max` and `n` stay reserved: a callback registered under one of them breaches its precondition at the call. See [custom statistics](docs/pages/harness.md#custom-statistics).
### Aggregate-only reporting
`reportAggregatesOnly` keeps the repetition rows out of the report and leaves the aggregate.
<!-- sg-example: example/docs/aggregates_only.cpp#aggregates-only -->
```cpp
auto bmCountWords(sg::State& state) -> void
{
  const std::string line =
      "speedgun-ng reports one row per repetition and one aggregate";
  for (auto _ : state) {
    std::size_t spaces = 0;
    for (const char letter : line) {
      spaces += letter == ' ' ? 1 : 0;
    }
    sg::doNotOptimize(spaces);
  }
}

SG_BENCHMARK(bmCountWords).repetitions(5).reportAggregatesOnly();
```
The family prints its single `AGGREGATE` row for the five repetitions and nothing above it; `displayAggregatesOnly` applies the same rule to every family from the command line. See [aggregate-only reporting](docs/pages/harness.md#aggregate-only-reporting).
### Complexity fit
A family fitted over its complexity sizes reports the curve each of its quantities follows.
<!-- sg-example: example/docs/complexity_fit.cpp#complexity-fit -->
```cpp
auto bmSwapPasses(sg::State& state) -> void
{
  const auto cells = static_cast<std::size_t>(state.range(0));
  std::vector<std::uint64_t> values(cells, 1);
  for (auto _ : state) {
    for (std::size_t row = 0; row < cells; ++row) {
      for (std::size_t col = 0; col + 1 < cells; ++col) {
        std::swap(values[col], values[col + 1]);
      }
    }
    sg::doNotOptimize(values);
  }
}

SG_BENCHMARK(bmSwapPasses)
    .argsProduct({{8, 16, 32}})
    .complexity(sg::BigO::AUTOMATIC);
```
The family ends with a `BIG_O` row naming the curve and its coefficient, an `RMS` row with the fit error as a percentage, one pair for every quantity the family carries, and a `SKIPPED` row naming a quantity a member never set together with its reason. See [complexity fit](docs/pages/harness.md#complexity-fit).
### Execution contexts
A context is a thread the library runs, with an inbox of typed work and a policy fixing its wait mode and placement.
<!-- sg-example: example/docs/execution_contexts.cpp#noise-load -->
```cpp
const auto kNoiseLoad = [](sg::WorkContext& work) noexcept
{
  while (!work.stopToken().stopRequested()) {
  }
};

auto main(int argc, char** argv) -> int
{
  const sg::ContextPolicy spin {.waitMode = sg::WaitMode::SPIN};
  sg::ExecutionContext load {spin};
  sg::WorkNode<decltype(kNoiseLoad)> node {kNoiseLoad};
  sg::dispatch(load, node);
  const int status = sg::speedgunMain(argc, argv);
  load.requestStop();
  load.drain();
  load.join();
  return status;
}
```
The `bmQuiet` row prints while the load spins on its own context; `requestStop`, `drain`, and `join` close the context after the run. See [execution context lifecycle](docs/pages/harness.md#execution-context-lifecycle).
### Threads
`threads(4)` runs one benchmark body on four contexts at once and prints one merged row for them.
<!-- sg-example: example/docs/threads.cpp#threads -->
```cpp
auto bmSharded(sg::State& state) -> void
{
  const int index = state.threadIndex();
  for (auto _ : state) {
    sg::doNotOptimize(index + state.threads());
  }
}

SG_BENCHMARK(bmSharded).threads(4);
```
`state.threadIndex()` numbers the context running the loop, and `state.threads()` gives the count the instance asked for. See [what a threaded row merges](docs/pages/harness.md#what-a-threaded-row-merges).
### Topology placement
`--placement` picks one of five presets, `none`, `core`, `l3`, `smt` or `compact`, and the harness plans one cpu per context from the machine layout it reads once per process: `core` takes one thread per core, `l3` one cpu per L3 group, `smt` the sibling threads of one core, and `compact` fills each L3 group before the next. A handle names its family's preset with `placement`, and the handle wins over the command line. Asking more contexts than the preset has places stops the batch with one line naming the preset and the counts. `--topology` prints the layout the plans come from. See [topology placement in detail](docs/pages/harness.md#topology-placement).
<!-- sg-example: example/docs/topology_placement.cpp#topology-placement -->
```cpp
auto bmCompact(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmCompact).threads(2).placement("compact");

auto bmPair(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmPair).threads(2);
```
### Memory nodes
<!-- sg-example: example/docs/numa_placement.cpp#numa-placement -->
```cpp
auto bmSharded(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmSharded).threads(2).placement("node");
```
The `node` preset deals one cpu per context over the memory nodes the process
mask touches, in the order the machine read states them, and binds each
context's memory to its node at the context start; the report names the node
beside the group and ends the field with it, `ctx0=SPIN/0@0@0/applied/node-0`,
and `--topology` prints one line per node under the L3 lines. See [topology
placement in detail](docs/pages/harness.md#topology-placement).
### Context groups
A group is the set of contexts that share one start round and one stop round, and the run names its one partition from the preset `--placement` settled on or from the file `--group-layout` points at.
<!-- sg-example: example/docs/context_groups.cpp#groups -->
```cpp
auto bmGrouped(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmGrouped).threads(2).placement("compact");
```
The `bmGrouped/threads:2` row prints, and where the plan names a unit its disclosure line ends each context field with that group's name, `ctx0=SPIN/0@0/applied/l3-0`. A preset spells that name as the unit it reads and an ordinal, `l3-0` or `node-0`, and a file spells it as its entries state, `g0` standing for an entry that names none. A run with `--placement=none` and no file names no partition, and its context fields carry no group segment. The JSON context record carries the same text as its `group` key, present for a grouped run alone. A file beside a preset that names a partition for the machine read in hand, a file beside `--hunt`, and a batch whose instance counts disagree with the file's slots each stop the batch with one line and status 2 before any measurement. A preset above `none` that names no unit for that read runs on with its pins, and the file names the run's one partition. See [context groups in detail](docs/pages/harness.md#context-groups).
### Execution graphs
<!-- sg-example: example/docs/execution_graphs.cpp#execution-graphs -->
```cpp
auto bmChain(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.threadIndex());
  }
}

SG_BENCHMARK(bmChain).threads(3);
```
A graph file names one node per context of a threaded run, and each node
names the nodes it waits for. `--graph=<file>` hands the run that file.
The gate starts a node once every node it waits for has finished, and
among the ready nodes it starts the lowest slot first. The run prints one
`graph` block under its `contexts=` line: the nodes in slot order and the
edges in the file's order. A node whose dependency failed prints as
`held`, with that node beside it, and a node the stop request refuses
prints as `stopped`. `--json` writes the same facts as the `graph`
record. See [execution graphs in detail](docs/pages/harness.md#execution-graphs).
### Percentiles
<!-- sg-example: example/docs/percentiles.cpp#percentiles -->
```cpp
auto bmRoll(sg::State& state) -> void
{
  std::uint64_t roll = 0;
  for (auto _ : state) {
    for (std::uint64_t i = 0; i < 30'000; ++i) {
      roll = (roll + i) * 1'099'511'628'211ULL;
    }
    sg::doNotOptimize(roll);
  }
}

SG_BENCHMARK(bmRoll).iterations(300).showPercentiles(true);
```
The run divides its iterations into chunks, times each chunk, and reads the nearest rank of the chunk times, so `showPercentiles(true)` reports how one run's iterations varied. `--percentiles=50,90` sets the points of the run and `--no-percentiles` turns the lines off; a point the chunk count cannot answer prints `not available`. See [percentiles](docs/pages/harness.md#percentiles).
### JSON reports
<!-- sg-example: example/docs/json_reports.cpp#json-reports -->
```cpp
auto bmDice(sg::State& state) -> void
{
  std::uint64_t dice = 0;
  for (auto _ : state) {
    for (std::uint64_t i = 0; i < 3'000; ++i) {
      dice = (dice + i) * 1'099'511'628'211ULL;
    }
    sg::doNotOptimize(dice);
  }
}

SG_BENCHMARK(bmDice).iterations(120).showPercentiles(true);
```
`--json=path` writes the whole run as one JSON document beside the console report: the header, one entry per benchmark, and one row per repetition with its statistics, its percentile cells and its chunk columns. `--json-raw=chunks` carries those columns when the percentile lines stay off, and `loadReport(path)` reads the document back as the same `BenchmarkResult` values the run printed. The file carries no date, so two runs of one build write the same bytes. See [JSON reports](docs/pages/harness.md#json-reports).
### Regression gate
`--compare=baseline,contender` reads two report documents and answers whether the contender holds the rules you set; the comparison consults those documents and runs no benchmark of its own.
<!-- sg-example: example/docs/regression_gate.cpp#regression-gate -->
```cpp
auto printComparison(const sg::ReportData& baseline,
                     const sg::ReportData& contender) -> int
{
  constexpr std::array kStateWords {
      "OK", "REGRESSED", "IMPROVED", "NOISY", "ADDED", "REMOVED", "SKIPPED"};
  const auto rule = sg::parseCompareRule("time@median:lower:5%");
  const auto answer = sg::compareReports(baseline, contender, {*rule}, {});
  if (!answer.has_value()) {
    std::printf("compare: %s\n", answer.error().c_str());
    return 2;
  }
  for (const sg::CompareEntry& entry : answer->entries) {
    const auto word = kStateWords[std::to_underlying(entry.state)];
    std::printf("%-12s %s\n", entry.name.c_str(), word);
  }
  std::printf("compare: the verdict is %s\n", answer->passed ? "pass" : "fail");
  return 0;
}
```
That pair answers one line per benchmark with its state word, `OK`, `REGRESSED`, `IMPROVED`, `NOISY`, `ADDED`, `REMOVED` or `SKIPPED`, and one verdict line `compare: the verdict is fail`; the command line answers a failed verdict with status 1 and a rejected rule or document with status 2. See [regression gate](docs/pages/harness.md#regression-gate).
### Jitter probe
A probe is a spinning context the harness pins to one free cpu of each L3 group the plans touch, and it counts the gaps the host inserts above a threshold while the batch runs. See [jitter probe in detail](docs/pages/harness.md#jitter-probe) for the option parts, the block field lines and the names.
<!-- sg-example: example/docs/jitter_probe.cpp#probe-unit -->
```cpp
auto bmMeasured(sg::State& state) -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(state.iterations());
  }
}

SG_BENCHMARK(bmMeasured).threads(2).placement("compact");
```
### Host noise pre-check
The pre-check measures the host noise on the planned cpus before the batch runs: it prints one block per measured cpu with the gap figures, the attribution deltas each naming its `/proc` source and the host settings, then one warning line per noisy planned cpu and the pinning-candidate line ranked by gap rate. `strict` refuses a run whose planned cpu stands noisy with status 2, and `precheck=serial` runs the pre-check windows one cpu at a time. See [jitter probe in detail](docs/pages/harness.md#jitter-probe) for the keys and the record.
<!-- sg-example: example/docs/jitter_probe.cpp#probe-main -->
```cpp
auto main(int argc, char** argv) -> int
{
  sg::runJitterProbe({.thresholdNs = 1000000000,
                      .mode = sg::JitterProbeMode::PRECHECK,
                      .precheckSerial = true,
                      .tracerEngine = sg::TracerEngine::OSNOISE});
  return sg::speedgunMain(argc, argv);
}
```
### Noise tracer
The `--os-noise` value runs the `osnoise`, `timerlat` or `hwlat` tracer across the pre-check window. The report prints one header line naming the engine and the tracer cpus, then one figure line per source per tracer cpu. The disclosure covers three host states: no tracefs mount at the standing path, no tracer engine, and no rights for the setup writes. It stands one line, `tracer: not available`, on the tracer lines alone, and the exit status stays 0. A `cpus=` list naming a planned cpu runs the tracer's own load beside the measured cpus. See [jitter probe in detail](docs/pages/harness.md#jitter-probe) for the value grammar, the refusal shape and the record.
<!-- sg-example: example/docs/jitter_probe.cpp#probe-main -->
```cpp
auto main(int argc, char** argv) -> int
{
  sg::runJitterProbe({.thresholdNs = 1000000000,
                      .mode = sg::JitterProbeMode::PRECHECK,
                      .precheckSerial = true,
                      .tracerEngine = sg::TracerEngine::OSNOISE});
  return sg::speedgunMain(argc, argv);
}
```

### Fixed work and time quanta
`method=fwq` prices one unit of loop bodies, `method=ftq` counts the units one quantum holds, `work=`, `quantum=` and `noise=` set the work count, the quantum and the noise bound, and the run prints the calibration it measured on each probe cpu before its window opens.
<!-- sg-example: example/docs/fwq_ftq.cpp#fwq-ftq -->
```cpp
auto main(int argc, char** argv) -> int
{
  sg::runJitterProbe({.thresholdNs = 1000000000,
                      .mode = sg::JitterProbeMode::PRECHECK,
                      .gapCount = 4096,
                      .precheckMs = 500,
                      .precheckSerial = true,
                      .method = sg::JitterMethod::FWQ,
                      .workCount = 0,
                      .noisePercent = 1});
  return sg::speedgunMain(argc, argv);
}
```
The run prints the calibration group, the 30 series lines and the five detected periods in the probe block, one column per probe cpu.

### Hunter mode
`--hunt` puts a wide catalog event set on one benchmark and ranks the events by how far each one stands out of the run. `--hunt=all` selects every entry of every core device, and an address list, a glob such as `uncore/*` or a `@file` of addresses selects the rest. A hunt option beside no `--hunt` leaves the hunt off, and `--hunt=none` states the same run in words. A settled `--hunt-emit-set` beside no `--hunt` is the one exception: it names a file no hunt will write, so the run prints one line and ends with status 2. The hunt drives the multi-pass collection loop above, so it opens no second counter path.
`--hunt-rank=sensitivity` ranks the events by the Spearman rank correlation and the slope of the event's rate against the time per iteration over the benchmark's family, a family of at least three arg points. `--hunt-rank=delta` ranks by the relative change against the baseline `--hunt-baseline=<file>` names, a document the standing reader loads, whose entries match by the rules the comparison runs.
<!-- sg-example: example/docs/hunt_ranks.cpp#hunt-ranks -->
```cpp
// The two rank figures of one event of a ranked hunt, read back from the
// record the run filled: the sensitivity over the benchmark family's arg
// points, the delta against the baseline (FR-012, FR-030).
auto rankCell(const std::optional<double>& figure) -> std::string
{
  return figure.has_value() ? std::to_string(*figure) : std::string {"n/a"};
}

auto printRankCells(const sg::hunt::RankedEvent& event) -> void
{
  std::printf("%s correlation=%s slope=%s delta=%s\n",
              event.address.c_str(),
              rankCell(event.sensitivityCorrelation).c_str(),
              rankCell(event.sensitivitySlope).c_str(),
              rankCell(event.delta).c_str());
}
```
The run prints the two figures beside each ranked row: `correlation=` and `slope=` under the sensitivity rank, `delta=` as a signed percent under the delta rank, each cell reading `n/a` where the run measured none. The run prints its hunt on stdout behind a `hunt:` prefix. One plan line names the event count, the pass count and the settled method, one rank row gives the rate under the label of the norm beside the deviation, one skipped row gives the kind of a refusal, and one summary line counts the events that produced a usable sample. `--hunt-budget` takes one clause per bound: `120s` and `8p` bound the whole hunt in two stages, `0.5e` bounds one event inside one stage, and `32g` bounds the events of one multiplex group, and the plan line carries `sample=` and `mux=` beside `budget=` with one line under it for each budget that speaks. `--hunt-emit-set=<file>` writes the ranked addresses of the run, and `--counter=@<file>` reads such a file back as report columns.
One line on stderr naming the value ends the run with status 2 for a value outside the range its option states, for a raw event code such as `r4a03`, and for a hunt beside `--counter`, `--metric`, `--compare`, `--placement` or `--group-layout`. A host that refuses every event prints the plan line, the skipped list and a summary that reads `events=0/N`, and the run ends with status 0. See [Hunter mode](docs/pages/harness.md#hunter-mode) for the selection forms, the options, the lines and the names.
### Report views
One loaded report document renders four ways: the SVG histogram, the SVG plot, the static HTML page and the terminal text, all declared in `speedgun-ng/views.hpp`.
<!-- sg-example: example/docs/report_views.cpp#report-views -->
```cpp
#include <cstdio>

#include "speedgun-ng/views.hpp"

// The document the run wrote at its json path loads back, and the
// text view prints the terminal figures of the primary time column.
auto printTimeView(const std::string& path) -> void
{
  const auto document = sg::loadReport(path);
  if (!document.has_value()) {
    std::printf("%s\n", document.error().c_str());
    return;
  }
  const auto text = sg::renderText(*document, "bmViews", "time", 4);
  std::printf("%s\n", text.has_value() ? text->c_str() : text.error().c_str());
}
```
The run writes its document at `--json=path`, loads it back with `loadReport`, and prints the five repetition rows and the aggregate row, then the text view: one line naming the column, one line per bin with its range, count and bar (`100-200 ns: 2` first), and one line per recorded value (`100 ns` first).
## Quick reference

| Name | Owner | What it does | Teaches |
| --- | --- | --- | --- |
| `SG_BENCHMARK` | macro | Registers one function as one family | [registration](#registration) |
| `SG_BENCHMARK_CAPTURE` | macro | Registers a function with its captured arguments | [registration](#registration) |
| `SG_BENCHMARK_TEMPLATE` | macro | Registers one instantiation of a function template | [registration](#registration) |
| `SG_BENCHMARK_F` | macro | Defines and registers a fixture method | [fixtures](#fixtures) |
| `SG_BENCHMARK_DEFINE_F` | macro | Defines a fixture method to register later | [fixtures](#fixtures) |
| `SG_BENCHMARK_REGISTER_F` | macro | Registers a defined fixture method and its callbacks | [fixtures](#fixtures) |
| `State` | type | The object a benchmark loop iterates over | [the-run-loop](#the-run-loop) |
| `BenchmarkHandle` | type | The handle a registration returns, chaining one family's calls | [registration](#registration) |
| `Fixture` | type | Builds state before the loop and releases it after | [fixtures](#fixtures) |
| `ScopedPauseTiming` | type | Takes a scope out of the timed window | [pause-and-resume](#pause-and-resume) |
| `TimeUnit` | type | The four scales a time column prints in | [the-time-unit](#the-time-unit) |
| `CompareOptions` | type | The settings a comparison applies, the strict verdict among them | [regression gate](#regression-gate) |
| `CompareRule` | type | One parsed comparison rule: value, threshold and filter | [regression gate](#regression-gate) |
| `CompareState` | type | The seven words one benchmark answers under a rule | [regression gate](#regression-gate) |
| `registerBenchmark` | free function | Registers a family under a name you give | [registration](#registration) |
| `setDefaultTimeUnit` | free function | Sets the unit for families that call no `unit` | [the-time-unit](#the-time-unit) |
| `speedgunMain` | free function | Runs the registry against the command line | [the-command-line](#the-command-line) |
| `loadReport` | free function | Reads a report document back as the run's own values | [json-reports](#json-reports) |
| `compareReports` | free function | Compares two loaded reports under a list of rules | [regression gate](#regression-gate) |
| `parseCompareRule` | free function | Reads one rule text into a rule or a fault | [regression gate](#regression-gate) |
| `doNotOptimize` | free function | Keeps a value live across the barrier | [the-run-loop](#the-run-loop) |
| `clobberMemory` | free function | Pushes cached values back to memory | [the-run-loop](#the-run-loop) |
| `arg` | BenchmarkHandle | Appends one argument value to the instance list | [argument-families-and-ranges](#argument-families-and-ranges) |
| `args` | BenchmarkHandle | Appends a list of argument values | [argument-families-and-ranges](#argument-families-and-ranges) |
| `range` | BenchmarkHandle | Appends every value of a multiplied sweep | [argument-families-and-ranges](#argument-families-and-ranges) |
| `ranges` | BenchmarkHandle | Appends one position per bound pair | [argument-families-and-ranges](#argument-families-and-ranges) |
| `rangeMultiplier` | BenchmarkHandle | Settles the growth factor of later `range` calls | [argument-families-and-ranges](#argument-families-and-ranges) |
| `denseRange` | BenchmarkHandle | Appends every value of a stepped sweep | [argument-families-and-ranges](#argument-families-and-ranges) |
| `argsProduct` | BenchmarkHandle | Appends one instance per combination of lists | [argument-families-and-ranges](#argument-families-and-ranges) |
| `argName` | BenchmarkHandle | Labels one argument position | [argument-families-and-ranges](#argument-families-and-ranges) |
| `argNames` | BenchmarkHandle | Labels the argument positions in order | [argument-families-and-ranges](#argument-families-and-ranges) |
| `minTime` | BenchmarkHandle | Sets the least measuring time of one instance, in nanoseconds | [run-control](#run-control) |
| `warmupTime` | BenchmarkHandle | Sets the untimed warm-up window in nanoseconds | [run-control](#run-control) |
| `iterations` | BenchmarkHandle | Fixes the iteration count of one instance | [run-control](#run-control) |
| `repetitions` | BenchmarkHandle | Sets how many runs one instance makes | [run-control](#run-control) |
| `setup` | BenchmarkHandle | Runs a callback before the timed loop of each run | [fixtures](#fixtures) |
| `teardown` | BenchmarkHandle | Runs a callback after the timed loop of each run | [fixtures](#fixtures) |
| `useRealTime` | BenchmarkHandle | Makes real time the primary time of the family | [timing-modes](#timing-modes) |
| `useManualTime` | BenchmarkHandle | Makes the reported times the primary time of the family | [timing-modes](#timing-modes) |
| `measureProcessCpuTime` | BenchmarkHandle | Selects the process CPU leaf for the CPU column | [timing-modes](#timing-modes) |
| `unit` | BenchmarkHandle | Sets the unit one family prints its times in | [the-time-unit](#the-time-unit) |
| `addMetric` | BenchmarkHandle | Attaches a counter expression to the family | [hardware-counter-metrics](#hardware-counter-metrics) |
| `metricByName` | free function | Resolves one metric of the host's table by name | [hardware-counter-metrics](#hardware-counter-metrics) |
| `metricMethod` | BenchmarkHandle | Chooses how a run collects its metric columns | [multi-pass-collection](#multi-pass-collection) |
| `Object::programmableCounters` | Object | Answers how many programmable counters one context can hold open | [multi-pass-collection](#multi-pass-collection) |
| `objectLimitSource` | free function | Answers which finder published that limit: the decode, the group search, or neither | [multi-pass-collection](#multi-pass-collection) |
| `State::range` | State | Reads one argument position of the instance | [argument-families-and-ranges](#argument-families-and-ranges) |
| `State::setIterationTime` | State | Reports one iteration's time in nanoseconds | [timing-modes](#timing-modes) |
| `State::pauseTiming` | State | Opens the pause that excludes the work below it | [pause-and-resume](#pause-and-resume) |
| `State::resumeTiming` | State | Closes the pause and records the interval | [pause-and-resume](#pause-and-resume) |
| `State::skipWithMessage` | State | Ends the run as skipped, with a reason | [skips](#skips) |
| `State::skipWithError` | State | Ends the run as failed, with a reason | [skips](#skips) |
| `setCounter` | State | Reports a named number beside the times | [user counters](#user-counters) |
| `setBytesProcessed` | State | Opens the `bytes_per_second` rate counter | [user counters](#user-counters) |
| `setItemsProcessed` | State | Opens the `items_per_second` rate counter | [user counters](#user-counters) |
| `setLabel` | State | Prints a trailing word after the row | [labels](#labels) |
| `setComplexityN` | State | Sets the size the complexity fit scales against | [complexity fit](#complexity-fit) |
| `Counter` | type | The named number one call reports | [user counters](#user-counters) |
| `CounterFlag` | type | How a counter value scales into its column | [user counters](#user-counters) |
| `CounterBase` | type | The `k` or `Ki` suffix a rendered counter carries | [user counters](#user-counters) |
| `StatUnit` | type | The unit a custom statistic prints in | [custom statistics](#custom-statistics) |
| `BigO` | type | The curves a complexity fit searches | [complexity fit](#complexity-fit) |
| `BigOFun` | type | The curve shape a fit of your own supplies | [complexity fit](#complexity-fit) |
| `addStatistic` | BenchmarkHandle | Adds a named aggregate statistic to the report | [custom statistics](#custom-statistics) |
| `reportAggregatesOnly` | BenchmarkHandle | Keeps the repetition rows of this family out | [aggregate only reporting](#aggregate-only-reporting) |
| `displayAggregatesOnly` | BenchmarkHandle | Trims the console of this family to its aggregate rows | [aggregate only reporting](#aggregate-only-reporting) |
| `complexity` | BenchmarkHandle | Chooses the curve the fit searches | [complexity fit](#complexity-fit) |
| `ExecutionContext` | type | One thread, its inbox and the policy it runs under | [execution contexts](#execution-contexts) |
| `ContextPolicy` | type | The wait mode and placement one context starts under | [execution contexts](#execution-contexts) |
| `WaitMode` | type | The three ways a waiting context gives up its cpu | [execution contexts](#execution-contexts) |
| `PlacementSlot` | type | The cpu one context asks to be pinned to | [execution contexts](#execution-contexts) |
| `kNoPin` | constant | The slot value that asks for no pin | [execution contexts](#execution-contexts) |
| `ContextId` | type | The identity one context reports | [execution contexts](#execution-contexts) |
| `currentContext` | free function | Names the context running the calling code | [execution contexts](#execution-contexts) |
| `setPlacementFunction` | free function | Installs the function that places a pinned context | [execution contexts](#execution-contexts) |
| `PlacementResult` | type | The outcome a placement function reports | [execution contexts](#execution-contexts) |
| `PlacementFn` | type | The callback the library calls to place a context | [execution contexts](#execution-contexts) |
| `WorkItem` | concept | The callable shape a context accepts as work | [execution contexts](#execution-contexts) |
| `WorkNode` | type | Caller storage for one dispatched work item | [execution contexts](#execution-contexts) |
| `WorkNodeState` | type | The state a dispatched node reports | [execution contexts](#execution-contexts) |
| `dispatch` | free function | Offers one node to a context and returns | [execution contexts](#execution-contexts) |
| `WorkContext` | type | The running work item's view of its context | [execution contexts](#execution-contexts) |
| `StopToken` | type | The read side of the stop request of a context | [execution contexts](#execution-contexts) |
| `ContextBarrier` | type | The point several contexts wait at together | [execution contexts](#execution-contexts) |
| `threads` | BenchmarkHandle | Runs every instance of the family on a context count | [threads](#threads) |
| `threadRange` | BenchmarkHandle | Appends one instance per doubling of a thread sweep | [threads](#threads) |
| `denseThreadRange` | BenchmarkHandle | Appends one instance per step of a thread sweep | [threads](#threads) |
| `threadRunner` | BenchmarkHandle | Attaches the dispatcher of this family's threaded runs | [threads](#threads) |
| `placement` | BenchmarkHandle | States the preset that places this family's contexts | [topology placement](#topology-placement) |
| `ThreadRun` | type | The view of one threaded attempt its dispatcher receives | [threads](#threads) |
| `ThreadRunnerFn` | type | The callback shape a threaded dispatcher takes | [threads](#threads) |
| `State::threadIndex` | State | Numbers the context running the loop | [threads](#threads) |
| `State::threads` | State | Gives the context count the instance was run with | [threads](#threads) |
| `ContextDisclosure` | type | The wait mode and placement one context disclosed | [reading the report](#reading-the-report) |
| `JitterProbeOptions::precheckSerial` | field | Runs the pre-check windows one cpu at a time | [host noise pre-check](#host-noise-pre-check) |
| `PrecheckRecord` | type | The pre-check record one run carries, one entry per measured cpu | [host noise pre-check](#host-noise-pre-check) |
| `JitterProbeOptions::tracerEngine` | tracer field | Names the noise tracer the run sets across the pre-check window | [noise tracer](#noise-tracer) |
| `JitterProbeOptions::tracerCpus` | tracer field | Names the cpus the tracer runs on; empty names the candidate set | [noise tracer](#noise-tracer) |
| `PrecheckTracerRecord` | tracer type | The tracer record one run carries: the engine and one entry per tracer cpu | [noise tracer](#noise-tracer) |
| `PrecheckTracerCpuRecord` | tracer type | One tracer cpu's five noise-by-source counts | [noise tracer](#noise-tracer) |
| `PrecheckRecord::tracer` | tracer field | The optional record standing when the tracer ran | [noise tracer](#noise-tracer) |
| `JitterMethod` | method type | The four methods one probe run measures with | [fixed work and time quanta](#fixed-work-and-time-quanta) |
| `JitterProbeOptions::method` | method field | Names the method the run measures with | [fixed work and time quanta](#fixed-work-and-time-quanta) |
| `JitterProbeOptions::noisePercent` | method field | Sets the noise percent a strict pre-check refuses at | [fixed work and time quanta](#fixed-work-and-time-quanta) |
| `JitterSeriesStats` | method type | One probe cpu's fold over the kept series samples, the periods included | [fixed work and time quanta](#fixed-work-and-time-quanta) |
| `BenchmarkResult::contexts` | BenchmarkResult | The disclosures one run recorded for its contexts | [reading the report](#reading-the-report) |
| `ContextDisclosure::group` | field | Names the group that holds the context, empty where the run carries no partition | [context groups](#context-groups) |
| `viewSeries` | free function | Resolves one column's recorded values of one benchmark | [report views](#report-views) |
| `renderHistogram` | free function | Renders one column's distribution as the SVG histogram | [report views](#report-views) |
| `renderPlot` | free function | Renders one column's series as the SVG plot | [report views](#report-views) |
| `renderPage` | free function | Renders the static HTML page carrying the two figures | [report views](#report-views) |
| `renderText` | free function | Renders the two figures as terminal text | [report views](#report-views) |
| `topdownTree` | free function | Answers the tree of one identity at the level it asks for, or the refusal a host gives | [top-down analysis](#top-down-analysis) |
| `TopdownTree` | type | The nodes of one table at one level, beside the rows that table refused | [top-down analysis](#top-down-analysis) |
| `GraphRecord` | type | The graph record one run's document carries | [execution graphs](#execution-graphs) |
| `GraphRunRecord` | type | One threaded run's nodes, edges, held nodes and stopped nodes | [execution graphs](#execution-graphs) |
| `GraphNodeRecord` | type | One node's name, slot and outcome word | [execution graphs](#execution-graphs) |
| `GraphEdgeRecord` | type | One dependency pair of node names | [execution graphs](#execution-graphs) |
| `GraphHeldRecord` | type | One held node and the failed node that gates it | [execution graphs](#execution-graphs) |
| `ReportData::graph` | field | The record a loaded document carried, empty for none | [execution graphs](#execution-graphs) |
| `RankedEvent::topdownArea` | field | The pipeline area one hunt run settled for the ranked row | [hunter mode](#hunter-mode) |

| Option | What it does |
| --- | --- |
| `--filter` | Selects the instances whose names match |
| `--list` | Prints the registry and stops |
| `--repetitions` | Sets how many times one instance runs |
| `--min-time` | Sets the least measuring seconds of one instance |
| `--iterations` | Fixes the iteration count and skips calibration |
| `--warmup-time` | Sets the untimed warm-up seconds |
| `--percentiles` | Sets the percentile points one run reports |
| `--no-percentiles` | Turns the percentile lines off |
| `--json` | Writes one JSON report document for the run |
| `--json-raw` | Selects the chunk columns the document carries |
| `--jitter-probe` | Runs the jitter probe over the batch by one value; `precheck=<ms>` or `precheck=serial` runs the host noise pre-check; `method=tsc|fwq|ftq|hwlat`, `quantum=`, `work=` and `noise=` state the method, its quantum, its work count and the noise bound |
| `--os-noise` | Runs the `osnoise`, `timerlat` or `hwlat` tracer across the pre-check window |
| `--graph` | Orders the context starts of every threaded run by that graph file; the bare form reads its path from the option file |
| `--dry-run` | Runs one iteration and prints the row shape |
| `--counter` | Adds one catalog counter address, a raw event code such as `cpu/r4000`, or a `@file` of addresses to the report columns; `--hunt` refuses raw event codes |
| `--metric` | Adds one metric of the host's table to the report columns |
| `--metric-method` | Sets the metric collection method to `auto`, `passes` or `multiplex` |
| `--catalog` | Prints the counter catalog and stops |
| `--placement` | Selects the preset that plans the run's cpus |
| `--topology` | Prints the machine layout listing and stops |
| `--group-layout` | Reads the run's context groups from a file |
| `--compare` | Compares two report documents; the mode runs no benchmark |
| `--compare-rule` | Adds one comparison rule, repeatable in order |
| `--compare-strict` | Makes every noisy row fail the verdict |
| `--options` | Reads one option per line from a file |
| `--env` | Takes off so the process environment sets nothing |
| `--threads` | Sets the thread counts of every family |
| `--interleave` | Runs the selected instances in a seeded random order |
| `--compare-rules` | Reads one comparison rule per line from a file |
| `--help` | Prints one line per option and stops |
| `--version` | Prints the project version and stops |
| `--hunt` | Hunts a catalog event set on one benchmark and ranks the events |
| `--hunt-norm` | Sets the rate denominator to `instr`, `cycle` or `iter` |
| `--hunt-rank` | Orders the ranked table by `rate`, `cv`, `sensitivity` or `delta` |
| `--hunt-top` | Sets how many ranked rows the hunt table carries |
| `--hunt-noise` | Sets the deviation percent above which an event is noisy |
| `--hunt-repeats` | Sets the repetitions of the hunt stages |
| `--hunt-budget` | Caps the hunt with `<n>s`, `<n>p`, `<n>e` or `<n>g` clauses |
| `--hunt-seed` | Shuffles the planned event order under a seed |
| `--hunt-emit-set` | Writes the ranked hunt events to a file, one address per line |
| `--hunt-emit-rules` | Writes the promoted hunt events as comparison rules to a file |
| `--hunt-baseline` | Sets the baseline document the delta rank matches against |
| `--topdown` | Prints the top-down tree of the running cpu at the level the option names, level 1 when the word stands bare |
## Planned work

- Top-down tables for AMD level 2, parts with `PERF_METRICS`, Intel hybrid parts and Arm parts

The build page covers the platform matrix, the vendored dependencies, and the quality gates: [Building speedgun-ng](docs/pages/building.md). The name marks this library as a rethink of Speedgun, a tool its author built at Akuna: it shares no code with that project, and everything here came from the author and a local AI army. The requirement registry lives under `datamodel/`; see [RDCT registry](docs/pages/rdct.md).
