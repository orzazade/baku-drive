// Motorcycle physics in C++. Nothing here knows about graphics, windows or keys,
// so the same file works in this game today and in Unreal Engine later.

#include "physics.hpp"
#include "tyre.hpp"

#include <cmath>

#undef PI                                          // Unreal Engine has a macro of this name
static const double GRAVITY = 9.81;
static const double PI = 3.141592653589793;
static const double RAD = PI / 180;                 // degrees to radians
static const double RADS_TO_RPM = 60 / (2 * PI);

static double least(double a, double b) { return a < b ? a : b; }
static double most(double a, double b) { return a > b ? a : b; }
static double clamp(double value, double min, double max) { return least(max, most(min, value)); }
static double square(double value) { return value * value; }
static double sign(double value) { return value > 0 ? 1 : value < 0 ? -1 : 0; }

// Read a value from a table of [input, output] points, blending between them.
double lookUp(double input, const Table& table) {
  if (input <= table.points[0][0]) return table.points[0][1];
  for (int i = 1; i < table.count; i++) {
    const auto& [inputA, outputA] = table.points[i - 1];
    const auto& [inputB, outputB] = table.points[i];
    if (input <= inputB) return outputA + (outputB - outputA) * (input - inputA) / (inputB - inputA);
  }
  return table.points[int(table.count) - 1][1];
}

// How many times the engine turns for one turn of the rear wheel.
double totalRatio(double gear, const Config& cfg) {
  return cfg.gears[int(gear) - 1] * cfg.primaryRatio * cfg.finalRatio;
}

// A round tyre is smaller at its edge. Leaned over it must turn faster for the same speed,
// so the revs rise in a corner and the gear pulls a little harder.
static double rollingRadius(double lean, const Config& cfg) {
  return cfg.wheelRadius - cfg.rearTyreRound * (1 - cos(lean));
}

// Engine rpm if the clutch is fully closed.
double rpmFromSpeed(double speed, double gear, const Config& cfg, double lean) {
  return (speed / rollingRadius(lean, cfg)) * totalRatio(gear, cfg) * RADS_TO_RPM;
}

// direction: +1 = up, -1 = down. Any gear, any time, as many as you like. Too low a gear
// does not break anything: the engine is dragged round and slows the bike (see stepBike).
// Returns true if the gear changed.
bool shift(Bike& bike, int direction, const Config& cfg) {
  const double next = bike.gear + direction;
  if (next < 1 || next > cfg.gearCount) return false;
  bike.gear = next;
  bike.shiftTimer = direction < 0 && cfg.shiftTimeDown > 0 ? cfg.shiftTimeDown : cfg.shiftTime;
  return true;
}

static double wheelsStandUp(const Config& cfg) {
  return 1 + (cfg.frontWheelInertia + cfg.wheelInertia) / (cfg.wheelRadius * cfg.mass * cfg.cgHeight);
}

// How hard a lean turns the bike, compared with gravity. For a bike on thin wheels this is
// tan(lean). Real tyres are round and wide: leaning moves the point that touches the road to
// the inside, so the weight has less leverage and the bike must lean further for a corner.
// The spinning wheels also try to stand the bike up in a corner, which adds a little more.
// inside: how far the weight sits beside the middle of the bike, in m, positive = right.
static double turnWith(double lean, double inside, const Config& cfg) {
  const double above = cfg.cgHeight - cfg.tyreRound;
  return (above * sin(lean) + inside * cos(lean))
    / (cfg.tyreRound + above * cos(lean) - inside * sin(lean)) / wheelsStandUp(cfg);
}

// In a steady corner the rider hangs off to the inside, further the more the bike leans. That
// moves the weight inwards, so the same corner needs less lean.
double turnFor(double lean, const Config& cfg) {
  return turnWith(lean, cfg.hangOff * clamp(lean / 0.8, -1, 1), cfg);
}

// The same with the rider where he really is now.
static double turnNow(const Bike& bike, const Config& cfg) {
  return turnWith(bike.lean, bike.bodySide * cfg.riderMass / cfg.mass, cfg);
}

// The rider's body moves like a real one: it needs time, and the arms and legs that move it have
// limited strength. Returns how hard it is moved, in m/s^2.
static double moveBody(double& place, double& rate, double target, const Config& cfg, double dt) {
  const double moving = clamp(square(cfg.bodyPace) * (target - place) - 2 * cfg.bodyPace * rate, -cfg.bodyStrength, cfg.bodyStrength);
  rate += moving * dt;
  place += rate * dt;
  return moving;
}

// Forwards, backwards and down. On the gas the rider moves forward and low, to keep the front wheel
// down. Under the brakes he sits up and pushes himself back, to keep the back wheel down. To lift a
// wheel on purpose he does the opposite.
static void moveRider(Bike& bike, const Input& input, const Config& cfg, double dt) {
  const bool lifting = input.pull != 0;
  const double back = input.brake > 0.05
    ? (lifting ? -cfg.slideForward : cfg.slideBack) * input.brake * clamp(bike.speed / 5, 0, 1)     // stopped: sit normally
    : (lifting ? cfg.slideBack : -cfg.slideForward) * input.throttle;
  moveBody(bike.bodyBack, bike.bodyBackRate, back, cfg, dt);
  const double tuck = input.brake > 0.05 ? -least(1, 1.5 * input.brake)
    : lifting ? 0 : clamp((bike.speed - 15) / 30, 0, 1) * input.throttle;
  bike.tuck += (tuck - bike.tuck) * (1 - exp(-(input.brake > 0.05 ? 7 : 3) * dt));
}

static double heatGrip(double heat, const Config& cfg);

// ---- The "feel" helpers: small additions, each off while its number is 0. ----

// The turn a lean gives, made tighter than in the real world. The tyres, springs and the engine never
// notice: they still work with the real cornering force, only the path bends more.
// Below turnFrom (km/h) the turning fades out, and below turnFull it is worked out as if at turnFull.
static double turnSpeed(double speed, const Config& cfg) {
  return cfg.tightTurn != 0 ? most(speed, cfg.turnFull / 3.6) : speed;
}
static double tighter(const Config& cfg) { return cfg.tightTurn != 0 ? cfg.tightTurn : 1; }

static double turnRateFor(const Bike& bike, double sideways, const Config& cfg) {
  if (cfg.tightTurn == 0) return bike.speed > 0.5 ? sideways / bike.speed : 0;
  const double wheelUp = clamp(bike.wheelie / (3 * RAD), 0, 1);
  return cfg.tightTurn * sideways / most(turnSpeed(bike.speed, cfg), 1)
    * (cfg.turnFrom > 0 ? clamp(bike.speed * 3.6 / cfg.turnFrom, 0, 1) : 1)
    * (1 - wheelUp * (1 - cfg.turnWheelUp));
}

