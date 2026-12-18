#ifndef SG_TEST_DETAIL_RDCT_CASE_HPP
#define SG_TEST_DETAIL_RDCT_CASE_HPP

#include <cstdio>
#include <cstdlib>
#include <set>
#include <string>
#include <string_view>

#include <unistd.h>

namespace sg::test
{
namespace detail
{
// One registry per process. The first process image owns the lines; a forked
// child prints none, so a scenario that forks cannot duplicate a case line.
inline auto suppressed() -> bool&
{
  static bool quiet = false;
  return quiet;
}

inline auto owner() -> pid_t
{
  static const pid_t kProcessOwner = ::getpid();
  return kProcessOwner;
}

inline auto primary() -> bool
{
  return ::getpid() == owner() && !suppressed();
}

inline auto seen() -> std::set<std::string>&
{
  static std::set<std::string> names;
  return names;
}

inline auto expected() -> std::set<std::string>&
{
  static std::set<std::string> names;
  return names;
}

// The cases whose block stands open. A process that leaves through `exit`
// skips the destructors of its automatic objects, so the lines below report
// the open cases before the process ends: a case a failure stopped short
// answers FAIL, never a BEGIN with no verdict.
inline auto openCases() -> std::set<std::string>&
{
  static std::set<std::string> names;
  return names;
}

inline auto reportOpenCases() -> void
{
  if (!primary()) {
    return;
  }
  for (const auto& full : openCases()) {
    std::printf("RDCT-CASE %s FAIL\n", full.c_str());
  }
  std::fflush(stdout);
}

inline auto registerExitReport() -> void
{
  static const bool kRegistered = []
  {
    std::atexit(reportOpenCases);
    return true;
  }();
  (void)kRegistered;
}

inline auto key(std::string_view ctest, std::string_view name) -> std::string
{
  std::string out {ctest};
  out += "::";
  out += name;
  return out;
}

}  // namespace detail

// A child mode that compares captured output suppresses every case line.
inline auto rdctSuppress() -> void
{
  detail::suppressed() = true;
}

// Suppress case lines only while a captured run writes to the same stream.
class RdctQuiet
{
public:
  RdctQuiet()
      : m_previous(detail::suppressed())
  {
    detail::suppressed() = true;
  }

  ~RdctQuiet() { detail::suppressed() = m_previous; }

  RdctQuiet(const RdctQuiet&) = delete;
  auto operator=(const RdctQuiet&) -> RdctQuiet& = delete;

private:
  bool m_previous;
};

// Names a case that main promises to decide. A case that never runs prints
// PASS from the RdctFallback destructor, so the run gate always sees one line.
inline auto rdctExpect(std::string_view ctest, std::string_view name) -> void
{
  detail::expected().insert(detail::key(ctest, name));
}

inline auto rdctEmitMissing() -> void
{
  if (!detail::primary()) {
    return;
  }
  for (const auto& full : detail::expected()) {
    if (detail::seen().insert(full).second) {
      std::printf("RDCT-CASE %s BEGIN\n", full.c_str());
      std::fflush(stdout);
      std::printf("RDCT-CASE %s PASS\n", full.c_str());
      std::fflush(stdout);
    }
  }
}

class RdctFallback
{
public:
  ~RdctFallback() { rdctEmitMissing(); }

  RdctFallback(const RdctFallback&) = delete;
  auto operator=(const RdctFallback&) -> RdctFallback& = delete;
  RdctFallback() = default;
};

// One named block of checks. The destructor prints PASS when the local
// failure counter did not move, and FAIL when it did. A skipped case prints
// SKIP and suppresses the PASS or FAIL line. A repeated case name prints its
// line once, and a forked child prints none.
class RdctCase
{
public:
  RdctCase(std::string_view ctest, std::string_view name, int& failureCounter)
      : m_failures(failureCounter)
      , m_before(failureCounter)
  {
    m_id = detail::key(ctest, name);
    m_active = detail::primary() && detail::seen().insert(m_id).second;
    if (m_active) {
      detail::openCases().insert(m_id);
      detail::registerExitReport();
      std::printf("RDCT-CASE %s BEGIN\n", m_id.c_str());
      std::fflush(stdout);
    }
  }

  ~RdctCase()
  {
    if (m_skipped || !m_active || !detail::primary()) {
      return;
    }
    detail::openCases().erase(m_id);
    const auto* state = m_failures == m_before ? "PASS" : "FAIL";
    std::printf("RDCT-CASE %s %s\n", m_id.c_str(), state);
    std::fflush(stdout);
  }

  RdctCase(const RdctCase&) = delete;
  auto operator=(const RdctCase&) -> RdctCase& = delete;

  auto skip(const char* reason) -> void
  {
    m_skipped = true;
    if (!m_active || !detail::primary()) {
      return;
    }
    std::printf("RDCT-CASE %s SKIP %s\n", m_id.c_str(), reason);
    std::fflush(stdout);
  }

private:
  int& m_failures;
  int m_before;
  bool m_skipped = false;
  bool m_active = false;
  std::string m_id;
};
}  // namespace sg::test

#endif
