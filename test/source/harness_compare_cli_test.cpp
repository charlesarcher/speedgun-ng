// ============================================================================
// T019, T025, T028, T032, T042, T044, T051, T061: the compare mode of the
// regression gate driven through the entry point over the committed fixture
// documents of test/data (specs/026; FR-006, FR-011, FR-021, FR-024, FR-031,
// FR-034, FR-039, FR-040, FR-044, FR-045, FR-048, FR-049, FR-051, FR-052,
// FR-053, FR-054, FR-056, FR-057, FR-058, FR-074, SC-001, SC-002, SC-003,
// SC-004, SC-005, SC-006, SC-009, SC-013, D-13, D-14, D-19, E-10, spec D-6,
// spec D-20) and over the rules files specs/028 puts in front of that mode
// (FR-061 to FR-065, SC-003, SC-006, spec D-23).
//
// The mode reads two documents and answers a verdict, so every case calls
// `speedgunMain` with the option and reads back both streams it prints
// on: the table on standard output, the fault line on standard error. The
// fixture documents are committed, so every number the table prints is a
// constant of this file. Both pairs hold one benchmark, `bmGate`, whose
// primary time is the cpu column of 1000 ns in the baseline; the pass
// contender answers 1030 ns and the fail contender 1090 ns, so the
// default rule `time@median:lower:5%` of spec D-5 prints +3.000% and
// +30.000 ns on one pair and +9.000% and +90.000 ns on the other. The
// baseline report carries speedgun 0.14.0 and the contender 0.15.0, both
// under schema 1.0. Beside the pairs stand two documents of that same
// benchmark at the baseline's own numbers: `gate_schema_11.json` carries the
// pass keys of the 1.1 format as an AUTO entry holds them, under speedgun
// 0.16.0, and `gate_schema_20.json` states major 2, which the reader refuses
// (D-13, SC-013). The zero-baseline pair holds that same contender against
// a baseline whose primary time column reads 0, the pair that a relative
// threshold measures not at all (FR-031). The noisy pair is that same pass
// pair with one field added, the `noiseWarning` object the contender's
// benchmark carries, so its row answers `NOISY` with the reason beside it
// while every number stands where the pass pair leaves it (FR-044, SC-006).
//
// One benchmark stands registered, so a mode that fell through to the run
// path would print a run row: the checks that own the whole of the output
// then fail, which is what makes the reading "no benchmark ran" a check
// and not an assumption (SC-005).
//
// The document cases of T044 write their file into the working directory
// the registered command runs in, beside the two stream captures, and each
// case owns a path of its own so a file an earlier case wrote cannot answer
// for a write that stands absent. The schema reaches the case through the
// fixture directory argument the command already passes: two levels above
// test/data stands the repository root, and `docs/schema/compare-v1.json`
// under it (D-14).
//
// The rules-file cases of T051 write their files the same way, each under a
// name of its own, and read the printed line back. The fault of a line the
// rule parser refuses is the file path, the raw line number and the text
// `sg::parseCompareRule` answers for that very text, joined in that order;
// the fault of a file the system cannot read is led by the option name and
// carries the reader's reason (FR-064, FR-065). Line numbers count the raw
// lines, so a comment and a blank line ahead of a refused rule hold the
// number the line prints (FR-062).
//
// Frameworkless check()/fail() convention.
// ============================================================================

#include <array>
#include <cstdio>
#include <fstream>
#include <initializer_list>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <unistd.h>

#include "detail/json_fixture.hpp"
#include "detail/json_report.hpp"
#include "detail/rdct_case.hpp"
#include "speedgun-ng/benchmark.hpp"

using sg::test::check;
using sg::test::fail;