// Holding the key moves the bike over the lanes, not across the street. The nearer it points to the
// direction where it would move aside at asideSpeed (m/s), the less lean the key still gives.
static double keepAlong(double ridden, double steer, const Bike& bike, const Config& cfg) {
  if (cfg.asideSpeed == 0 || steer == 0) return ridden;
  const double aim = sign(steer) * asin(least(cfg.asideSpeed / most(bike.speed, 1), sin(cfg.asideAngle * RAD)));
  const double lean = atan((aim - bike.heading) * turnSpeed(bike.speed, cfg) * most(cfg.straightenAssist, 0.5) / GRAVITY);
  return steer > 0 ? least(ridden, lean) : most(ridden, lean);
}

// The lean one sees follows the real one on a second, softer spring that never passes its goal.
static void stepShownLean(Bike& bike, const Config& cfg, double dt) {
  if (cfg.shownLeanSpring == 0) { bike.shownLean = bike.lean; bike.shownLeanRate = 0; return; }
  bike.shownLeanRate += (square(cfg.shownLeanSpring) * (cfg.shownLean * bike.lean - bike.shownLean)
    - 2 * cfg.shownLeanSpring * bike.shownLeanRate) * dt;
  bike.shownLean += bike.shownLeanRate * dt;
}

// The gears change alone: late with full gas, just under the red line, and early with little gas.
// It remembers the gas for a moment, so letting go in a hurry does not rush through the gears.
static void stepGears(Bike& bike, double throttle, double brake, bool clutch, const Config& cfg, double dt) {
  if (cfg.autoGears == 0) return;
  bike.gearGas += (throttle - bike.gearGas) * (1 - exp(-dt / (throttle > bike.gearGas ? 0.1 : 1.2)));
  if (clutch || bike.shiftTimer > 0) return;
  // A spinning back wheel must not hold the engine at its limiter either.
  const double revs = most(rpmFromSpeed(bike.speed, bike.gear, cfg, bike.lean), bike.rpm - 0.03 * cfg.redlineRpm) / cfg.redlineRpm;
  if (brake < 0.05 && bike.gear < cfg.gearCount && revs > 0.42 + 0.53 * most(bike.gearGas, throttle)) { shift(bike, 1, cfg); return; }
  if (bike.gear < 2) return;
  const double below = rpmFromSpeed(bike.speed, bike.gear - 1, cfg, bike.lean) / cfg.redlineRpm;
  if (below < 0.3 + 0.42 * most(bike.gearGas, 0.6 * brake)) shift(bike, -1, cfg);
}

// ---- End of the feel helpers. The places that use them name them. ----

// The bike with the rider's weight where it is now, and the back tyre as warm as it is now.
static Config withRider(const Bike& bike, const Config& cfg) {
  Config now = cfg;
  const double share = cfg.riderMass / cfg.mass;
  now.cgToRear -= share * bike.bodyBack;
  now.cgHeight -= share * cfg.tuckDown * bike.tuck;
  now.dragArea += cfg.sitUpDrag * (1 - bike.tuck) / 2;
  now.tyreGrip *= heatGrip(bike.rearHeat, cfg);
  return now;
}

// The other way round: the lean this turn needs.
double leanFor(double turn, const Config& cfg) {
  double low = 0;
  double high = 1.4;
  for (int i = 0; i < 40; i++) {              // halve the search again and again
    const double middle = (low + high) / 2;
    if (turnFor(middle, cfg) < std::abs(turn)) low = middle; else high = middle;
  }
  return turn == 0 ? 0 : sign(turn) * (low + high) / 2;
}

// How far the front wheel touches the road behind the steering axis. When the nose dives the fork
// stands steeper and this gets shorter, so the bike steers quicker. On the gas it gets longer.
static double trailNow(const Bike& bike, const Config& cfg) {
  const double nose = ((bike.bodyFront - bike.wheelFront) - (bike.bodyRear - bike.wheelRear)) / cfg.wheelbase;
  return most(0.3 * cfg.trail, cfg.trail + nose * cfg.wheelRadius / square(cos(cfg.casterAngle * RAD)));
}

// The bars push back when the front brakes in a corner, in Nm. A leaned tyre touches the road
// beside the middle of the wheel. The brake pulls there, and that turns the bars into the corner,
// which lifts the bike up. (The weight and the sideways force also work on the bars, but in a
// steady corner those two almost cancel each other.) brake: front brake force in newtons.
static double barsPushBack(const Bike& bike, double brake, const Config& cfg) {
  const double beside = (2 * cfg.tyreRound - cfg.rearTyreRound) * sin(std::abs(bike.lean));
  return brake * beside * cos(cfg.casterAngle * RAD);
}

