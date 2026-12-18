// Fixture: a // inside a string on the same line as a real setenv call.
// The old non-string-aware comment stripper cut the line at the // inside
// the string and lost the planted call; the string-aware lexer keeps it.
auto runChild(std::vector<std::string> words,
              std::initializer_list<std::string> rows) -> int
{
  std::vector<char*> envp;
  for (const auto& row : rows) {
    envp.push_back(const_cast<char*>(row.c_str()));
  }
  char* const* data = envp.data();
  const char* note = "// setenv"; setenv("SPEEDGUN_X", "y", 1);
  return execve(words.at(0), words.data(), data);
}