namespace
{

constexpr const char* kOutPath = "harness_compare_cli_stdout.txt";
constexpr const char* kErrPath = "harness_compare_cli_stderr.txt";

// One path per document case, so no case reads the bytes an earlier case
// left behind (T044, FR-057, FR-058).
constexpr const char* kSchemaDocument = "harness_compare_cli_schema.json";
constexpr const char* kFirstRunDocument = "harness_compare_cli_first.json";
constexpr const char* kSecondRunDocument = "harness_compare_cli_second.json";
constexpr const char* kFitDocument = "harness_compare_cli_fit.json";
constexpr const char* kPlainDocument = "harness_compare_cli_plain.json";

// The document of the pass-field pair case, written at run time for the same
// reason (specs/047-loader-cross-field FR-008, D-21).
constexpr const char* kPassFieldDocument = "harness_compare_cli_passfield.json";

// One path per document of the two top-down fault cases, for the same reason:
// the document that carries the tree, the document whose tree leaves the
// level-1 node out, and the document a run wrote with no option, which carries
// no top-down object at all (T058, specs/042-topdown FR-038, FR-039).
constexpr const char* kTreeDocument = "harness_compare_cli_topdown_tree.json";
constexpr const char* kPartialDocument =
    "harness_compare_cli_topdown_partial.json";
constexpr const char* kTreelessDocument =
    "harness_compare_cli_topdown_treeless.json";

// One path per document of the detector cases, for the same reason: the
// document whose tracer record carries the smaller gap, and the document
// whose tracer record carries the larger one (T032, specs/048 FR-028).
constexpr const char* kTracerBaseDocument =
    "harness_compare_cli_tracer_base.json";
constexpr const char* kTracerMoveDocument =
    "harness_compare_cli_tracer_move.json";

// One path per rules file, for the same reason (T051, FR-061, FR-062,
// FR-063, FR-064, FR-065).
constexpr const char* kThreeRuleFile = "harness_compare_cli_three_rules.txt";
constexpr const char* kCommentRuleFile =
    "harness_compare_cli_comment_rules.txt";
constexpr const char* kCountedRuleFile =
    "harness_compare_cli_counted_rules.txt";
constexpr const char* kRefusedRuleFile = "harness_compare_cli_refused_rule.txt";
constexpr const char* kNestedRuleTarget = "harness_compare_cli_other_rules.txt";
constexpr const char* kAbsentRuleFile = "harness_compare_cli_absent_rules.txt";
constexpr const char* kCommandLineRuleFile =
    "harness_compare_cli_order_file.txt";
constexpr const char* kOptionFile = "harness_compare_cli_options_file.txt";
constexpr const char* kOptionFileRuleFile =
    "harness_compare_cli_option_nested.txt";

// The three rule texts of the rules-file cases, in the order each file
// writes them: the first bound sits below the pass pair's change, the other
// two sit above it, so a row's state word reads as the bound of the line
// that wrote it (T051, FR-061).
constexpr std::array<const char*, 3> kThreeRuleTexts = {
    "time@median:lower:1%", "time@median:lower:5%", "time@median:lower:50%"};

// The two streams and the status of one entry-point call.
struct ModeRun
{
  int status;
  std::string out;
  std::string err;
};

// One entry-point call with both streams captured, the redirect shape of
// `harness_cli_test.cpp`. The mode prints its table on standard output and
// its one-line faults on standard error, so both are read back.
auto runMode(const std::vector<std::string>& arguments) -> ModeRun
{
  std::vector<char*> argv;
  argv.push_back(const_cast<char*>("harness_compare_cli_test"));
  for (const auto& argument : arguments) {
    argv.push_back(const_cast<char*>(argument.c_str()));
  }

  const int savedOut = dup(STDOUT_FILENO);
  const int savedErr = dup(STDERR_FILENO);
  if (savedOut < 0 || std::freopen(kOutPath, "w", stdout) == nullptr) {
    fail("the standard output of the mode redirects");
  }
  if (savedErr < 0 || std::freopen(kErrPath, "w", stderr) == nullptr) {
    fail("the standard error of the mode redirects");
  }
  ModeRun run {
      sg::speedgunMain(static_cast<int>(argv.size()), argv.data()), {}, {}};
  std::fflush(stdout);
  std::fflush(stderr);
  if (dup2(savedOut, STDOUT_FILENO) < 0 || dup2(savedErr, STDERR_FILENO) < 0) {
    fail("the two streams restore");
  }
  close(savedOut);
  close(savedErr);
  run.out = sg::test::readText(kOutPath);
  run.err = sg::test::readText(kErrPath);
  return run;
}

// The non-empty lines of one captured stream, in order.
auto linesOf(const std::string& text) -> std::vector<std::string>
{
  std::vector<std::string> lines;
  std::istringstream stream(text);
  std::string line;
  while (std::getline(stream, line)) {
    if (!line.empty()) {
      lines.push_back(line);
    }
  }
  return lines;
}

auto containsAll(const std::string& text,
                 std::initializer_list<const char*> needles) -> bool
{
  for (const char* needle : needles) {
    if (text.find(needle) == std::string::npos) {
      return false;
    }
  }
  return true;
}

auto endsWith(const std::string& text, const std::string& tail) -> bool
{
  return text.size() >= tail.size()
      && text.compare(text.size() - tail.size(), tail.size(), tail) == 0;
}

// The observed output of a case, for the reader of a failure.
auto dump(const char* what, const ModeRun& run) -> void
{
  std::fprintf(stderr,
               "%s answered %d with:\n--- stdout ---\n%s--- stderr ---\n%s",
               what,
               run.status,
               run.out.c_str(),
               run.err.c_str());
}

// One rules file written in the working directory the registered command
// runs in, beside the two stream captures: the rules-file cases own their
// own bytes the way the document cases of T044 own theirs. A line written
// as the empty text stands blank in the file, and every line carries its
// own end of line (T051, FR-061, FR-062).
auto writeRulesFile(const char* path,
                    std::initializer_list<const char*> lines) -> std::string
{
  std::string text;
  for (const char* line : lines) {
    text += line;
    text += '\n';
  }
  sg::test::writeText(path, text);
  return std::string(path);
}

// T051, FR-061, SC-006: `--compare-rules=` reads one rule per line, and the
// rows follow that line order. Three rules over the fit pair answer six
// rows: the three of `bmGate` in file order, each carrying the bound its own
// line wrote, then the three of `bmGateFit` answering `SKIPPED`. The same
// three rules written as repeated `--compare-rule` options answer the same
// table byte for byte and the same status, which is what SC-006 states.
auto threeFileRulesAnswerTheirRowsInLineOrder(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_fit_base.json";
  const std::string contender = data + "/gate_fit_contender.json";
  const std::string pair = "--compare=" + baseline + "," + contender;
  const std::string file = writeRulesFile(
      kThreeRuleFile,
      {kThreeRuleTexts[0], kThreeRuleTexts[1], kThreeRuleTexts[2]});
  const ModeRun fromFile = runMode({pair, "--compare-rules=" + file});

  check(fromFile.status == 1,
        "the file whose first bound sits below the pair's change answers "
        "status 1 (FR-061, FR-052)");
  check(fromFile.err.empty(),
        "a readable rules file prints nothing on standard error (FR-061)");

  const ModeRun fromOptions =
      runMode({pair,
               std::string("--compare-rule=") + kThreeRuleTexts[0],
               std::string("--compare-rule=") + kThreeRuleTexts[1],
               std::string("--compare-rule=") + kThreeRuleTexts[2]});
  check(fromOptions.status == fromFile.status,
        "the rules file and the repeated options answer one status (SC-006)");
  check(fromFile.out == fromOptions.out,
        "the rules file and the repeated options answer the same table byte "
        "for byte (SC-006, FR-061)");

  const std::vector<std::string> lines = linesOf(fromFile.out);
  if (lines.size() != 9) {
    dump("the three-rule file over the fit pair", fromFile);
  }
  check(lines.size() == 9,
        "two header lines, the column line and six rows are the whole of the "
        "output, one row per rule per benchmark of the pair (FR-061, SC-005)");
  if (lines.size() != 9) {
    return;
  }
  for (std::size_t index = 0; index < kThreeRuleTexts.size(); ++index) {
    const std::string& row = lines[3 + index];
    check(row.rfind("bmGate ", 0) == 0
              && row.find(kThreeRuleTexts[index]) != std::string::npos,
          "the row of the readable benchmark carries the rule of the file "
          "line at that position, in the order the file writes them (FR-061)");
    check(endsWith(row, index == 0 ? "REGRESSED" : "OK"),
          "the state word of that row answers the bound of the rule its file "
          "line wrote (FR-061, FR-054)");
    const std::string& fitRow = lines[6 + index];
    check(fitRow.rfind("bmGateFit", 0) == 0
              && fitRow.find(kThreeRuleTexts[index]) != std::string::npos
              && endsWith(fitRow, "SKIPPED"),
          "the fit entry answers SKIPPED for the rule of the same file line "
          "(FR-061, FR-011, spec D-20)");
  }
}

// T051, FR-062: a line whose first non-space character is `#` is a comment
// and a blank line sets no rule, so the table holds the rows of the rules
// the file spells and nothing else. The same six lines with the last one
// replaced by a rule the parser refuses answer the fault at line 6: the
// comment and blank lines count, so the number is the raw line number.
auto aCommentAndABlankLineSetNoRuleAndHoldTheLineNumber(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const std::string pair = "--compare=" + baseline + "," + contender;

  const std::string counted = writeRulesFile(kCountedRuleFile,
                                             {"# the bounds this gate keeps",
                                              "",
                                              kThreeRuleTexts[0],
                                              "   # indented under nothing",
                                              "",
                                              "compare-rules=other.txt"});
  const ModeRun fault = runMode({pair, "--compare-rules=" + counted});
  const auto parser = sg::parseCompareRule("compare-rules=other.txt");
  if (parser.has_value()) {
    fail("the rule parser reads a nesting line as a rule");
    return;
  }
  const std::vector<std::string> faultLines = linesOf(fault.out + fault.err);
  if (faultLines.size() != 1) {
    dump("the refused rule standing at raw line 6", fault);
  }
  check(faultLines.size() == 1,
        "the refused line answers one line and no table (FR-064, SC-003)");
  if (faultLines.size() != 1) {
    return;
  }
  check(faultLines[0] == counted + ":6: " + parser.error(),
        "the number in that line counts the comment and the blank lines, so "
        "it is the raw line number of the refused rule (FR-062, FR-064)");

  const std::string commented = writeRulesFile(kCommentRuleFile,
                                               {"# the bounds this gate keeps",
                                                "",
                                                kThreeRuleTexts[0],
                                                "   # indented under nothing",
                                                "",
                                                kThreeRuleTexts[2]});
  const ModeRun run = runMode({pair, "--compare-rules=" + commented});

  check(run.status == 1,
        "the file of two rules and two comments answers the verdict of the "
        "tighter bound (FR-062, FR-052)");
  check(run.err.empty(),
        "a comment line and a blank line answer no fault (FR-062)");
  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 5) {
    dump("the file with a comment and a blank line", run);
  }
  check(lines.size() == 5,
        "the comment lines and the blank lines set no rule, so two rows stand "
        "beside the three header lines (FR-062, SC-005)");
  if (lines.size() != 5) {
    return;
  }
  check(lines[3].rfind("bmGate ", 0) == 0
            && lines[3].find(kThreeRuleTexts[0]) != std::string::npos
            && endsWith(lines[3], "REGRESSED"),
          "the first row answers the rule of the first rule line (FR-061, "
          "FR-062)");
  check(lines[4].rfind("bmGate ", 0) == 0
            && lines[4].find(kThreeRuleTexts[2]) != std::string::npos
            && endsWith(lines[4], "OK"),
          "the second row answers the rule of the second rule line, past the "
          "comment and the blank line between them (FR-061, FR-062)");
}

// T051, FR-061, FR-064, SC-003: a rules file holds rules alone. The line
// `compare-rules=other.txt` names a file that stands readable and carries
// one good rule, and the reader answers no table for it: the line reaches
// the rule parser, which refuses it, and the printed line is the file, the
// line number and the parser's own text for that text, joined in that order
// at status 2.
auto aRulesLineNamingAnotherFileAnswersTheParserFault(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const std::string pair = "--compare=" + baseline + "," + contender;

  const std::string target =
      writeRulesFile(kNestedRuleTarget, {kThreeRuleTexts[2]});
  const std::string nesting = "compare-rules=" + target;
  const std::string refused =
      writeRulesFile(kRefusedRuleFile, {nesting.c_str()});
  const ModeRun run = runMode({pair, "--compare-rules=" + refused});

  const auto parser = sg::parseCompareRule(nesting);
  if (parser.has_value()) {
    fail("the rule parser reads a nesting line as a rule");
    return;
  }

  check(run.status == 2,
        "a rules line that names another file answers status 2 (FR-061, "
        "FR-064, SC-003)");
  const std::vector<std::string> lines = linesOf(run.out + run.err);
  if (lines.size() != 1) {
    dump("the rules line that names another file", run);
  }
  check(lines.size() == 1,
        "the refused line answers exactly one line (FR-064, SC-003)");
  if (lines.size() != 1) {
    return;
  }
  check(lines[0] == refused + ":1: " + parser.error(),
        "that line names the file, the line number and the fault the rule "
        "parser itself answers for that text (FR-064)");
  check(run.out.find("benchmark") == std::string::npos
            && run.out.find("iterations=") == std::string::npos,
        "the refused line prints no table and runs no benchmark (SC-003, "
        "SC-005)");
}

// T051, FR-065: a rules file the system cannot read answers one line led by
// the option name, naming the path and the reason the open answered, at
// status 2. The path stands in the line as the option spelled it.
auto anUnreadableRulesFileNamesThePathAndItsReason(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const std::string pair = "--compare=" + baseline + "," + contender;
  const std::string absent = kAbsentRuleFile;
  const ModeRun run = runMode({pair, "--compare-rules=" + absent});

  check(run.status == 2,
        "a rules file the system cannot read answers status 2 (FR-065, "
        "SC-003)");
  const std::vector<std::string> lines = linesOf(run.out + run.err);
  if (lines.size() != 1) {
    dump("the rules file the system cannot read", run);
  }
  check(lines.size() == 1,
        "the unreadable rules file answers exactly one line (FR-065, SC-003)");
  if (lines.size() != 1) {
    return;
  }
  const std::string lead =
      "--compare-rules: the file '" + absent + "' cannot be opened: ";
  check(lines[0].rfind(lead, 0) == 0,
        "that line carries the option name, the path and the open the system "
        "refused, in the shape the contract states (FR-065)");
  check(lines[0].size() > lead.size(),
        "the line names the reason the open answered (FR-065)");
  check(run.out.find("benchmark") == std::string::npos
            && run.out.find("iterations=") == std::string::npos,
        "the unreadable rules file prints no table and runs no benchmark "
        "(SC-003, SC-005)");
}