// Balance. A bike is an upside-down pendulum: gravity pulls it further over,
// and turning pushes it back up. The rider balances the two by steering.
// Returns the sideways acceleration in m/s^2 (positive = right).
// frontWarm: grip of the front tyre compared with the back one. gust: side wind, in newtons.
static double stepLean(Bike& bike, double steer, double curvature, double frontWarm, double gust, double along, const Config& cfg, double dt) {
  const double speed = bike.speed;
  // Over a crest the bike gets light, so a lean turns it less. In a dip it turns more.
  const double pressed = GRAVITY * bike.load;
  const double maxSideways = least(cfg.tyreGrip * least(1, frontWarm) * leanedGrip(bike.lean, cfg) * GRAVITY, square(speed) * cfg.tightestTurn);

  const auto mix = [](double from, double to, double share) { return from + (to - from) * share; };

  // 1. The lean the rider aims for. In a steady corner: turnFor(lean) = v^2 / (radius x g).
  const double kmh = speed * 3.6;
  const double topLean = least(
    cfg.maxLean + (cfg.maxLeanFast - cfg.maxLean) * clamp((speed - 55) / 28, 0, 1),
    lookUp(kmh, cfg.slowLean));
  const double leanLimit = least(topLean * RAD, leanFor(maxSideways / GRAVITY, cfg));
  double ridden = sign(steer) * pow(std::abs(steer), cfg.tapSoftness) * leanLimit;
  // Braking makes the bike want to stand up, so the same push on the bars gives less lean. The
  // player has to answer that by pushing more.
  if (ridden * bike.lean > 0) ridden = sign(ridden) * most(0, std::abs(ridden) - bike.barPush * cfg.standUp * RAD);
  ridden = mix(ridden, keepAlong(ridden, steer, bike, cfg), along);
  const double roadLean = along * cfg.corneringAssist * leanFor(speed * turnSpeed(speed, cfg) * curvature / GRAVITY / tighter(cfg), cfg);
  const double straighten = along * (1 - std::abs(steer))
    * clamp(atan(-bike.heading * turnSpeed(speed, cfg) * cfg.straightenAssist / GRAVITY), -25 * RAD, 25 * RAD);
  double target = clamp(ridden + roadLean + straighten, -leanLimit, leanLimit);
  if (bike.touchingRail && target * bike.x > 0) target = 0;   // cannot lean into the rail

  // 2. The rider moves towards it at a human speed, and the bike follows the rider.
  //    The bike part is a PD controller, like in your control courses.
  //    Leaning in starts quickly and then settles down; standing up is faster, and
  //    throwing the bike to the other side is the fastest of all.
  const bool leaningIn = bike.riderLean * target >= 0 && std::abs(target) > std::abs(bike.riderLean);
  const double settled = clamp(std::abs(bike.riderLean) / (cfg.rollStartUntil * RAD), 0, 1);
  const double pace = leaningIn
    ? mix(cfg.rollStart, cfg.rollIn, settled)
    : mix(cfg.rollUp, cfg.rollFlip, bike.riderLean * steer < 0 ? std::abs(steer) : 0);
  // A spinning wheel is a gyroscope: tipping it takes a torque of inertia x spin x roll rate.
  // The rider's strength is limited, so the faster the wheels spin, the slower the bike rolls,
  // and a quick flip suffers more than a calm turn-in.
  const double gyroscope = cfg.frontWheelInertia * speed / cfg.wheelRadius * pace * RAD;
  const double rollRate = least(pace / (1 + gyroscope / cfg.riderStrength), lookUp(kmh, cfg.slowRollRate))
    * clamp(cfg.trail / trailNow(bike, cfg), 0.75, 1.35);
  const double rollStep = rollRate * RAD * dt;
  const double riderMove = clamp(target - bike.riderLean, -rollStep, rollStep);
  bike.riderLean += riderMove;
  // If the bike cannot follow, the rider waits for it.
  bike.riderLean = clamp(bike.riderLean, bike.lean - 10 * RAD, bike.lean + 10 * RAD);
  // Feedforward: we know how fast the rider is moving, so the bike need not wait for an error.
  const double expectedRate = cfg.anticipation * riderMove / dt;
  // The body goes to the inside a little before the bike leans. Moving it one way pushes the bike
  // the other way, and the rider answers that on the bars too.
  const double hang = clamp(target, bike.riderLean - cfg.bodyLead * RAD, bike.riderLean + cfg.bodyLead * RAD);
  const double moving = moveBody(bike.bodySide, bike.bodySideRate,
    cfg.hangOff * cfg.mass / cfg.riderMass * clamp(hang / 0.8, -1, 1), cfg, dt);
  const double fromMoving = -cfg.riderMass / cfg.mass * moving * cfg.riderHeight / (square(cfg.cgHeight) + square(cfg.rollSize));
  // A gust pushes above the weight and tips the bike. The rider only feels it afterwards.
  const double fromGust = gust * cfg.windHeight / cfg.mass / (square(cfg.cgHeight) + square(cfg.rollSize));
  // The quick spring of the feel helpers: the bike simply goes to the asked lean, a little slower at
  // high speed. No bars, no countersteering.
  if (cfg.leanSpring != 0) {
    const double fast = clamp((speed - 18) / 65, 0, 1);
    const double quick = cfg.leanSpring * (1 - (1 - cfg.leanSpringFast) * fast);
    bike.riderLean = target;
    bike.barTorque = 0;
    bike.leanRate += (square(quick) * (target - bike.lean) - 2 * cfg.leanDamping * quick * bike.leanRate + fromGust) * dt;
    bike.lean += bike.leanRate * dt;
    const double steady = clamp(GRAVITY * turnNow(bike, cfg), -maxSideways, maxSideways);
    bike.steerAngle = speed > 0.5 ? atan(cfg.wheelbase * steady / square(speed)) : 0;
    bike.sideways = steady * pressed / GRAVITY + gust / cfg.mass;
    return bike.sideways;
  }
  const double wantedRoll = square(cfg.balance) * (bike.riderLean - bike.lean)
    + 2 * cfg.balance * (expectedRate - bike.leanRate) - fromMoving;

  // 3. From here on only forces move the bike. The rider pushes the bars. That push first has to
  //    beat the spinning front wheel, which resists while the bike rolls. What is left turns the
  //    front tyre, and its sideways force under the bike tips it over: to lean right, the tyre is
  //    first pushed LEFT. That is countersteering.
  const double lever = cfg.cgHeight / (square(cfg.cgHeight) + square(cfg.rollSize)) * cos(bike.lean);
  const double frontMass = cfg.mass * cfg.cgToRear / cfg.wheelbase;            // what the front tyre pushes sideways
  const double rollPerNewton = lever / frontMass;
  const double spin = cfg.frontWheelInertia * speed / cfg.wheelRadius;
  // The rider knows how the bike normally answers and pushes for that, with limited strength and
  // arms that need a moment.
  const double push = clamp(spin * bike.leanRate + wantedRoll / rollPerNewton * cfg.trail, -cfg.riderStrength, cfg.riderStrength);
  bike.barTorque += (push - bike.barTorque) * (1 - exp(-dt / cfg.armDelay));
  // The tyre can only give what it has left: little on a wet road or on full brakes, nothing in the
  // air. And a slow bike makes little sideways force, however far the bars turn.
  const double room = least(bike.frontRoom, frontMass * square(speed) * cfg.tightestTurn);
  const double tyrePush = clamp((bike.barTorque - spin * bike.leanRate) / trailNow(bike, cfg), -room, room);
  const double fromBars = tyrePush * rollPerNewton;
  // Knees, feet and the back tyre do a little too, also when the front tyre cannot. At walking speed it
  // is the feet.
  const double fromBody = clamp(wantedRoll - fromBars, -cfg.bodyRoll, cfg.bodyRoll)
    + (wantedRoll - fromBars) * clamp(1 - kmh / 15, 0, 1);

  // 4. The turn. Gravity pulls a leaned bike over and turning holds it up, so a steady lean needs
  //    exactly this turn. The push of the front tyre that rolls the bike also moves its path.
  const double steadySideways = GRAVITY * turnNow(bike, cfg);
  // At low speed a rider moves the bike under his body instead, so its path stays calm.
  const double countersteer = -lookUp(kmh, cfg.slowCountersteer) * fromBars / lever;
  const auto limited = [&](double value) { return clamp(value, -maxSideways, maxSideways); };
  const double sideways = limited(steadySideways + cfg.countersteer * countersteer) * pressed / GRAVITY + gust / cfg.mass;
  bike.steerAngle = speed > 0.5
    ? atan(cfg.wheelbase * limited(steadySideways + countersteer) / square(speed)) : 0;

  // 5. The roll itself.
  bike.leanRate += (fromBars + clamp(fromBody, -30, 30) + fromMoving + fromGust) * dt;
  bike.lean += bike.leanRate * dt;

  bike.sideways = sideways;
  return sideways;
}

