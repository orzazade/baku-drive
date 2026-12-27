// The flag on the screens of a Flame Tower: cloth that runs round the tower in slow, big folds. Body of a function, for a Custom node.
// Inputs: P (float3, cm, place on the tower, z up from its foot), H (float, cm, height of the tower), A (float, radians, angle round the tower), T (float, seconds).
// Gives float3, colour 0..1 as light (linear). No pictures. Every wave goes a whole number of times round the tower, so there is no seam where A begins again.
const float turn = 6.2831853f;
const float z = saturate(P.z/H);

// The folds: height of the cloth here, a little further round, a little higher up. Big folds lean and overtake each other, so no two are alike.
float h[3];
for (int i = 0; i < 3; i++)
{
    const float a = A + (i == 1 ? .02f : 0.f);
    const float y = z + (i == 2 ? .006f : 0.f);
    const float slow = sin(a - y*2.1f + T*.13f);
    const float big = a*2.f + y*3.2f - T*.62f + slow*.9f;
    const float mid = a*3.f - y*4.3f - T*.95f + sin(big)*.8f + 1.7f;
    const float small = a*7.f + y*9.f - T*1.9f + sin(mid)*1.3f;
    const float swell = .72f + .28f*sin(T*.37f + a + slow);                // the wind swells and drops
    h[i] = (sin(big + .45f*sin(big)) + .48f*sin(mid + .35f*sin(mid)) + .10f*sin(small))*swell;
}
const float side = (h[1] - h[0])/.02f;                                     // how the cloth leans round the tower, and upwards
const float rise = (h[2] - h[0])/.006f;

// Light from one side and a little from above: each fold has a bright and a dark flank, the hollows are darker, a thin gleam runs along the crests.
const float3 n = normalize(float3(-side*.42f, -rise*.10f, 1.f));
const float lit = saturate(dot(n, normalize(float3(.62f, .34f, .71f))));
const float hollow = smoothstep(-1.5f, .6f, h[0]);
const float light = (.13f + .87f*lit*lit)*(.55f + .45f*hollow);
const float gleam = pow(lit, 24.f)*.16f;

// The picture lies on the cloth, so it moves with the folds. Blue on top, red, green; the edges as sharp as rows of lamps allow (one floor).
const float v = z + h[0]*.026f + side*.006f;
const float soft = 180.f/H;
const float3 blue = float3(.0f, .31f, .78f);
const float3 red = float3(.86f, .01f, .035f);
const float3 green = float3(.0f, .44f, .10f);
float3 c = lerp(green, red, smoothstep(-soft, soft, v - .3333f));
c = lerp(c, blue, smoothstep(-soft, soft, v - .6667f));

// Crescent and star, white, in the middle of the red: three times round the tower, so one is always in sight. They run slowly with the cloth, once round in three minutes.
const float third = turn/3.f;
const float u = A - T*turn/180.f + h[0]*.045f + side*.012f;
const float x = (u/third - floor(u/third) - .5f)*third*.105f;              // share of the height: the tower is about a fifth of its height across
const float y0 = v - .5f;
const float moon = min(smoothstep(-soft, soft, .070f - length(float2(x + .018f, y0))), smoothstep(-soft, soft, length(float2(x + .003f, y0)) - .058f));
const float2 s = float2(x - .042f, y0);
const float away = length(s);
const float part = turn/8.f;
const float around = atan2(s.y, s.x) + part*.5f;
const float ray = abs(around - floor(around/part)*part - part*.5f);        // 0 in a point of the star, part/2 between two
const float edge = .034f*.017f*sin(part*.5f)/(.017f*sin(part*.5f - ray) + .034f*sin(ray));
const float star = smoothstep(-soft, soft, edge - away);
c = lerp(c, float3(.92f, .92f, .92f), max(moon, star));

return saturate(c*light*1.25f + float3(gleam, gleam, gleam));