// T051, FR-063 as this round reads it: the highest source that names a rule
// settles the whole list, so the command line's own `--compare-rule` options
// and the file its `--compare-rules` names stand, while the `compare-rule`
// line of the `--options` file and the file that line names drop. Within the
// command line the order is the order it spelled its rules in. Four bounds no
// longer answer four rows: two rows stand, and the two dropped bounds reach
// nothing.
auto theCommandLineSourceSettlesTheRuleList(const std::string& data) -> void
{
  // The fail pair carries a nine percent change, so both bounds of this case
  // sit below it and every row answers `REGRESSED`. The wider bounds of the
  // lower sources would have left rows standing at `OK` (FR-063).
  const std::string baseline = data + "/gate_fail_base.json";
  const std::string contender = data + "/gate_fail_contender.json";
  const std::string pair = "--compare=" + baseline + "," + contender;

  const std::string commandFile =
      writeRulesFile(kCommandLineRuleFile, {"time@median:lower:2%"});
  const std::string nestedFile =
      writeRulesFile(kOptionFileRuleFile, {"time@median:lower:4%"});
  const std::string optionFile =
      writeRulesFile(kOptionFile,
                     {"compare-rule=time@median:lower:3%",
                      ("compare-rules=" + nestedFile).c_str()});

  const ModeRun run = runMode({pair,
                               "--compare-rule=time@median:lower:1%",
                               "--compare-rules=" + commandFile,
                               "--options=" + optionFile});

  check(run.status == 1,
        "both bounds sitting below the pair's change answer status 1 "
        "(FR-063, FR-052)");
  check(run.err.empty(), "the settled rule list prints no fault (FR-063)");
  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 5) {
    dump("the settled rule list of one pair", run);
  }
  check(lines.size() == 5,
        "the command line's two rules settle the list, so two rows stand "
        "beside the three header lines (FR-038, FR-063)");
  if (lines.size() != 5) {
    return;
  }
  const std::array<const char*, 2> kOrder = {"time@median:lower:1%",
                                             "time@median:lower:2%"};
  for (std::size_t index = 0; index < kOrder.size(); ++index) {
    const std::string& row = lines[3 + index];
    check(row.rfind("bmGate ", 0) == 0
              && row.find(kOrder[index]) != std::string::npos
              && endsWith(row, "REGRESSED"),
          "the row at that position carries the rule the command line "
          "spelled at that position (FR-035, FR-063)");
  }
  // The two lower sources contribute nothing: neither bound of the option
  // file, nor of the file that option file names, reaches a row (FR-038,
  // FR-063).
  check(run.out.find("lower:3%") == std::string::npos
            && run.out.find("lower:4%") == std::string::npos,
        "the rules of the lower sources reach no row (FR-038, FR-063)");
}

// The pass pair: status 0, the header of FR-056, and one `OK` row whose
// change columns carry the percent and the absolute delta. The table is
// the whole of the output, so no benchmark ran (SC-001, SC-005).
auto thePassPairAnswersZeroWithOneOkRow(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender});

  check(run.status == 0, "the pass pair answers status 0 (SC-001, FR-052)");
  check(run.err.empty(),
        "the pass pair prints nothing on standard error (SC-005)");

  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 4) {
    dump("the pass pair", run);
  }
  check(lines.size() == 4,
        "two header lines, one column line and one row are the whole of the "
        "output, so no benchmark ran (SC-005)");
  if (lines.size() != 4) {
    return;
  }

  // FR-056: the header names the two files and, for each report, the
  // speedgun version and the schema version the load call read.
  sg::test::RdctCase cCompareCliHeaders(
      "harness_compare_cli_test", "compare_cli.headers", sg::test::failures);
  check(lines[0].rfind("compare: baseline ", 0) == 0
            && containsAll(lines[0],
                           {baseline.c_str(), "speedgun 0.14.0", "schema 1.0"}),
        "the baseline header line names the file, its speedgun version and "
        "its schema version (FR-056)");
  check(lines[1].rfind("compare: contender ", 0) == 0
            && containsAll(lines[1],
                           {contender.c_str(), "speedgun 0.15.0", "schema 1.0"}),
        "the contender header line names the file, its speedgun version and "
        "its schema version (FR-056)");
  check(containsAll(lines[2],
                    {"benchmark",
                     "rule",
                     "baseline",
                     "contender",
                     "change%",
                     "change",
                     "state"}),
        "the column line names the seven columns of FR-053");

  // SC-005: the mode runs no benchmark, so no run row stands anywhere.
  check(run.out.find("iterations=") == std::string::npos
            && run.out.find("time/iter") == std::string::npos,
        "the output carries no benchmark row (SC-005)");

  // SC-001: the one row of the default rule answers `OK` and carries both
  // values and both change columns.
  check(lines[3].rfind("bmGate", 0) == 0
            && containsAll(lines[3],
                           {"time@median:lower:5%",
                            "1000.000 ns",
                            "1030.000 ns",
                            "+3.000%",
                            "+30.000 ns"})
            && endsWith(lines[3], "OK"),
        "the pass row names the benchmark, the default rule, the two values, "
        "the percent and the absolute delta, and answers OK (SC-001, FR-053, "
        "FR-054)");
}

// T061, FR-049: `--compare-rule` repeats and the rules keep the order the
// flags give them. Two rules over the pass pair answer two rows of one
// benchmark in flag order, and the tighter bound of the first flag is the
// one that fails the run.
auto twoWrittenRulesAnswerTwoRowsInFlagOrder(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender,
                               "--compare-rule=time@median:lower:1%",
                               "--compare-rule=time@median:lower:50%"});

  check(run.err.empty(), "two written rules print no fault (FR-049)");
  check(run.status == 1,
        "the tighter bound of the first flag fails the run (SC-002, FR-052)");

  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 5) {
    dump("two written rules", run);
  }
  check(lines.size() == 5,
        "two header lines, one column line and two rows are the whole of the "
        "output (SC-005)");
  if (lines.size() != 5) {
    return;
  }
  check(lines[3].rfind("bmGate", 0) == 0
            && lines[3].find("time@median:lower:1%") != std::string::npos
            && endsWith(lines[3], "REGRESSED"),
        "the first row answers the rule the first flag wrote (FR-049)");
  check(lines[4].rfind("bmGate", 0) == 0
            && lines[4].find("time@median:lower:50%") != std::string::npos
            && endsWith(lines[4], "OK"),
        "the second row answers the rule the second flag wrote, in the order "
        "the flags stand (FR-049)");
}

// The fail pair: the contender sits 9 percent behind the default rule, so
// the row prints `REGRESSED` and the status is 1 (SC-002).
auto theFailPairAnswersOneWithARegressedRow(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_fail_base.json";
  const std::string contender = data + "/gate_fail_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender});

  check(run.status == 1,
        "the regression verdict answers status 1 (SC-002, FR-052)");
  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 4) {
    dump("the fail pair", run);
  }
  check(lines.size() == 4,
        "the regression prints the table and nothing else (SC-005)");
  if (lines.size() != 4) {
    return;
  }
  check(endsWith(lines[3], "REGRESSED")
            && containsAll(lines[3],
                           {"1000.000 ns",
                            "1090.000 ns",
                            "+9.000%",
                            "+90.000 ns"}),
        "the fail row prints REGRESSED with the two values and both change "
        "columns (SC-002, FR-053, FR-054)");
}

// D-19: a batch filter that leaves the pair with no shared name answers
// one line saying the pair matched nothing, at status 0 and with no table.
auto aFilterMatchingNothingAnswersZeroWithOneLine(const std::string& data)
    -> void
{
  sg::test::RdctCase cCompareCliFilterLimits("harness_compare_cli_test",
                                             "compare_cli.filter_limits",
                                             sg::test::failures);
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run =
      runMode({"--filter=zzz", "--compare=" + baseline + "," + contender});

  check(run.status == 0,
        "a pair the filter empties answers status 0 (D-19, FR-052)");
  const std::vector<std::string> lines = linesOf(run.out + run.err);
  if (lines.size() != 1) {
    dump("the empty pair", run);
  }
  check(lines.size() == 1,
        "the empty pair answers one line and prints no table (D-19)");
  if (lines.size() != 1) {
    return;
  }
  check(lines[0].find("match") != std::string::npos
            && lines[0].find("nothing") != std::string::npos,
        "that line says the pair matched nothing (D-19)");
}