// Move along the road. curvature is the bend of the road itself.
static void stepPosition(Bike& bike, double sideways, double curvature, const Config& cfg, double dt) {
  const double alongRoad = bike.speed * cos(bike.heading) / (1 - bike.x * curvature);
  const double turnRate = turnRateFor(bike, sideways, cfg);
  bike.distance += alongRoad * dt;
  bike.travelled += bike.speed * dt;
  bike.x += bike.speed * sin(bike.heading) * dt;
  bike.heading += (turnRate - alongRoad * curvature) * dt;

  // Guard rail: slide along it and lose speed. Real crashes come in a later idea.
  bike.touchingRail = std::abs(bike.x) >= cfg.railDistance;
  if (bike.touchingRail) {
    // How fast it goes into the rail. A gentle touch only scrapes.
    if (cfg.crashes != 0 && bike.speed * sin(bike.heading) * sign(bike.x) > cfg.hitCrash) bike.fallen = 3;
    bike.x = sign(bike.x) * cfg.railDistance;
    // Turn along the rail over a few moments, whichever way the bike is going. A steeper hit costs
    // more speed.
    if (sin(bike.heading) * bike.x > 0) {
      const double turned = (bike.heading - PI * round(bike.heading / PI)) * least(1, 10 * dt);
      bike.heading -= turned;
      bike.speed *= 1 - least(1, std::abs(turned));
      // The feel helper: the rail gives a small push back to the road.
      if (cfg.railNudge != 0 && bike.speed > 3 && std::abs(sin(bike.heading)) * bike.speed < 0.5) bike.heading = -sign(bike.x) * asin(least(cfg.railNudge / bike.speed, 0.3));
    }
    bike.speed = most(0, bike.speed - cfg.railFriction * clamp(bike.speed / 5, 0, 1) * dt);   // a slow bike can still ride away
  }
}

// The fastest this bike can take a bend, in m/s, with a small safety margin.
double cornerSpeed(double curvature, const Config& cfg) {
  if (curvature == 0) return INFINITY;
  const double lean = cfg.maxLeanFast * RAD;
  return sqrt(0.95 * GRAVITY * turnFor(lean, cfg) / std::abs(curvature));
}

// One wheel in the air. The bike turns around the wheel that is still on the road, like a door
// around its hinge. The push at the road (gas or brake) works under the weight and lifts it, and
// gravity pulls it back. The higher it is, the less gravity helps. When the weight is right above
// the wheel nothing pulls it back: that is the balance point, and behind it the bike goes over.
struct Tip {
  double up, along;      // m, from the wheel on the road to the weight
  double inertia;        // m^2, how hard the bike is to turn, for each kilogram
};
static Tip tipped(double reach, double angle, const Config& cfg) {
  const double far = sqrt(square(reach) + square(cfg.cgHeight));
  const double now = atan2(cfg.cgHeight, reach) + angle;
  // The wheel can roll away under the bike, so only the distance along the road counts here.
  return {far * sin(now), far * cos(now), square(far * cos(now)) + square(cfg.pitchSize)};
}

// The push at the road, in m/s^2, that turns the bike with this acceleration. help: what already
// turns it, in Nm for each kilogram.
static double pushFor(const Tip& tip, double turning, double gravity, double lean, double help) {
  return (tip.inertia * turning + gravity * tip.along - help) / (most(tip.up, 0.2) * cos(lean));
}

// How the rider or the electronics want the lifted wheel to move, in radians/s^2.
// squeeze: gas or brake, 0..1. Full lifts it higher and higher, half holds it where it is.
static double wantedTurn(bool lifting, double squeeze, double angle, double rate, double hold, double most_, const Bike& bike, const Config& cfg) {
  if (!lifting) return square(8.0) * (hold * RAD - angle) - 16 * rate;                    // electronics: hold it just above the road
  const double upright = clamp(1 - std::abs(bike.lean) / (35 * RAD), 0, 1);
  double climb = squeeze > 0.75 ? cfg.liftSpeed * RAD : clamp(3 * (15 * RAD - angle), 0, cfg.liftSpeed * RAD);
  if (cfg.crashes == 0 || cfg.pitchHelp != 0) climb = least(climb, 3 * (most_ * RAD - angle));   // nobody falls: stop in time
  return (cfg.pitchHelp != 0 ? 12 : 6) * (climb * upright - rate);         // the feel helper is quicker, so it never passes the top
}

// push: at the road, in m/s^2, forwards for a wheelie and backwards for the back wheel.
static void stepTip(double& angle, double& rate, double reach, double push, double help, double gravity,
                    double highest, double& bodyRate, const Bike& bike, const Config& cfg, double dt,
                    double wanted = 0, bool lifting = false) {
  const Tip tip = tipped(reach, angle, cfg);
  double turning = (push * tip.up * cos(bike.lean) + help - gravity * tip.along) / tip.inertia;
  // The feel helper holds the bike at the wanted height by itself, with limited strength (pitchHelp, in
  // radians/s^2), so the gas and the brake need not be cut. It only lifts when the rider pulls.
  if (cfg.pitchHelp != 0) turning = clamp(wanted, turning - cfg.pitchHelp, turning + (lifting ? cfg.pitchHelp : 0));
  if (angle <= 0 && turning <= 0) { angle = rate = 0; return; }
  rate += turning * dt;
  angle += rate * dt;
  if (angle <= 0) {                                       // it lands, and the springs catch it
    bodyRate += 0.3 * rate * cfg.wheelbase;
    angle = rate = 0;
  }
  if (cfg.crashes == 0 && angle > highest * RAD) { angle = highest * RAD; rate = least(rate, 0); }
}

// Clutch held in: nothing connects the engine to the wheel. It races up with the gas and
// falls back by itself. Both speeds were measured on a real Ninja H2.
static void revFreely(Bike& bike, double throttle, const Config& cfg, double dt) {
  if (bike.rpm >= cfg.redlineRpm) bike.fuelCut = true;
  else if (bike.rpm < cfg.redlineRpm - cfg.limiterDrop) bike.fuelCut = false;
  const double rise = bike.fuelCut ? 0 : throttle * cfg.revUp;
  bike.rpm = clamp(bike.rpm + (rise - cfg.revDown * bike.rpm) * dt, cfg.idleRpm, cfg.redlineRpm);
}

