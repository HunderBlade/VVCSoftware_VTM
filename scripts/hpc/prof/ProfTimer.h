#pragma once
// B3 profiling helper (HPC-only build, NOT part of the main source tree).
#include <chrono>
#include <cstdint>
#include <cstdio>

struct ProfStats
{
  uint64_t aiNs = 0, aiCalls = 0, sobelNs = 0, sobelCalls = 0, sobelFrameNs = 0;
  ~ProfStats()
  {
    std::fprintf(stderr, "PROF ai_ns=%llu ai_calls=%llu sobel_ns=%llu sobel_calls=%llu sobel_frame_ns=%llu\n",
                 (unsigned long long) aiNs, (unsigned long long) aiCalls, (unsigned long long) sobelNs,
                 (unsigned long long) sobelCalls, (unsigned long long) sobelFrameNs);
  }
};
inline ProfStats& prof()
{
  static ProfStats p;
  return p;
}
struct ProfScope
{
  uint64_t&                             ns;
  uint64_t&                             calls;
  std::chrono::steady_clock::time_point t0;
  ProfScope(uint64_t& n, uint64_t& c) : ns(n), calls(c), t0(std::chrono::steady_clock::now()) {}
  ~ProfScope()
  {
    ns += (uint64_t) std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now() - t0).count();
    calls++;
  }
};