// T028, FR-049, spec D-6: a written rule carries its scope as the trailing
// filter field, and that field is a search over the whole instance name
// (FR-024), so `bmGate` reaches both names of the fit pair. The readable
// benchmark answers one entry carrying its values, the complexity fit entry
// answers `SKIPPED` with no values beside it, and the run answers 0 while
// strict mode stands off (FR-011, spec D-20). The written rule replaces the
// default rule, so each name answers exactly one row (FR-034).
auto aScopedRuleAnswersOneRowAndTheFitEntry(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_fit_base.json";
  const std::string contender = data + "/gate_fit_contender.json";
  const ModeRun run = runMode({"--compare-rule=time@median:lower:5%:bmGate",
                               "--compare=" + baseline + "," + contender});

  check(run.status == 0,
        "a scoped rule over the fit pair answers status 0 while strict mode "
        "stands off (SC-003, FR-011)");
  check(run.err.empty(),
        "the scoped rule prints nothing on standard error (SC-003)");

  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 5) {
    dump("the scoped rule over the fit pair", run);
  }
  check(lines.size() == 5,
        "the two header lines, the column line and two rows are the whole of "
        "the output, so the default rule stands absent beside a written rule "
        "(FR-034, SC-005)");
  if (lines.size() != 5) {
    return;
  }

  check(lines[3].rfind("bmGate ", 0) == 0
            && containsAll(lines[3],
                           {"time@median:lower:5%:bmGate",
                            "1000.000 ns",
                            "1030.000 ns",
                            "+3.000%",
                            "+30.000 ns"})
            && endsWith(lines[3], "OK"),
        "the named benchmark answers one entry carrying the written rule, the "
        "two values and both change columns, and answers OK (SC-003, FR-049, "
        "FR-053, FR-054)");
  check(lines[4].rfind("bmGateFit", 0) == 0
            && lines[4].find("time@median:lower:5%:bmGate") != std::string::npos
            && lines[4].find("n/a") != std::string::npos
            && endsWith(lines[4], "SKIPPED"),
        "the fit entry answers SKIPPED with no values beside it (FR-011, "
        "spec D-20)");
}

// T028, FR-039: a written rule whose filter reaches no benchmark in either
// report stops the run before any value is read: one line naming the rule
// and that filter, status 2, and no table.
auto aScopedRuleMatchingNothingAnswersTheNoMatchFault(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare-rule=time@median:lower:5%:nosuch",
                               "--compare=" + baseline + "," + contender});

  check(run.status == 2,
        "a rule filter that matches neither report answers status 2 (FR-039, "
        "FR-052, SC-004)");
  const std::vector<std::string> lines = linesOf(run.out + run.err);
  if (lines.size() != 1) {
    dump("the no-match rule", run);
  }
  check(lines.size() == 1,
        "the no-match rule answers one line and prints no table (FR-039, "
        "SC-004)");
  if (lines.size() != 1) {
    return;
  }
  check(lines[0].find("time@median:lower:5%:nosuch") != std::string::npos
            && lines[0].find("nosuch") != std::string::npos
            && lines[0].find("match") != std::string::npos,
        "that line names the rule text and the filter that matched nothing "
        "(FR-039)");
  {
    sg::test::RdctCase cCompareCliNoBenchmark("harness_compare_cli_test",
                                              "compare_cli.no_benchmark",
                                              sg::test::failures);
    check(run.out.find("benchmark") == std::string::npos
            && run.out.find("iterations=") == std::string::npos,
        "the no-match rule prints no table and runs no benchmark (SC-004, "
        "SC-005)");
  }
}

// FR-048, FR-051: `--compare` with no comma, with an empty baseline side
// or with an empty contender side is a usage fault of the shape of the
// existing ones: one line naming the option and the text read, status 2,
// and no table.
auto aCompareWithNoPairAnswersTheUsageFault(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  for (const std::string& text : {baseline, "," + contender, baseline + ","}) {
    const ModeRun run = runMode({"--compare=" + text});

    check(run.status == 2,
          "a --compare that names no pair answers status 2 (FR-048, FR-051)");
    const std::vector<std::string> lines = linesOf(run.out + run.err);
    if (lines.size() != 1) {
      dump("the usage fault", run);
    }
    {
      sg::test::RdctCase cCompareCliUsageFault("harness_compare_cli_test",
                                               "compare_cli.usage_fault",
                                               sg::test::failures);
      check(lines.size() == 1,
            "the usage fault prints one line and no table (FR-051, SC-004)");
      if (lines.size() != 1) {
        continue;
      }
      check(lines[0].find("--compare") != std::string::npos
                && lines[0].find(text) != std::string::npos,
            "the usage line names the option and the text it read (FR-051)");
      check(run.out.find("iterations=") == std::string::npos,
            "the usage fault runs no benchmark (SC-005)");
    }
  }
}

// T032, FR-051, SC-004: the answer shape every fault row of the quickstart
// command table carries: status 2, exactly one line naming the fault across
// the two streams, and no table anywhere. `what` labels the case for the
// dump; `needles` name what that one line must carry.
auto oneFaultLine(const ModeRun& run,
                  const char* what,
                  std::initializer_list<const char*> needles) -> void
{
  check(run.status == 2, "the fault answers status 2 (FR-051, SC-004)");
  const std::vector<std::string> lines = linesOf(run.out + run.err);
  if (lines.size() != 1) {
    dump(what, run);
  }
  check(lines.size() == 1, "the fault answers exactly one line (FR-051)");
  if (lines.size() != 1) {
    return;
  }
  check(containsAll(lines[0], needles),
        "that line names the fault the contract carries (FR-051)");
  check(run.out.find("benchmark") == std::string::npos
            && run.out.find("iterations=") == std::string::npos,
        "the fault prints no table and runs no benchmark (SC-004, SC-005)");
}

// specs/047-loader-cross-field FR-008, D-21: a pair fault of the loader reaches
// the comparison as the one line the load call answers, quoted beside the path
// of the document it read. No committed fixture carries a pass-field
// disagreement of schema major 1, so the document stands written at run time
// the way the top-down cases write theirs; the fixture of major 2 keeps its own
// answer, because the version gate stands ahead of the entry read.
auto aPassFieldDisagreementAnswersOneQuotedLine(const std::string& data) -> void
{
  sg::test::RdctCase cCompareCliPairFault(
      "harness_compare_cli_test", "compare_cli.pair_fault", sg::test::failures);
  sg::BenchmarkResult entry;
  entry.name = "bmGate";
  entry.suite = "bmGate";
  entry.caseName = "bmGate";
  entry.outcome = sg::RunOutcome::MEASURED;
  entry.metricLabels = {"work"};
  // The pair the loader refuses: AUTO names a count of 0, and the tag beside a
  // count of 1 stands past the pair, so the method refusal is the first fault.
  entry.metricMethod = sg::MetricMethod::AUTO;
  entry.passCount = 1U;
  auto& row = entry.rows.emplace_back();
  row.kind = sg::RowKind::REPETITION;
  row.timePerIterationNs = 1000.0;
  row.cpuTimePerIterationNs = 1000.0;
  row.metrics.push_back(sg::MetricValue {
      .value = 1.0,
      .runningRatio = 1.0,
      .scaled = true,
      .availability = sg::counters::Availability::COUNTABLE,
      .pass = 0U,
  });

  sg::ReportData document;
  document.results.push_back(entry);
  document.rowRaw.push_back({});
  document.contextRaw.push_back({});
  check(sg::detail::writeReport(kPassFieldDocument, document),
        "the writer wrote the document of the pair case (FR-008)");

  const ModeRun run = runMode({"--compare=" + data + "/gate_ok_base.json,"
                               + std::string(kPassFieldDocument)});
  oneFaultLine(run,
               "the entry whose method disagrees with its pass count",
               {"/benchmarks/0/metricMethod",
                "the method 'AUTO' disagrees with the pass count",
                "/benchmarks/0/passCount"});
}

// T032, FR-021, FR-051: a rule text whose threshold field carries a bare
// number is rejected where the option is read, before either document is
// opened. The line names the rule text and the threshold field of the fault.
auto aRuleWithABareThresholdAnswersTheThresholdFault(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare-rule=time@median:lower:5",
                               "--compare=" + baseline + "," + contender});

  oneFaultLine(run,
               "the rule with a bare threshold",
               {"time@median:lower:5", "threshold"});
}

// T032, FR-039, FR-051: a rule whose filter reaches no benchmark in either
// report stops before any value is read. The line names the whole rule text,
// the filter and the fact that it selects nothing.
auto aRuleFilterReachingNothingAnswersTheNoMatchFault(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run =
      runMode({"--compare-rule=time@median:lower:5%:nothing-matches",
               "--compare=" + baseline + "," + contender});

  oneFaultLine(
      run,
      "the rule filter that reaches nothing",
      {"time@median:lower:5%:nothing-matches", "nothing-matches", "match"});
}

// T032, D-13, FR-051, SC-013: the pairing reads the major of the schema
// version, so the committed `1.0` baseline compares against the `1.1`
// contender with the pass keys: the pair answers the table with its `OK`
// row at status 0, and the two header lines name the two versions.
auto aMinorSchemaVersionPairAnswersAnOkRow(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_schema_11.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender});

  check(run.status == 0,
        "a pair that shares its schema major answers status 0 (SC-013, D-13)");
  check(run.err.empty(), "the pair across the minor prints no fault (D-13)");

  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 4) {
    dump("the pair across the schema minor", run);
  }
  check(lines.size() == 4,
        "the pair across the minor answers the table and nothing else "
        "(SC-005)");
  if (lines.size() != 4) {
    return;
  }
  check(containsAll(lines[0], {"speedgun 0.14.0", "schema 1.0"})
            && containsAll(lines[1], {"speedgun 0.16.0", "schema 1.1"}),
        "the two header lines name the two schema versions the pair carries "
        "(FR-056)");
  check(containsAll(lines[3], {"bmGate", "time@median:lower:5%", "1000.000 ns"})
            && endsWith(lines[3], "OK"),
        "the row of the pair across the minor answers OK (SC-013, FR-054)");
  check(run.out.find("REGRESSED") == std::string::npos
            && run.out.find("NOISY") == std::string::npos,
        "no row of the pair across the minor carries another word (SC-013)");
}