// The suspension. Each wheel follows the road and pushes its end of the bike up through a
// spring and a damper. Over a crest the road falls away, the springs relax and the tyres
// press less; when they stop pressing, the bike flies.
// ground: road height under each wheel. push: acceleration and wind, which lift the front end.
// drive: the push of the back tyre. lift: the air under the front. brake: the front brake. All as
// accelerations.
static void stepSuspension(Bike& bike, const Ground& ground, double push, double drive, double lift, double brake, const Config& cfg, double dt) {
  const double front = ground.front;
  const double rear = ground.rear;
  const double frontShare = cfg.cgToRear / cfg.wheelbase;       // part of the weight on the front wheel
  // Weight moving to the back, or to the front under braking. It can never take all of it.
  const double limit = 0.85 * GRAVITY * least(bike.load, 1);
  const double shift = clamp(push * cfg.cgHeight / cfg.wheelbase, -limit * (1 - frontShare), limit * frontShare);
  // On the gas the chain pulls the back wheel down and holds the back up, against the weight that
  // moves there. squat above 1: the back sinks. Below 1: it rises. It changes as the spring moves.
  const double squat = cfg.squatRatio + 3.2 * clamp(bike.wheelRear - bike.bodyRear, -0.05, 0.05);
  const double toRear = shift / (1 - frontShare);
  const double chain = most(drive, 0) * cfg.cgHeight / cfg.wheelbase / (1 - frontShare) / squat;
  // In a corner the springs carry more than the weight, so the whole bike sits lower.
  const double heavier = 1 / cos(least(std::abs(bike.lean), 60 * RAD));
  const double down = GRAVITY * (1 + (heavier - 1) * least(bike.load, 1));
  const double lifted = lift / frontShare;
  // The fork leans back, so the front brake also pushes along it and squeezes it (Cossalter).
  const double diving = brake * tan(cfg.casterAngle * RAD) / frontShare;
  // Each end is a body on a spring, and a wheel with its own weight between that spring and the
  // springy tyre. So a wheel can hop over a bump while the body stays calm. Heights are measured
  // from standing still, where every spring already carries its weight.
  const double share = cfg.wheelWeight;            // the wheel's weight, compared with the body above it
  const double stiff = square(cfg.springRate);
  const auto end = [&](double& body, double& bodyRate, double& wheel, double& wheelRate,
                       double road, double oldRoad, double extra, double pull) {
    const int parts = 2;                           // the tyre is stiff, so take smaller steps
    const double step = dt / parts;
    double tyre = 0;
    for (int i = 1; i <= parts; i++) {
      const double under = oldRoad + (road - oldRoad) * i / parts;
      const double squeeze = wheel - body;
      const double closing = wheelRate - bodyRate;
      double spring = most(0, GRAVITY + stiff * squeeze);
      spring += 6 * stiff * most(0, squeeze - cfg.springTravel);       // almost out of travel
      spring -= 10 * stiff * most(0, -squeeze - cfg.wheelDrop);        // fully stretched: it lifts the wheel
      // The damper is softer when squeezed, and much harder just before the end of the stretch, so
      // the fork stops there without a knock.
      const double ending = clamp((-squeeze - 0.5 * cfg.wheelDrop) / (0.5 * cfg.wheelDrop), 0, 1);
      spring += 2 * cfg.springDamping * (closing > 0 ? 0.6 : 1 + cfg.endDamping * ending) * cfg.springRate * closing;
      // A tyre can push on the road but never pull. Rubber has a little damping of its own.
      tyre = most(0, (1 + share) * GRAVITY + square(cfg.tyreSpring) * (under - wheel)
        + 0.1 * cfg.tyreSpring * ((road - oldRoad) / dt - wheelRate));
      bodyRate += (spring - down + extra + pull) * step;
      wheelRate += (tyre - spring - pull - share * down) / share * step;
      body += bodyRate * step;
      wheel += wheelRate * step;
    }
    return tyre;
  };
  const double tyreFront = end(bike.bodyFront, bike.bodyFrontRate, bike.wheelFront, bike.wheelFrontRate,
    front, bike.roadFront, shift / frontShare + lifted, -diving);
  const double tyreRear = end(bike.bodyRear, bike.bodyRearRate, bike.wheelRear, bike.wheelRearRate,
    rear, bike.roadRear, -toRear, chain);
  bike.roadFront = front;
  bike.roadRear = rear;

  // Rubber needs a moment to grip again, so tiny ripples do not shake the tyres loose.
  const double pressing = (frontShare * (tyreFront + (tyreFront > 0 ? lifted : 0))
    + (1 - frontShare) * tyreRear) / (down * (1 + share));
  bike.load += (least(pressing, 2) - bike.load) * (1 - exp(-dt / 0.03));
  bike.airborne = tyreFront == 0 && tyreRear == 0;
}

// The back tyre. It drives the bike and holds the back in the corner, both with the same
// rubber. engineForce: what the engine asks for (minus = engine braking). brakeForce: the
// rear brake. load: weight on this tyre, in newtons. wet: grip here compared with the rest.
// Returns the drive and the sideways force it really gives.
struct TyreForce { double drive, sideways, heat; };       // heat: what the slipping rubber wastes, in watts
static TyreForce stepBackTyre(Bike& bike, double throttle, double engineForce, double brakeForce,
                              double load, double wet, double spinning, const Config& cfg, double dt) {
  const double speed = most(bike.speed, 3);
  const double turning = turnNow(bike, cfg);                 // sideways force needed, compared with the load
  const double leaned = leanedGrip(bike.lean, cfg);
  const double share = least(std::abs(turning) / (cfg.tyreGrip * leaned), 0.985);

  // 1. Traction control and slipper clutch: electronics that ease off when it slips too much.
  //    Leaning changes how much is allowed. Half gas allows less than full gas.
  const double room = 1 + (cfg.leanSlip - 1) * square(share);
  const double allowed = room * (engineForce > 0 ? cfg.tractionSlip * (0.3 + 0.7 * throttle) : cfg.engineBrakeSlip);
  const double slipping = sign(engineForce) * bike.slip / speed;
  const double cut = clamp(1 - (slipping - allowed) / (0.5 * allowed), 0, 1);
  bike.traction += (cut - bike.traction) * (1 - exp(-dt / 0.02));
  const double asked = engineForce * bike.traction - brakeForce;

  // 2. How far the rubber is slipping, forwards and sideways together.
  const double forwards = bike.slip / speed;
  const double leaning = sign(turning) * slipFor(share, cfg);         // the slip a steady corner needs
  // Leaning grips at once. A slide first has to bend the rubber, which takes a short distance.
  const double stepped = bike.slide + cfg.wheelbase * bike.slideRate / most(speed, 6);
  bike.bend += (stepped - bike.bend) * (1 - exp(-speed * dt / lookUp(speed * 3.6, cfg.tyreBend)));
  const double across = leaning + bike.bend;
  const double total = sqrt(square(forwards) + square(across) + 1e-8);
  const double force = load * wet * leaned * tyreGrip(total, cfg) / total;          // newtons for each unit of slip

  // 3. The wheel speeds up when the engine asks for more than the tyre can give.
  bike.slip = (bike.slip + asked * dt / spinning) / (1 + force / speed * dt / spinning);
  bike.slip = most(bike.slip, -bike.speed);                     // locked, not turning backwards
  const double drive = force * bike.slip / speed;
  const double sideways = force * across;

  // 4. If it cannot hold the back in the corner, the back moves out until it can. The faster you go,
  //    the longer it swings before it is calm again: the weave of a fast motorcycle.
  const double calm = cfg.yawDamping + (cfg.yawDampingFast - cfg.yawDamping) * clamp((bike.speed - 30) / 40, 0, 1);
  const double missing = turning + 0.012 * sin(bike.travelled * 0.35) - sideways / load;
  bike.slideRate += (GRAVITY * missing / cfg.wheelbase - cfg.catchSlide * bike.slide - calm * bike.slideRate) * dt;
  // Rolling a bike with spinning wheels also twists it a little towards that side.
  const double twist = (cfg.frontWheelInertia + cfg.wheelInertia) * bike.speed / cfg.wheelRadius * bike.leanRate;
  // A light back tyre does not make the bike itself any lighter, so this has a limit.
  const double half = 0.5 * cfg.mass * GRAVITY;
  bike.slideRate += twist * GRAVITY / (most(load, 0.7 * half) * square(cfg.wheelbase)) * dt;
  // The tyre pushes at the road, far below the weight. If it grips again in the middle of a
  // slide it pushes too hard and throws the bike upright: the start of a "high side".
  // Only a real slide does this. The tiny ripples of the road never lean the bike.
  const double sliding = clamp((std::abs(bike.slide) - 0.5 * RAD) / (1.5 * RAD), 0, 1);
  const double lever = cfg.cgHeight / (square(cfg.cgHeight) + square(cfg.rollSize));
  bike.leanRate += sliding * GRAVITY * missing * (1 - cfg.cgToRear / cfg.wheelbase) * lever * dt;
  // The sudden part of that push. A big one is more than any rider can hold.
  bike.kick = -sliding * missing * sign(bike.lean) * GRAVITY * least(load / half, 1);
  if (cfg.crashes != 0) {
    const bool deep = std::abs(bike.lean) >= cfg.highSideLean * RAD && bike.speed * 3.6 >= cfg.highSideSpeed;
    if (deep && std::abs(bike.slide) > 10 * RAD && bike.kick * std::abs(bike.slide) > cfg.highSideKick) bike.fallen = 2;
    if (std::abs(bike.slide) > cfg.fallSlide * RAD) bike.fallen = 1;
  }
  const double beyond = std::abs(bike.slide) - cfg.maxSlide * RAD;
  if (beyond > 0 && cfg.crashes == 0) bike.slideRate -= (sign(bike.slide) * beyond * 300 + 12 * bike.slideRate) * dt;
  bike.slide += bike.slideRate * dt;
  return {drive, sideways, force * square(total) * bike.speed};
}

