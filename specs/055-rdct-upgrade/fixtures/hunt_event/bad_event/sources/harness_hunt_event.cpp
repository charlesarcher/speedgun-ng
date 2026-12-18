auto f() -> void { (void)syscall(SYS_perf_event_open, nullptr, 0, -1, -1, 0); }