// T032, FR-006, FR-051, SC-013: a document of a major the reader does not
// know is refused inside the load call, before the pair reaches the
// pairing. The one line names the path and the version it carries.
auto aForeignSchemaMajorAnswersTheLoadFault(const std::string& data) -> void
{
  const std::string contender = data + "/gate_schema_20.json";
  const ModeRun run =
      runMode({"--compare=" + data + "/gate_ok_base.json," + contender});

  oneFaultLine(run,
               "the document of another schema major",
               {"gate_schema_20.json", "schema version", "2.0"});
}

// T032, FR-006, FR-051: a path the reader cannot open answers one line
// naming that path and the reader's own reason, at status 2, with no table.
auto aMissingDocumentAnswersTheLoadFault(const std::string& data) -> void
{
  const std::string missing = data + "/gate_nowhere.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare=" + missing + "," + contender});

  oneFaultLine(run, "the missing document", {missing.c_str(), "opened"});
}

// T032, FR-031, FR-051: a percent of a baseline that stands at zero holds no
// value, so a rule carrying the relative test measures this pair not at all
// and the walk stops where the value is read: one line naming the rule, the
// benchmark and the value that stands at zero, at status 2, with no table.
auto aRelativeRuleOverAZeroBaselineAnswersTheZeroFault(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_zerobase_base.json";
  const std::string contender = data + "/gate_zerobase_contender.json";
  const std::string ruleText = "time@median:lower:5%";
  const ModeRun run = runMode({"--compare-rule=" + ruleText,
                               "--compare=" + baseline + "," + contender});

  oneFaultLine(run,
               "the zero baseline under a relative threshold",
               {ruleText.c_str(), "bmGate", "zero"});

  // The value the rule reads stands in that line beside the zero, past the
  // rule text that carries its name as well.
  const std::vector<std::string> lines = linesOf(run.out + run.err);
  if (lines.size() != 1) {
    return;
  }
  const std::size_t ruleAt = lines[0].find(ruleText);
  const std::size_t past =
      ruleAt == std::string::npos ? 0 : ruleAt + ruleText.size();
  check(lines[0].find("time", past) != std::string::npos,
        "the line names the value the rule reads and the zero it stands at "
        "(FR-031)");
}

// T032, FR-074, FR-051: `--json=` names the comparison document and the write
// runs before anything prints, so a path the file system refuses answers one
// line naming that path, at status 2, with no table beside it.
auto aRefusedComparisonDocumentAnswersTheWriteFault(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const std::string document = data + "/gate-no-such-directory/compare.json";
  const ModeRun run = runMode(
      {"--compare=" + baseline + "," + contender, "--json=" + document});

  oneFaultLine(
      run, "the refused comparison document", {document.c_str(), "opened"});
}

// The comparison schema file, reached through the fixture directory the
// registered command passes (D-14).
auto schemaOf(const std::string& data) -> std::string
{
  return data + "/../../docs/schema/compare-v1.json";
}

// T044, FR-057, FR-058, D-14: `--json=` in compare mode writes one document,
// and the harness checker of the report format answers no disagreement
// between those bytes and `docs/schema/compare-v1.json`. That checker
// compares the key set, the key order and the value kinds at every object,
// so this case also owns the E-10 key order of the written bytes. The table
// stands beside the document, so the write adds nothing to either stream.
auto theWrittenDocumentPassesTheComparisonSchema(const std::string& data)
    -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender,
                               std::string("--json=") + kSchemaDocument});

  check(run.status == 0,
        "the run that writes the document answers status 0 (FR-057, SC-001)");
  check(run.err.empty(),
        "the document write prints nothing on standard error (SC-005)");
  check(linesOf(run.out).size() == 4,
        "the table stands beside the written document, so the write adds no "
        "line and runs no benchmark (FR-053, SC-005)");

  const std::string document = sg::test::readText(kSchemaDocument);
  if (document.empty()) {
    std::fprintf(
        stderr, "the document at '%s' holds no bytes\n", kSchemaDocument);
  }
  {
    sg::test::RdctCase cCompareCliJsonDocument("harness_compare_cli_test",
                                               "compare_cli.json_document",
                                               sg::test::failures);
    check(!document.empty(),
          "the mode wrote a document at the --json= path (FR-057)");
  }

  const auto answer = sg::detail::checkReport(schemaOf(data), document);
  if (!answer.has_value()) {
    std::fprintf(stderr,
                 "checkReport answered '%s' over:\n%s\n",
                 answer.error().c_str(),
                 document.c_str());
  }
  {
    sg::test::RdctCase cCompareCliSchemaChecked("harness_compare_cli_test",
                                                "compare_cli.schema_checked",
                                                sg::test::failures);
    check(answer.has_value(),
        "the written bytes hold no disagreement with the key set, the key "
        "order and the value kinds of docs/schema/compare-v1.json (FR-057, "
        "FR-058, D-14, E-10)");
  }
}

// T044, FR-058, SC-009: the document holds the comparison the call answered
// and nothing that moves between two runs, so two runs of one command write
// the same bytes.
auto twoRunsWriteByteIdenticalDocuments(const std::string& data) -> void
{
  const std::string pair = "--compare=" + data + "/gate_ok_base.json," + data
      + "/gate_ok_contender.json";
  const ModeRun first =
      runMode({pair, std::string("--json=") + kFirstRunDocument});
  const ModeRun second =
      runMode({pair, std::string("--json=") + kSecondRunDocument});

  check(first.status == 0 && second.status == 0,
        "both runs of the one command answer status 0 (FR-058)");

  const std::string firstBytes = sg::test::readText(kFirstRunDocument);
  const std::string secondBytes = sg::test::readText(kSecondRunDocument);
  if (firstBytes.empty() || firstBytes != secondBytes) {
    std::fprintf(stderr,
                 "first run wrote %zu bytes, second run wrote %zu\n",
                 firstBytes.size(),
                 secondBytes.size());
  }
  {
    sg::test::RdctCase cCompareCliIdenticalBytes("harness_compare_cli_test",
                                                 "compare_cli.identical_bytes",
                                                 sg::test::failures);
    check(!firstBytes.empty() && firstBytes == secondBytes,
          "the two runs wrote the same bytes at two paths (FR-058, SC-009)");
  }
}

// T044, FR-057, E-10, spec D-22: every entry of the document carries its
// state word, and a value the entry leaves unanswered stands `null`, the
// report format's unanswered form. The fit pair gives both shapes in one
// document: the readable benchmark answers `OK` with four values, the
// complexity fit entry answers `SKIPPED` with four nulls. The written rule
// travels the `rules` array in the text the option gave.
auto theDocumentCarriesStateWordsAndNulls(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_fit_base.json";
  const std::string contender = data + "/gate_fit_contender.json";
  const ModeRun run = runMode({"--compare-rule=time@median:lower:5%:bmGate",
                               "--compare=" + baseline + "," + contender,
                               std::string("--json=") + kFitDocument});

  check(run.status == 0,
        "the run that writes the fit document answers status 0 (FR-057)");

  const std::string document = sg::test::readText(kFitDocument);
  check(containsAll(document,
                    {"\"rules\":[\"time@median:lower:5%:bmGate\"]",
                     "\"state\":\"OK\"",
                     "\"state\":\"SKIPPED\"",
                     "\"baseline\":null,\"contender\":null,"
                     "\"changePercent\":null,\"changeAbsolute\":null"}),
        "the document carries the written rule, the two state words, and the "
        "four nulls of the entry that answers no value (FR-057, E-10, "
        "spec D-20)");

  const auto answer = sg::detail::checkReport(schemaOf(data), document);
  if (!answer.has_value()) {
    std::fprintf(stderr,
                 "checkReport answered '%s' over:\n%s\n",
                 answer.error().c_str(),
                 document.c_str());
  }
  check(answer.has_value(),
        "the nulls of the unanswered values stand inside the kinds the "
        "schema states for them (FR-057, D-14)");
}

// T044, FR-058, SC-009: the document holds the comparison and nothing that
// differs between two machines or two runs, so no date, host or pid stands
// in it. The schema leaves the top-level object open, so the checker lets
// such a key through and this case owns its absence.
auto theDocumentCarriesNoDateHostOrPid(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_ok_base.json";
  const std::string contender = data + "/gate_ok_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender,
                               std::string("--json=") + kPlainDocument});

  check(run.status == 0, "the run answers status 0 (FR-058, SC-001)");
  const std::string document = sg::test::readText(kPlainDocument);
  check(containsAll(document,
                    {"\"schemaVersion\"",
                     "\"speedgun\"",
                     "\"inputs\"",
                     "\"rules\"",
                     "\"entries\"",
                     "\"verdict\""}),
        "the document the byte-rule reads holds the six keys of E-10, so the "
        "absence below is read over a whole document (FR-057, E-10)");
  for (const char* key :
       {"\"date\"", "\"host\"", "\"pid\"", "\"timestamp\"", "\"user\""})
  {
    if (document.find(key) != std::string::npos) {
      std::fprintf(
          stderr, "the document carries %s:\n%s\n", key, document.c_str());
    }
    {
      sg::test::RdctCase cCompareCliNoVolatileKey("harness_compare_cli_test",
                                                  "compare_cli.no_volatile_key",
                                                  sg::test::failures);
      check(document.find(key) == std::string::npos,
          "the document carries no date, host or pid key beside the six the "
          "schema lists (FR-058, SC-009)");
    }
  }
}