// The front tyre steers the bike, and in a corner it also brakes: both with the same rubber.
// turning, braking: what is asked, compared with the weight on it. grip: the most it can give.
// A tyre that brakes needs more sideways slip for the same corner. The rider gives it by turning
// the bars further, but a moment late, and until then the front runs a little wide.
struct FrontTyre { double sideways, extra; };       // what it gives, and the extra slip it needs
static FrontTyre frontTyre(const Bike& bike, double turning, double braking, double grip, const Config& cfg) {
  if (turning < 1e-3) return {0, 0};
  const double alone = slipFor(least(turning / grip, 0.985), cfg);              // rolling freely
  const double both = sqrt(square(turning) + square(braking));
  const double total = slipFor(least(both / grip, 0.985), cfg);
  const double extra = most(0, total * turning / both - alone);
  const double across = alone + bike.frontSlip;
  const double along = total * braking / both;
  const double slip = sqrt(square(across) + square(along)) + 1e-9;
  return {tyreGrip(slip, cfg) * grip / cfg.tyreGrip * across / slip, extra};
}

// Rubber grips best when it is warm. frontHeat and rearHeat are degrees from its best temperature.
static double heatGrip(double heat, const Config& cfg) {
  return 1 - cfg.heatLoss * least(1.5, square(heat / 55));
}

// Slipping and rolling warm the rubber, the air and the road cool it down.
static void stepHeat(double& heat, double slipping, double load, const Bike& bike, const Config& cfg, double dt) {
  const double warming = 0.5 * slipping + 0.02 * load * bike.speed;           // W
  const double cooling = (heat + cfg.tyreWarmth) * (6 + 0.35 * bike.speed) * cfg.tyreCooling;
  heat += (warming - cooling) / cfg.tyreHeatSize * dt;
}

// The same tyre with more weight on it needs a little more slip for the same share of its grip.
static Config loaded(const Config& cfg, double load, double normal) {
  Config tyre = cfg;
  const double more = pow(clamp(load / normal, 0.3, 2.2), cfg.loadSlip);
  tyre.tyrePeakSlip *= more;
  tyre.tractionSlip *= cfg.tractionSlip < 1 ? more : 1;
  return tyre;
}

// Rolling resistance of the tyres, compared with the weight. It grows with speed, because the
// rubber is squeezed more often. Measured by K. Cooper, printed in Cossalter's book.
double rollingResistance(double kmh, const Config& cfg) {
  const double p = cfg.tyrePressure;
  return kmh < 165
    ? 0.0085 + 0.018 / p + 1.59e-6 / p * square(kmh)
    : 0.018 / p + 2.91e-6 / p * square(kmh);
}

// The front wheel can shake around the steering axis, about 8 times a second: a wobble. The tyre
// pulls it straight like a spring and the steering damper calms it. A wheel in the air has no
// spring, so it drifts to one side, and when it lands the bars shake: a "kick back".
static void stepWobble(Bike& bike, double frontLoad, const Config& cfg, double dt) {
  const double speed = most(bike.speed, 3);
  const double caster = cos(cfg.casterAngle * RAD);
  const double stiff = most(cfg.frontStiffness * frontLoad * cfg.trail, cfg.armHold);     // Nm for each radian; in the air only the arms hold it
  const double damping = cfg.steeringDamper + stiff * cfg.trail / speed;
  const double rough = 3 * least(bike.speed / 30, 1) * sin(bike.travelled * 0.11);   // uneven road, in Nm
  bike.wobbleRate = (bike.wobbleRate + (rough - stiff * caster * bike.wobble) / cfg.steerInertia * dt)
    / (1 + damping / cfg.steerInertia * dt);
  bike.wobble = clamp(bike.wobble + bike.wobbleRate * dt, -0.15, 0.15);
}

