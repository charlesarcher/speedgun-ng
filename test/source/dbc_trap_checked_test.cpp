// ============================================================================
// Red checked-build trap verification (T005).
//
// Spawns the trap fixture as a subprocess and asserts the *checked-build*
// (default dev = enforce) behavior: the semantic-gated site must abort BEFORE
// printing the marker, so the marker is absent from the fixture's output
// (SC-002/FR-018 half (a)). The ignore-build contrast (marker present,
// always-on site still fires) is asserted by the consumer-release CI job
// (T016).
//
// Cross-platform: uses std::system with output redirection to a file, so it
// needs no fork/exec/pipe plumbing. The fixture's existence is checked first so
// a missing binary cannot false-pass as "no marker".
// Scratch is named after this process id, so two `ctest` runs on one machine
// each read only the bytes their own child wrote (T178).
// ============================================================================

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>

#include <unistd.h>

#include "detail/rdct_case.hpp"

auto main(int argc, char** argv) -> int
{
  if (argc < 2) {
    std::fprintf(stderr, "usage: dbc_trap_checked_test <fixture-executable>\n");
    return 2;
  }
  std::string fixture = argv[1];

  {
    std::ifstream probe(fixture);
    if (!probe) {
      std::fprintf(stderr,
                   "DBC TRAP-CHECKED FAIL: fixture not found: %s\n",
                   fixture.c_str());
      return 1;
    }
  }

  // The name carries the process id, so this check reads only the bytes its
  // own child wrote (T178).
  const std::string out =
      "/tmp/dbc_trap_checked_" + std::to_string(getpid()) + ".txt";
  std::remove(out.c_str());

  std::string cmd = "\"" + fixture + "\" > \"" + out + "\" 2>&1";
  // The fixture aborts; we inspect the redirected output. The exit code stays
  // unread.
  int const status = std::system(cmd.c_str());
  static_cast<void>(status);

  std::string content;
  {
    std::ifstream f(out);
    std::ostringstream body;
    if (f) {
      body << f.rdbuf();
    }
    content = body.str();
  }
  std::remove(out.c_str());

  bool hasMarker = content.find("gated-site-passed") != std::string::npos;
  int rdctFailures = 0;
  {
    sg::test::RdctCase c(
        "dbc_trap_checked", "contracts.default_terminates", rdctFailures);
    if (status == 0) {
      ++rdctFailures;
    }
  }
  {
    sg::test::RdctCase c(
        "dbc_trap_checked", "contracts.enforce_terminates", rdctFailures);
    if (status == 0 || hasMarker) {
      ++rdctFailures;
    }
  }
  {
    sg::test::RdctCase c(
        "dbc_trap_checked", "contracts.no_continue", rdctFailures);
    if (hasMarker) {
      ++rdctFailures;
    }
  }
  if (hasMarker) {
    std::fprintf(stderr,
                 "DBC TRAP-CHECKED FAIL: gated site did NOT abort in a checked "
                 "build " "(marker present):\n%s\n",
                 content.c_str());
    return 1;
  }

  std::printf(
      "dbc_trap_checked_test PASS: gated site aborted (no marker) in the "
      "checked build\n");
  return rdctFailures == 0 ? 0 : 1;
}