// T042, SC-006, FR-044: the guard of D-11 reads the warning the contender
// carries and marks the row, and a marked row leaves the run passing. The
// table prints why beside the state word, naming which of the three
// conditions fired, and the two value columns and the two change columns
// stand where the pass pair leaves them.
auto theNoisyPairAnswersZeroWithItsReason(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_noisy_base.json";
  const std::string contender = data + "/gate_noisy_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender});

  check(run.status == 0,
        "a NOISY row leaves the run passing while the strict setting stands "
        "off (SC-006, FR-044, FR-052)");
  check(run.err.empty(),
        "the noisy pair prints nothing on standard error (SC-005)");

  const std::vector<std::string> lines = linesOf(run.out);
  if (lines.size() != 4) {
    dump("the noisy pair", run);
  }
  check(lines.size() == 4, "the noisy pair answers the table and nothing else");
  if (lines.size() != 4) {
    return;
  }
  check(lines[3].rfind("bmGate", 0) == 0
            && containsAll(lines[3],
                           {"time@median:lower:5%",
                            "1000.000 ns",
                            "1030.000 ns",
                            "+3.000%",
                            "+30.000 ns"}),
        "the noisy row carries the default rule, the two values and both "
        "change columns of the pass row, so the guard changes no number "
        "(FR-044)");

  const std::size_t stateAt = lines[3].find("NOISY");
  const std::size_t reasonAt = lines[3].find("reason=");
  {
    sg::test::RdctCase cCompareCliNoisyReason("harness_compare_cli_test",
                                              "compare_cli.noisy_reason",
                                              sg::test::failures);
    check(stateAt != std::string::npos,
          "the carried warning marks the row NOISY (SC-006, FR-041)");
    check(reasonAt != std::string::npos,
          "the table prints the reason beside the state word (FR-044)");
    if (stateAt == std::string::npos || reasonAt == std::string::npos) {
      return;
    }
    check(stateAt < reasonAt,
          "the reason stands after the state word of the row (FR-044)");
    check(
        lines[3].find("contender report carries a noise warning")
            != std::string::npos,
        "the reason names which of the three conditions fired, here the "
        "warning the contender report carries (SC-006, D-19)");
  }
}

// T042, SC-006, FR-045: `--compare-strict` over that same pair moves the
// verdict alone. The status answers 1, and the table stands byte for byte
// where the run without the option left it, so the word stays `NOISY` and
// the reason stays printed.
auto strictTurnsTheNoisyRowIntoAFailure(const std::string& data) -> void
{
  const std::string baseline = data + "/gate_noisy_base.json";
  const std::string contender = data + "/gate_noisy_contender.json";
  const std::string pair = "--compare=" + baseline + "," + contender;
  const ModeRun plain = runMode({pair});
  const ModeRun strict = runMode({pair, "--compare-strict"});

  check(plain.status == 0,
        "the noisy pair answers status 0 with the option absent (SC-006)");
  check(strict.status == 1,
        "the same pair answers status 1 with --compare-strict (SC-006, "
        "FR-045, FR-052)");
  check(strict.err.empty(),
        "the strict run prints its verdict in the table, so standard error "
        "stays empty (SC-005)");
  check(strict.out == plain.out,
        "the table of the strict run stands byte for byte where the run "
        "without the option left it, so the state word and the reason are "
        "unchanged (FR-044, FR-045)");

  const std::vector<std::string> lines = linesOf(strict.out);
  if (lines.size() != 4) {
    dump("the strict noisy pair", strict);
  }
  check(lines.size() == 4,
        "the strict run answers the table and nothing else (SC-005)");
  if (lines.size() != 4) {
    return;
  }
  check(lines[3].find("NOISY") != std::string::npos
            && lines[3].find("reason=") != std::string::npos,
        "the failing row still prints NOISY with its reason (FR-045, SC-006)");
}

// T055: the contender side of the load fault: the baseline reads and the
// contender does not, and the one line names the contender path (FR-051,
// E-09).
auto aMissingContenderAnswersTheLoadFault(const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare=" + data + "/gate_ok_base.json,"
                               + data + "/gate_absent_contender.json"});
  oneFaultLine(run,
               "the contender document the file system refuses",
               {"gate_absent_contender.json"});
}

// T055: a batch filter that is no regular expression faults before the
// pair is read, the same line the run path answers (D-12, FR-050,
// FR-051).
auto anInvalidBatchFilterAnswersTheFilterFault(const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json",
                               "--filter=["});
  oneFaultLine(run,
               "the batch filter that is no regular expression",
               {"--filter", "invalid regular expression"});
}

// T055: a comparison path the open accepts and the file system refuses
// on the write: /dev/full opens and refuses every byte, so the mode
// answers the write fault, one line naming the path, and no table
// (FR-074, E-10).
// T-1, FR-051, SC-004: a rule filter may hold a newline and still compile,
// so the fault that names the rule text is the line that carries it. The
// byte reaches the line as text, so the fault stands one line.
auto aRuleFilterWithANewlinePrintsOneLine(const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare-rule=time@median:lower:5%:a\nb",
                               "--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json"});
  oneFaultLine(
      run, "the rule whose filter holds a newline", {"the rule", "a\\nb"});
}

// T-1, FR-027, SC-004: an escape sequence inside a rule filter is no
// regular expression, and the fault names the filter. The byte reads as
// text, so a terminal reads the sequence and keeps the lines it shows.
auto aRuleFilterWithAnEscapePrintsOneLine(const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare-rule=time@median:lower:5%:\x1b(",
                               "--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json"});
  oneFaultLine(run,
               "the rule whose filter holds an escape sequence",
               {"is no regular expression", "\\x1b"});
  check(run.out.find('\x1b') == std::string::npos
            && run.err.find('\x1b') == std::string::npos,
        "no raw escape byte reaches either stream (FR-027)");
}

// T-1, FR-024, FR-051: the path of a compare document the file system
// refuses is quoted where it is read, so the mode's own line quotes the
// reader's text no second time. A backslash doubled twice reads as four.
auto aCompareDocumentPathIsQuotedOneTime(const std::string& data) -> void
{
  const ModeRun run =
      runMode({"--compare=a\\b/c\nd.json," + data + "/gate_ok_contender.json"});
  oneFaultLine(run,
               "the compare document whose path holds a backslash",
               {"cannot be opened"});
  std::size_t slashes = 0;
  for (const char letter : run.err) {
    slashes += static_cast<std::size_t>(letter == '\\');
  }
  check(slashes == 6, "the path of the document is quoted one time (FR-024)");
}

// T-1, FR-061, FR-074: the comparison document a run cannot write names
// its path, and a newline inside that path reaches the line as text.
auto aNewlineInAComparisonPathPrintsOneLine(const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json",
                               "--json=/no/such\ndir/r.json"});
  {
    sg::test::RdctCase cCompareCliRefusedPath("harness_compare_cli_test",
                                              "compare_cli.refused_path",
                                              sg::test::failures);
    check(run.status == 2,
        "the comparison file the file system refuses answers status 2 "
        "(FR-074)");
    const std::vector<std::string> lines = linesOf(run.err);
    check(lines.size() == 1,
          "the refused comparison file answers exactly one line (FR-061)");
    check(run.err.find("such\\ndir") != std::string::npos,
          "the path of the comparison file reaches the line as text (FR-024)");
  }
}

// T-1, FR-056: the header names the two texts each load call read. A
// document that states a schema version with a newline in it forges no
// extra line, because the version reaches the header as text.
auto aForgedSchemaVersionPrintsNoRawLine(const std::string& data) -> void
{
  const std::string text = sg::test::readText(data + "/gate_ok_contender.json");
  const std::size_t at = text.find("\"1.0\"");
  check(at != std::string::npos, "the fixture states its schema version");
  if (at == std::string::npos) {
    return;
  }
  const std::string forged =
      text.substr(0, at) + "\"1.3\\nforged\"" + text.substr(at + 5);
  const char* const forgedPath = "harness_compare_cli_forged.json";
  std::ofstream stream(forgedPath, std::ios::binary | std::ios::trunc);
  stream << forged;
  stream.close();
  const ModeRun run =
      runMode({"--compare=" + data + "/gate_ok_base.json," + forgedPath});
  check(run.status == 0, "the forged minor of major 1 still reads (FR-051)");
  check(run.out.find("\nforged") == std::string::npos,
        "the forged text forges no extra line of the header (FR-056)");
  check(run.out.find("1.3\\nforged") != std::string::npos,
        "the version the document states reads as text (FR-056)");
}