// One small step in time. curvature: the bend of the road. dt: seconds.
void stepBike(Bike& bike, const Input& input, const Config& still, double dt, double curvature, const Ground& ground) {
  moveRider(bike, input, still, dt);
  const Config cfg = withRider(bike, still);
  const double brake = input.brake;
  // The electronics cut the gas while you brake, like on a real superbike.
  const double throttle = input.throttle * (still.pitchControl != 0 ? 1 - clamp(brake, 0, 1) : 1);
  const bool clutch = input.clutch != 0;
  stepGears(bike, throttle, brake, clutch, still, dt);
  const double weight = cfg.mass * GRAVITY;
  const double frontWarm = heatGrip(bike.frontHeat, still) / heatGrip(bike.rearHeat, still);
  const double wantedSideways = stepLean(bike, input.steer, curvature, frontWarm, ground.gust, clamp(ground.along, 0, 1), cfg, dt);

  // Weight on each tyre. Gas moves it to the back, braking to the front.
  const double lift = 0.5 * cfg.airDensity * cfg.liftArea * square(bike.speed);   // air under the bike takes weight off
  const double pressing = most(weight * bike.load - lift, 1);
  const double frontShare = cfg.cgToRear / cfg.wheelbase;
  bike.push += (bike.acceleration - bike.push) * (1 - exp(-dt / 0.03));
  // Behind a truck the air already moves along with it, so there is less wind.
  const double wind = 0.5 * cfg.airDensity * cfg.dragArea * square(most(0, bike.speed - ground.wake));
  // A leaned bike has its weight lower, so less of it moves.
  const double height = cfg.cgHeight * cos(bike.lean);
  // The wind pushes a little above the weight and lifts the front, so both take weight off the front.
  const double tilt = wind * cfg.windHeight + lift * (cfg.wheelbase - cfg.cgToRear);        // Nm
  const double moved = ((cfg.mass * bike.push + wind) * height + tilt) / cfg.wheelbase;
  double rearLoad = clamp(pressing * (1 - frontShare) + moved, 0.03 * pressing, pressing);
  // A wheel in the air carries nothing.
  rearLoad += (pressing - rearLoad) * clamp(bike.wheelie / 0.1, 0, 1);
  rearLoad *= 1 - 0.99 * clamp(bike.stoppie / 0.1, 0, 1);
  const double frontLoad = pressing - rearLoad;
  // Water: the faster you hit a puddle, the less time it has to get out of the way, until the
  // tyre floats on it. The front tyre clears part of the water for the back one.
  const auto puddle = [&](double water) { return 1 - (1 - lookUp(bike.speed * 3.6, cfg.puddleGrip)) * water; };
  const double leaned = leanedGrip(bike.lean, cfg);
  const double frontGrip = cfg.tyreGrip * frontWarm * leaned * puddle(ground.waterFront);

  // 1. Engine speed. In 1st gear the clutch slips so we can pull away.
  const double wheelRpm = rpmFromSpeed(bike.speed, bike.gear, cfg, bike.lean);
  const double radius = rollingRadius(bike.lean, cfg);
  const double clutchRpm = bike.gear == 1
    ? cfg.idleRpm + throttle * (cfg.launchRpm - cfg.idleRpm)
    : cfg.idleRpm;
  const double joined = most(rpmFromSpeed(bike.speed + bike.slip, bike.gear, cfg, bike.lean), clutchRpm);      // engine rpm with the clutch out
  double slipTorque = 0;
  if (clutch) {
    revFreely(bike, throttle, cfg, dt);
  } else {
    bike.fuelCut = false;
    if (bike.clutch) bike.clutchSlip = bike.rpm - joined;
    // Letting the clutch out pulls the two speeds together. A fast engine pushes the bike,
    // a slow one holds it back, because the engine is a heavy spinning wheel.
    if (bike.clutchSlip != 0) {
      const double change = least(std::abs(bike.clutchSlip), cfg.clutchBite * dt);
      slipTorque = sign(bike.clutchSlip) * cfg.engineInertia * (change / dt) / RADS_TO_RPM;
      bike.clutchSlip -= sign(bike.clutchSlip) * change;
    }
    bike.rpm = least(joined + bike.clutchSlip, cfg.redlineRpm * 1.04);
  }
  bike.clutch = clutch;

  // 2. Engine torque: pull from the throttle, minus engine braking.
  // A gear that is too low spins the engine past its redline: no power, and a lot of drag.
  const double overRev = clamp((joined / cfg.redlineRpm - 1) / 0.03, 0, 1);
  double torque = 0;
  if (bike.shiftTimer > 0) {
    bike.shiftTimer = most(0, bike.shiftTimer - dt);
  } else if (!clutch) {
    // The rev limiter fades the power out around the redline. A plain on/off switch would flip
    // every step while the back tyre spins, and shake the whole bike.
    const double limiter = clamp((cfg.redlineRpm + 100 - bike.rpm) / 200, 0, 1);
    // The front of the bike catches the wind and pushes extra air into the engine: ram air.
    const double pull = throttle * limiter * lookUp(bike.rpm, cfg.torqueCurve) * (1 + cfg.ramAir * square(bike.speed / 83));
    const bool clutchClosed = wheelRpm > cfg.idleRpm;
    const double resistance = clutchClosed
      ? most(1 - throttle, overRev) * cfg.engineBrakeAtRedline * (bike.rpm / cfg.redlineRpm)
        + overRev * cfg.overRevBrake
      : 0;
    torque = pull - resistance + slipTorque;
  }

  // 3. Brakes. The best split follows the weight: hard braking on a dry road leaves almost
  //    nothing for the back wheel, but in the rain it does a real part of the work.
  //    ABS lets go when the front would slide. When the back wheel lifts, the electronics let go too,
  //    unless the rider wants it up, or there are no electronics.
  const double gravity = pressing / cfg.mass;
  const double toFront = cfg.wheelbase - cfg.cgToRear;
  const bool lifting = input.pull != 0;
  const double rearTurn = wantedTurn(lifting && bike.wheelie == 0, brake, bike.stoppie, bike.stoppieRate, cfg.rearLift, cfg.maxStoppie, bike, cfg);
  const double stoppieForce = (!lifting && cfg.pitchControl == 0) || cfg.pitchHelp != 0 ? INFINITY : cfg.mass * most(0, pushFor(tipped(toFront, bike.stoppie, cfg),
    rearTurn, gravity, bike.lean, -tilt / cfg.mass));
  const double hardest = cfg.maxBrakeForce * (lifting || cfg.pitchControl == 0 ? 1 + clamp(brake - 0.5, 0, 0.5) : 1);
  const double turning = std::abs(turnNow(bike, cfg));
  const double wantedBrake = least(brake * hardest, stoppieForce);
  const double rearBrake = bike.speed > 0.5 ? least(0.8 * wantedBrake * rearLoad / pressing,
    0.8 * rearLoad * sqrt(most(0, square(cfg.tyreGrip * leaned) - square(turning)))) : 0;
  const double frontLimit = frontLoad * sqrt(most(0, square(frontGrip) - square(turning)));
  // ABS is perfect in a straight line. In a deep lean it lets go too late, so a hard squeeze there
  // asks the front tyre for more than it has, and it washes out. Half a squeeze is safe.
  // Without ABS nothing lets go for you, upright or not.
  const double late = cfg.crashes * clamp(2 * brake - 1, 0, 1)
    * (cfg.abs != 0 ? cfg.absLeanError * clamp(std::abs(bike.lean) / (45 * RAD), 0, 1) : 1);
  const double squeezed = least(wantedBrake - rearBrake,
    frontLoad * sqrt(most(0, square(frontGrip * (1 + late)) - square(turning))));
  const double asked = sqrt(square(turning) + square(squeezed / most(frontLoad, 1))) / frontGrip;
  const double tooMuch = frontLoad > 0.05 * weight ? clamp(asked - 1, 0, 0.6) : 0;
  const double frontBrake = squeezed / most(asked, 1);
  if (cfg.crashes != 0 && bike.speed > 4) {
    // Only letting go of the brake, or less lean, brings the front back.
    bike.frontSlide += (tooMuch > 0 ? 1.1 * sqrt(tooMuch) : -6 * bike.frontSlide) * dt;
    if (bike.frontSlide > 0.3) bike.fallen = 1;
  } else bike.frontSlide = 0;

  // 4. The engine turns the back wheel, and only the back wheel pushes the bike. More push than
  //    the weight can hold down lifts the front. The electronics give just enough to keep it low.
  const double wheelieForce = pressing * cfg.cgToRear / height;
  const bool pulling = lifting && throttle > 0.3 && bike.stoppie == 0;
  // The rider pulls on the bars, which helps for the first few degrees.
  const double pull = pulling ? cfg.pullHelp / cfg.mass * clamp(1 - bike.wheelie / (12 * RAD), 0, 1) * clamp(bike.speed * 3.6 / 30 - 0.67, 0, 1) * least(bike.load, 1) : 0;
  const double frontTurn = wantedTurn(pulling, throttle, bike.wheelie, bike.wheelieRate, cfg.frontLift, cfg.maxWheelie, bike, cfg);
  const double gasLift = pulling ? 0 : cfg.gasLift * throttle * least(bike.load, 1);      // a feel helper: full gas makes the nose light
  const double mostDrive = (!pulling && cfg.pitchControl == 0) || cfg.pitchHelp != 0 ? INFINITY : cfg.mass * most(0, pushFor(tipped(cfg.cgToRear, bike.wheelie, cfg),
    frontTurn, gravity, bike.lean, tilt / cfg.mass + pull));
  // Part of the torque goes into spinning up the wheel and the engine itself. In a low gear the
  // engine turns many times for each turn of the wheel, so there it costs the most.
  const bool linked = !clutch && bike.shiftTimer == 0 && joined > clutchRpm;
  const double spinning = (cfg.wheelInertia + (linked ? cfg.engineInertia * square(totalRatio(bike.gear, cfg)) : 0))
    / square(radius);
  const double engineForce = torque * totalRatio(bike.gear, cfg) * cfg.drivetrainEfficiency / radius
    - spinning * bike.push;
  const TyreForce back = stepBackTyre(bike, throttle, least(engineForce, mostDrive), rearBrake, rearLoad,
    puddle((1 - cfg.waterCleared) * ground.waterRear), spinning, loaded(cfg, rearLoad, weight * (1 - frontShare)), dt);
  stepHeat(bike.rearHeat, back.heat, rearLoad, bike, still, dt);
  if (bike.stoppie == 0) stepTip(bike.wheelie, bike.wheelieRate, cfg.cgToRear, back.drive / cfg.mass, pull + gasLift + tilt / cfg.mass, gravity, cfg.maxWheelie, bike.bodyFrontRate, bike, cfg, dt, frontTurn, pulling && bike.speed > 6);
  if (bike.wheelie == 0) stepTip(bike.stoppie, bike.stoppieRate, toFront, bike.speed > 0.3 ? (frontBrake - back.drive) / cfg.mass : 0, -tilt / cfg.mass, gravity, cfg.maxStoppie, bike.bodyRearRate, bike, cfg, dt, rearTurn);
  if (cfg.crashes != 0) {
    if (bike.wheelie > 70 * RAD) bike.fallen = 4;
    if (bike.stoppie > 60 * RAD) bike.fallen = 5;
  }

  bike.wheelieLimited = engineForce > wheelieForce && bike.traction > 0.9;
  bike.stoppieLimited = bike.speed > 0 && brake > 0 && (wantedBrake == stoppieForce || bike.stoppie > 0.01);
  bike.gripLimited = bike.speed > 0
    && (bike.traction < 0.7 || (brake > 0 && wantedBrake - rearBrake >= frontLimit && frontLimit < stoppieForce));

  // The path of the bike: each end turns as much as its own tyre holds. A front that slides
  // runs wide, and so does a back that has stepped out.
  double held = 1;
  const FrontTyre tyre = frontTyre(bike, turning, frontBrake / most(frontLoad, 1), frontGrip, loaded(cfg, frontLoad, weight * frontShare));
  const double used = sqrt(square(turning * least(held, 1)) + square(frontBrake / most(frontLoad, 1)));
  stepHeat(bike.frontHeat, frontLoad * used * bike.speed * slipFor(least(used / frontGrip, 0.985), cfg), frontLoad, bike, still, dt);
  bike.frontSlip += (tyre.extra - bike.frontSlip) * (1 - exp(-dt / cfg.steerDelay));
  if (turning > 0.05) {
    const double front = tyre.sideways / turning * (1 - bike.frontSlide);
    const double rear = std::abs(back.sideways) / (rearLoad * turning);
    held = frontShare * least(front, 1) + (1 - frontShare) * least(rear, 1);
  }
  const double sideways = wantedSideways * held;
  bike.sideways = sideways;
  // Turning the bars a little more is how the rider gives the front tyre more slip.
  bike.steerAngle += sign(bike.lean) * bike.frontSlip;
  bike.barPush += (barsPushBack(bike, frontBrake, cfg) - bike.barPush) * (1 - exp(-dt / 0.05));

  // What the front tyre has left to roll the bike with, in newtons.
  bike.frontRoom = bike.wheelie > 0.06 || bike.airborne != 0 ? 0
    : frontLoad * sqrt(most(0, square(frontGrip) - square(turning) - square(frontBrake / most(frontLoad, 1))));

  // 5. Air drag grows with speed squared.
  const double drag = wind;
  const double rolling = pressing * rollingResistance(bike.speed * 3.6, cfg);
  const double hill = weight * ground.slope * cos(bike.heading);     // gravity pulls back uphill, and helps downhill

  // 6. acceleration = total force / mass, and never roll backwards.
  const double oldSpeed = bike.speed;
  const double scrub = back.sideways * sin(bike.slide);            // going sideways costs speed
  // Leaning alone makes a tyre turn, up to about 30 degrees. A deeper corner needs the tyres to
  // slip a little sideways as well, and that drags the bike.
  const double steep = tyreSteepness(cfg) * cfg.tyreShape * cfg.tyreGrip;
  const double cornerSlip = most(0, turning - cfg.camberGrip * std::abs(bike.lean)) / steep;
  const double cornerDrag = pressing * turning * least(held, 1) * cornerSlip;
  const double force = back.drive * cos(bike.slide) - frontBrake - scrub - cornerDrag - drag - rolling - hill;
  bike.speed = most(0, oldSpeed + force / (cfg.mass + cfg.frontWheelInertia / square(cfg.wheelRadius)) * dt);
  bike.acceleration = (bike.speed - oldSpeed) / dt;

  // 7. Move.
  stepPosition(bike, sideways, curvature, cfg, dt);
  stepShownLean(bike, cfg, dt);
  stepWobble(bike, bike.wheelie > 0.01 ? 0 : frontLoad * least(bike.load, 1), cfg, dt);
  // A rider who sits further back presses on the back spring, just like speeding up does.
  const double leaningBack = GRAVITY * (still.cgToRear - cfg.cgToRear) / still.cgHeight;
  stepSuspension(bike, ground, bike.acceleration + wind / cfg.mass * (1 + cfg.windHeight / still.cgHeight) + leaningBack, back.drive / cfg.mass, lift / cfg.mass,
    frontBrake / cfg.mass * clamp(bike.speed / 0.5, 0, 1), still, dt);
}
