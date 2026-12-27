// Just enough of HLSL to run a material's code on the processor: kit/hlsl.py.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
using std::floor; using std::fmod; using std::sin; using std::cos; using std::atan2; using std::pow; using std::abs; using std::min; using std::max;
struct float2 { float x, y; float2() {} float2(float a, float b) : x(a), y(b) {} };
struct float3 { float x, y, z; float3() {} float3(float a, float b, float c) : x(a), y(b), z(c) {} };
struct float4 { float3 xyz; float w; };
#define OP2(o) inline float2 operator o(float2 a, float2 b) { return float2(a.x o b.x, a.y o b.y); } inline float2 operator o(float2 a, float b) { return float2(a.x o b, a.y o b); }
#define OP3(o) inline float3 operator o(float3 a, float3 b) { return float3(a.x o b.x, a.y o b.y, a.z o b.z); } inline float3 operator o(float3 a, float b) { return float3(a.x o b, a.y o b, a.z o b); }
OP2(+) OP2(-) OP2(*) OP2(/) OP3(+) OP3(-) OP3(*) OP3(/)
inline float3 &operator+=(float3 &a, float3 b) { a = a + b; return a; }
inline float frac(float x) { return x - floor(x); }
inline float saturate(float x) { return x < 0.f ? 0.f : x > 1.f ? 1.f : x; }
inline float2 saturate(float2 a) { return float2(saturate(a.x), saturate(a.y)); }
inline float3 saturate(float3 a) { return float3(saturate(a.x), saturate(a.y), saturate(a.z)); }
inline float dot(float3 a, float3 b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline float length(float3 a) { return std::sqrt(dot(a, a)); }
inline float length(float2 a) { return std::sqrt(a.x*a.x + a.y*a.y); }
inline float3 normalize(float3 a) { return a/length(a); }
inline float lerp(float a, float b, float t) { return a + (b - a)*t; }
inline float3 lerp(float3 a, float3 b, float t) { return a + (b - a)*t; }
inline float smoothstep(float a, float b, float x) { x = saturate((x - a)/(b - a)); return x*x*(3.f - 2.f*x); }
struct SamplerState {};
struct Texture2D
{
    int w, h; std::vector<float> d;                                  // top row first, three numbers a dot; clamped at the edges
    float3 dot_(int x, int y) const { x = x < 0 ? 0 : x >= w ? w - 1 : x; y = y < 0 ? 0 : y >= h ? h - 1 : y; const float *p = &d[(size_t)(y*w + x)*3]; return float3(p[0], p[1], p[2]); }
    float4 SampleLevel(SamplerState, float2 uv, float) const { float x = uv.x*w - .5f, y = uv.y*h - .5f; int i = (int)floor(x), j = (int)floor(y); float4 r; r.w = 1.f; r.xyz = lerp(lerp(dot_(i, j), dot_(i + 1, j), x - i), lerp(dot_(i, j + 1), dot_(i + 1, j + 1), x - i), y - j); return r; }
};