auto aFullDeviceRefusesTheWrittenDocument(const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json",
                               "--json=/dev/full"});
  check(run.status == 2, "the refused write answers status 2 (FR-074)");
  check(run.out.empty(), "the refused write prints no table (FR-074)");
  const std::vector<std::string> lines = linesOf(run.err);
  if (lines.size() != 1) {
    dump("the write the full device refuses", run);
  }
  check(lines.size() == 1,
        "the refused write answers exactly one line " "(FR-074)");
  if (lines.size() != 1) {
    return;
  }
  check(lines[0].find("/dev/full") != std::string::npos
            && lines[0].find("could not be written") != std::string::npos,
        "that line names the path and the write the file system refused "
        "(FR-074)");
}

// FR-030: the name cell and the rule-text cell stand quoted once at the
// print site, so a name that carries a byte the row grammar uses cannot
// break the row: the newline stands escaped and the backslash stands
// doubled, the row one line, and the reason cell stays unquoted beside
// them (the NOISY scenario reads it).
auto aNameThatCarriesRowBytesPrintsEscaped(const std::string& data) -> void
{
  sg::test::RdctCase cQuoted("harness_compare_cli_test",
                             "compare_cli.quoted_cells",
                             sg::test::failures);
  const std::string baseline = data + "/gate_quoted_base.json";
  const std::string contender = data + "/gate_quoted_contender.json";
  const ModeRun run = runMode({"--compare=" + baseline + "," + contender});

  check(run.status == 0, "the quoted-name pair answers status 0 (FR-030)");
  check(linesOf(run.out).size() == 4,
        "the row that carries the quoted name stays one line (FR-030)");
  check(run.out.find("bm\\\\Gate\\nTail") != std::string::npos,
        "the name cell stands quoted once (FR-030)");
}

// The benchmark the three top-down documents hold: a name no other case of
// this file reads, so the row of a mode that fell through to the run path stays
// the failure the output-shape checks already own (T058).
constexpr const char* kTopdownBenchmark = "bmTopdownGate";

// The tree one document carries: the level-1 node and the deeper node the
// SC-13 rules name, under the neutral names the collector answers, each with
// its own value (T058, specs/042-topdown FR-032, FR-037).
[[nodiscard]] auto topdownTree(const bool carriesLevelOne) -> sg::TopdownRecord
{
  auto record = sg::TopdownRecord {};
  record.supported = true;
  record.reference = "v4.3";
  record.directory = "arch/x86/skylakex/";
  record.askedLevel = 2;
  record.level = 2;
  if (carriesLevelOne) {
    record.nodes.push_back(sg::TopdownNode {
        .name = "topdown.backend_bound",
        .vendorName = "TopL1.BackendBound",
        .parent = {},
        .level = 1,
        .value = 52.5,
        .availability = sg::counters::Availability::COUNTABLE,
        .threshold = "> 20 %",
    });
  }
  record.nodes.push_back(sg::TopdownNode {
      .name = "topdown.intel.tma_l1_bound",
      .vendorName = "tma_l1_bound",
      .parent = "topdown.backend_bound",
      .level = 2,
      .value = 6.125,
      .availability = sg::counters::Availability::COUNTABLE,
      .threshold = ">= 10 %",
  });
  return record;
}

// The one entry of one top-down document: the measured row a rule reaches its
// value through, and the record the case names. A record left absent stands for
// the document a run wrote with no option (T058, FR-035, FR-039).
[[nodiscard]] auto topdownEntry(std::optional<sg::TopdownRecord> record)
    -> sg::BenchmarkResult
{
  sg::BenchmarkResult result;
  result.name = kTopdownBenchmark;
  result.suite = kTopdownBenchmark;
  result.caseName = kTopdownBenchmark;
  result.outcome = sg::RunOutcome::MEASURED;
  auto& row = result.rows.emplace_back();
  row.kind = sg::RowKind::REPETITION;
  row.timePerIterationNs = 1000.0;
  row.cpuTimePerIterationNs = 1000.0;
  result.topdown = std::move(record);
  return result;
}

// One document of the two top-down cases, written where the mode reads it
// (T058).
auto writeTopdown(const char* path, const sg::BenchmarkResult& result) -> void
{
  sg::ReportData data;
  data.results.push_back(result);
  data.rowRaw.push_back({});
  data.contextRaw.push_back({});
  check(sg::detail::writeReport(path, data),
        "the writer wrote the document of the top-down case");
}

// The rule of the two cases, in the spelling SC-13 gives the level-1 node.
constexpr const char* kTopdownRule =
    "--compare-rule=topdown:backend_bound:higher:abs=5";

// T058, specs/042-topdown FR-038, SC-05: a rule naming a node the contender
// lacks stops the comparison where the value is read. One line names the rule,
// the value, the benchmark and the report it looked in, the status is 2, and no
// table stands: the fourth of the four lines SC-05 counts.
auto aRuleNamingAnAbsentNodeAnswersOneLine() -> void
{
  writeTopdown(kTreeDocument, topdownEntry(topdownTree(true)));
  writeTopdown(kPartialDocument, topdownEntry(topdownTree(false)));
  const ModeRun run = runMode(
      {kTopdownRule,
       std::string("--compare=") + kTreeDocument + "," + kPartialDocument});

  {
    sg::test::RdctCase cCompareCliAbsentNode("harness_compare_cli_test",
                                             "compare_cli.absent_node",
                                             sg::test::failures);
    oneFaultLine(run,
                 "the rule naming a node the contender lacks",
                 {"'topdown:backend_bound:higher:abs=5'",
                  "finds no topdown:backend_bound",
                  "for bmTopdownGate in the contender report"});
  }
}

// T058, specs/042-topdown FR-039, D-14: a rule over a document that carries no
// top-down object answers the same shape, because a report with no record reads
// as the plain missing value. One line, status 2, and no table.
auto aRuleOverATreelessReportAnswersOneLine() -> void
{
  writeTopdown(kTreeDocument, topdownEntry(topdownTree(true)));
  writeTopdown(kTreelessDocument, topdownEntry(std::nullopt));
  const ModeRun run = runMode(
      {kTopdownRule,
       std::string("--compare=") + kTreeDocument + "," + kTreelessDocument});

  oneFaultLine(run,
               "the rule over a report with no top-down object",
               {"'topdown:backend_bound:higher:abs=5'",
                "finds no topdown:backend_bound",
                "for bmTopdownGate in the contender report"});
}

// The benchmark of the two detector documents, named so the pair matches
// by its whole name (specs/048 FR-028).
constexpr const char* kTracerBenchmark = "bmHwlatGate";

// The rule of the detector cases: the largest gap of the tracer cpus,
// bound one nanosecond (specs/048 FR-028).
constexpr const char* kTracerRule =
    "--compare-rule=hwlat:any:maxGapNs:lower:abs=1";

// One document of the detector cases: one benchmark the pair matches, and
// the tracer record of a detector run that read one gap per tracer cpu.
// `maxGapNs` carries the figure of each cpu in ascending order, and the
// figure `std::nullopt` stands for a cpu whose buffer held no detector
// line (T032, specs/048 FR-027, FR-028).
auto writeTracerDocument(
    const char* path,
    const std::vector<std::optional<std::uint64_t>>& maxGapNs) -> void
{
  sg::BenchmarkResult result;
  result.name = kTracerBenchmark;
  result.suite = kTracerBenchmark;
  result.caseName = kTracerBenchmark;
  result.outcome = sg::RunOutcome::MEASURED;
  auto& row = result.rows.emplace_back();
  row.kind = sg::RowKind::REPETITION;
  row.timePerIterationNs = 1000.0;
  row.cpuTimePerIterationNs = 1000.0;

  sg::PrecheckTracerRecord tracer;
  tracer.engine = "hwlat";
  for (std::size_t index = 0; index < maxGapNs.size(); ++index) {
    auto& cpu = tracer.cpus.emplace_back();
    cpu.cpu = static_cast<std::uint32_t>(index);
    cpu.maxGapNs = maxGapNs[index];
    cpu.gapCount = 3U;
    cpu.nmiCount = 1U;
  }
  sg::PrecheckRecord record;
  record.tracer = std::move(tracer);

  sg::ReportData data;
  data.results.push_back(std::move(result));
  data.rowRaw.push_back({});
  data.contextRaw.push_back({});
  // The writer takes the pre-check record beside the results, the shape the
  // run path hands it (specs/034 FR-024).
  check(sg::detail::writeReport(path, data, {}, std::nullopt, record),
        "the writer wrote the document of the detector case");
}

// T032, specs/048 FR-028, FR-053: a detector rule reads the tracer record
// the two documents carry. The largest gap of the tracer cpus moves from
// 2000 to 5000, so the row answers REGRESSED, the verdict answers status
// 1, and no fault line stands.
auto aDetectorRuleReadsTheWrittenDocuments() -> void
{
  writeTracerDocument(kTracerBaseDocument, {1000, 2000});
  writeTracerDocument(kTracerMoveDocument, {1000, 5000});
  const ModeRun run = runMode({kTracerRule,
                               std::string("--compare=") + kTracerBaseDocument
                                   + "," + kTracerMoveDocument});

  check(run.status == 1,
        "a detector figure past the bound answers status 1 (FR-028, SC-004)");
  if (!containsAll(run.out,
                   {kTracerBenchmark, "hwlat:any:maxGapNs", "REGRESSED"}))
  {
    dump("the detector rule over two tracer documents", run);
  }
  check(containsAll(run.out, {kTracerBenchmark, "hwlat:any:maxGapNs", "REGRESSED"}),
        "the row carries the detector rule and the regressed state word "
        "(FR-028, FR-053)");
  check(run.err.empty(),
        "the pair of tracer documents prints no fault (FR-051)");
}

