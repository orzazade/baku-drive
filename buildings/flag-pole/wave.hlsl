// The waving flags, read back from the pictures in wave/. Two bodies for two Custom nodes; everything between two lines of ==== is one body.
// Inputs of both: UV1 (float2, TEXCOORD_1 of the flag), T (float, seconds), Phase (float, 0..1, another one for each flag), then the sheet with its sampler.
// Define FLAG_SMALL = 1 for FlagSmall (4 x 2 m, 7 s); leave it out for the great flag in FlagPole (80 x 40 m, 12 s). The numbers are those of sheet.py; check_wave.py compares them.
// Axes: x as in the model, y with the other sign, z up, before the flag is turned, scaled or moved: turn it from local to world space for the node (scale included).

// ==== OFFSET ==== for World Position Offset. More inputs: Offset, OffsetSampler (<kind>_offset.exr). Gives float3, centimetres.
#if FLAG_SMALL
const float2 dots = float2(65.f, 33.f);   const float2 cells = float2(14.f, 12.f); const float frames = 168.f; const float loop = 7.f;
#else
const float2 dots = float2(129.f, 65.f);  const float2 cells = float2(12.f, 10.f); const float frames = 120.f; const float loop = 12.f;
#endif
const float2 box = dots + float2(2.f, 2.f);                          // each frame has one repeated dot all round
const float2 place = float2(1.5f, 1.5f) + saturate(UV1)*(dots - float2(1.f, 1.f));
const float f = frac(T/loop + Phase)*frames;
const float first = floor(f);
const float t = f - first;
float3 p[4];
for (int n = 0; n < 4; n++)
{
    const float k = fmod(first + float(n) - 1.f + frames, frames);
    const float row = floor((k + .5f)/cells.x);
    p[n] = Offset.SampleLevel(OffsetSampler, (float2(k - row*cells.x, row)*box + place)/(cells*box), 0.f).xyz;
}
// a smooth curve through four frames: with two, every point would go in a straight line and turn with a jerk ten times a second
const float3 q = p[1] + (p[2] - p[0] + (p[0]*2.f - p[1]*5.f + p[2]*4.f - p[3] + ((p[1] - p[2])*3.f + p[3] - p[0])*t)*t)*(.5f*t);
return float3(q.x, -q.y, q.z)*100.f;

// ==== NORMAL ==== for the normal of the material (tangent space normal off). More inputs: Normals, NormalsSampler (<kind>_normal.png, no sRGB). Gives float3 of length 1.
// It is the normal of the front of the cloth. Two-sided material: multiply with TwoSidedSign. Read it in the pixel, not in the corner.
#if FLAG_SMALL
const float2 dots = float2(65.f, 33.f);   const float2 cells = float2(14.f, 12.f); const float frames = 168.f; const float loop = 7.f;
#else
const float2 dots = float2(129.f, 65.f);  const float2 cells = float2(12.f, 10.f); const float frames = 120.f; const float loop = 12.f;
#endif
const float2 box = dots + float2(2.f, 2.f);                          // each frame has one repeated dot all round
const float2 place = float2(1.5f, 1.5f) + saturate(UV1)*(dots - float2(1.f, 1.f));
const float f = frac(T/loop + Phase)*frames;
const float first = floor(f);
const float t = f - first;
float3 p[4];
for (int m = 0; m < 4; m++)
{
    const float k = fmod(first + float(m) - 1.f + frames, frames);
    const float row = floor((k + .5f)/cells.x);
    p[m] = Normals.SampleLevel(NormalsSampler, (float2(k - row*cells.x, row)*box + place)/(cells*box), 0.f).xyz*2.f - float3(1.f, 1.f, 1.f);
}
float3 n = p[1] + (p[2] - p[0] + (p[0]*2.f - p[1]*5.f + p[2]*4.f - p[3] + ((p[1] - p[2])*3.f + p[3] - p[0])*t)*t)*(.5f*t);
n = n/max(length(n), .0001f);
return float3(n.x, -n.y, n.z);

// ==== END ====