// T032, specs/048 FR-028, FR-051: a figure outside the three the head
// carries is the parse fault of the option, printed where the option
// reads. One line names the rule and the three figures, the status is 2,
// and no table stands.
auto aRuleNamingAnUnknownDetectorFigureAnswersOneLine(const std::string& data)
    -> void
{
  const ModeRun run = runMode({"--compare-rule=hwlat:any:gapCounts:lower:abs=5",
                               "--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json"});

  oneFaultLine(run,
               "the rule naming a detector figure outside the three",
               {"'hwlat:any:gapCounts:lower:abs=5'",
                "names none of the three hwlat figures"});
}

// T032, specs/027 FR-038, specs/048 FR-028: the standing refusal of a
// field outside the jitter table reads over the grown table, one line at
// status 2, the words the 35 rows print.
auto aRuleNamingAFieldOutsideTheGrownTableAnswersOneLine(
    const std::string& data) -> void
{
  const ModeRun run = runMode({"--compare-rule=jitter:any:madeUpNs:lower:abs=1",
                               "--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json"});

  oneFaultLine(run,
               "the rule naming a field outside the 35 jitter fields",
               {"'jitter:any:madeUpNs:lower:abs=1'",
                "names none of the thirty-five jitter fields"});
}

// T032, specs/048 FR-028, specs/027 FR-032: a detector rule over a pair
// whose documents carry no tracer record stops where the value reads. One
// line names the rule and the report it looked in, the status is 2, and no
// table stands.
auto aDetectorRuleOverAReportWithNoTracerRecordAnswersOneLine(
    const std::string& data) -> void
{
  const ModeRun run = runMode({kTracerRule,
                               "--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json"});

  oneFaultLine(run,
               "the detector rule over a report with no tracer record",
               {"'hwlat:any:maxGapNs:lower:abs=1'",
                "baseline report carries no tracer record"});
}

// T079 (FR-038, SC-002): the two refusals of the detector head that stand
// outside the three figures and the cpu token, each beside the control of a
// readable name of the same head over the same pair.

// The control of the two refusals below: the head with a figure the grammar
// reads answers one row of the pair of tracer documents, so a name that reads
// nothing clears neither refusal (FR-028, FR-051).
auto readableDetectorNameAnswersOneRow(const std::string& rule) -> void
{
  writeTracerDocument(kTracerBaseDocument, {1000, 2000});
  writeTracerDocument(kTracerMoveDocument, {1000, 5000});
  const ModeRun run = runMode({"--compare-rule=" + rule,
                               "--compare=" + std::string(kTracerBaseDocument)
                                   + "," + kTracerMoveDocument});

  check(
      run.err.empty(),
      "the readable detector name of the head prints no fault (T079, FR-051)");
  check(run.status == 0,
        "the readable detector name of the head answers the standing verdict "
        "(T079, FR-028, SC-004)");
  check(
      containsAll(run.out, {kTracerBenchmark, "hwlat:", "OK"}),
      "the readable detector name of the head answers one row (T079, FR-028)");
}

// T079, specs/048 FR-028, FR-051: a cpu token of all digits that stands past
// the range an index holds is outside the grammar of the head. One line names
// the rule and the token, the status is 2, and no table stands.
auto aRuleNamingAnIndexPastTheRangeOfAnCpuAnswersOneLine(
    const std::string& data) -> void
{
  const ModeRun run =
      runMode({"--compare-rule=hwlat:99999999999999999999:nmiCount:lower:abs=1",
               "--compare=" + data + "/gate_ok_base.json," + data
                   + "/gate_ok_contender.json"});

  oneFaultLine(run,
               "the rule naming an index past the range an cpu index holds",
               {"'hwlat:99999999999999999999:nmiCount:lower:abs=1'",
                "'99999999999999999999' is neither an index nor 'any'"});
  readableDetectorNameAnswersOneRow("hwlat:any:nmiCount:lower:abs=1");
}

// T079, specs/048 FR-028, FR-051: a detector name that stops after its cpu
// token carries no figure to read. One line names the rule and the field that
// stands missing, the status is 2, and no table stands.
auto aRuleNamingNoFigureAfterItsCpuAnswersOneLine(const std::string& data)
    -> void
{
  const ModeRun run = runMode({"--compare-rule=hwlat:2",
                               "--compare=" + data + "/gate_ok_base.json,"
                                   + data + "/gate_ok_contender.json"});

  oneFaultLine(run,
               "the rule whose detector name carries no figure",
               {"'hwlat:2'", "the name carries no field"});
  readableDetectorNameAnswersOneRow("hwlat:0:nmiCount:lower:abs=1");
}

auto bmNeverRuns(sg::State& state) -> void
{
  for (auto _ : state) {
  }
}

}  // namespace

auto main(const int argc, char** argv) -> int
{
  // The registered command passes the fixture directory of test/data, the
  // shape of `test/CMakeLists.txt:646-647`.
  const std::string data = argc > 1 ? argv[1] : std::string();
  check(!data.empty(), "the registered command passes the fixture directory");

  // SC-005: a registered benchmark makes a fall-through to the run path
  // print a row, which the output-shape checks above own.
  auto handle = sg::registerBenchmark(&bmNeverRuns, "bmNeverRuns");
  static_cast<void>(handle);

  thePassPairAnswersZeroWithOneOkRow(data);
  twoWrittenRulesAnswerTwoRowsInFlagOrder(data);
  theFailPairAnswersOneWithARegressedRow(data);
  aFilterMatchingNothingAnswersZeroWithOneLine(data);
  aScopedRuleAnswersOneRowAndTheFitEntry(data);
  aScopedRuleMatchingNothingAnswersTheNoMatchFault(data);
  aCompareWithNoPairAnswersTheUsageFault(data);
  aRuleWithABareThresholdAnswersTheThresholdFault(data);
  aRuleFilterReachingNothingAnswersTheNoMatchFault(data);
  aMinorSchemaVersionPairAnswersAnOkRow(data);
  aForeignSchemaMajorAnswersTheLoadFault(data);
  aPassFieldDisagreementAnswersOneQuotedLine(data);
  aMissingDocumentAnswersTheLoadFault(data);
  aRelativeRuleOverAZeroBaselineAnswersTheZeroFault(data);
  aNameThatCarriesRowBytesPrintsEscaped(data);
  aRefusedComparisonDocumentAnswersTheWriteFault(data);
  theWrittenDocumentPassesTheComparisonSchema(data);
  twoRunsWriteByteIdenticalDocuments(data);
  theDocumentCarriesStateWordsAndNulls(data);
  theDocumentCarriesNoDateHostOrPid(data);
  theNoisyPairAnswersZeroWithItsReason(data);
  strictTurnsTheNoisyRowIntoAFailure(data);
  aMissingContenderAnswersTheLoadFault(data);
  anInvalidBatchFilterAnswersTheFilterFault(data);
  aFullDeviceRefusesTheWrittenDocument(data);
  {
    sg::test::RdctCase rdctCase1("harness_compare_cli_test",
                                 "compare_cli.rules_order",
                                 sg::test::failures);
    threeFileRulesAnswerTheirRowsInLineOrder(data);
  }
  {
    sg::test::RdctCase rdctCase2("harness_compare_cli_test",
                                 "compare_cli.rules_comment",
                                 sg::test::failures);
    aCommentAndABlankLineSetNoRuleAndHoldTheLineNumber(data);
  }
  {
    sg::test::RdctCase rdctCase3("harness_compare_cli_test",
                                 "compare_cli.rules_fault",
                                 sg::test::failures);
    aRulesLineNamingAnotherFileAnswersTheParserFault(data);
  }
  {
    sg::test::RdctCase rdctCase4("harness_compare_cli_test",
                                 "compare_cli.rules_unreadable",
                                 sg::test::failures);
    anUnreadableRulesFileNamesThePathAndItsReason(data);
  }
  theCommandLineSourceSettlesTheRuleList(data);
  aRuleFilterWithANewlinePrintsOneLine(data);
  aRuleFilterWithAnEscapePrintsOneLine(data);
  aCompareDocumentPathIsQuotedOneTime(data);
  aNewlineInAComparisonPathPrintsOneLine(data);
  aForgedSchemaVersionPrintsNoRawLine(data);
  aRuleNamingAnAbsentNodeAnswersOneLine();
  aRuleOverATreelessReportAnswersOneLine();
  aDetectorRuleReadsTheWrittenDocuments();
  aRuleNamingAnUnknownDetectorFigureAnswersOneLine(data);
  aRuleNamingAFieldOutsideTheGrownTableAnswersOneLine(data);
  aDetectorRuleOverAReportWithNoTracerRecordAnswersOneLine(data);
  aRuleNamingAnIndexPastTheRangeOfAnCpuAnswersOneLine(data);
  aRuleNamingNoFigureAfterItsCpuAnswersOneLine(data);

  std::printf(sg::test::failures == 0 ? "ok\n" : "%d checks failed\n",
              sg::test::failures);
  return sg::test::failures == 0 ? 0 : 1;
}
