// The bike: what it is (Config), what it is doing now (Bike), and how it moves (stepBike).
// Every value is a double, so the game can read and write them all as one row of numbers.
// Units: metres, kilograms, seconds, newtons. Yes/no values are 1 or 0.
#pragma once

struct Table {
  double count = 0;
  double points[16][2] = {};                  // [input, output]
};

// The numbers you can play with. Their meaning and values are in src/config.js.
struct Config {
  double mass = 0, wheelbase = 0, cgHeight = 0, cgToRear = 0, wheelRadius = 0, airDensity = 0,
         dragArea = 0, liftArea = 0, tyrePressure = 0, windHeight = 0, idleRpm = 0, redlineRpm = 0, launchRpm = 0,
         engineBrakeAtRedline = 0, overRevBrake = 0, ramAir = 0, revUp = 0, revDown = 0, limiterDrop = 0,
         clutchBite = 0, engineInertia = 0, primaryRatio = 0, finalRatio = 0,
         drivetrainEfficiency = 0, shiftTime = 0, maxBrakeForce = 0, springRate = 0,
         springDamping = 0, wheelDrop = 0, squatRatio = 0, springTravel = 0, wheelWeight = 0, tyreSpring = 0, endDamping = 0, frontLift = 0,
         maxWheelie = 0, rearLift = 0, maxStoppie = 0, liftSpeed = 0, pullHelp = 0, pitchSize = 0, pitchControl = 0, casterAngle = 0, trail = 0, steerInertia = 0, standUp = 0, armHold = 0, steerDelay = 0,
         steeringDamper = 0, frontStiffness = 0, tyreGrip = 0, maxLean = 0, maxLeanFast = 0,
         bodyRoll = 0, armDelay = 0, hangOff = 0, bodyLead = 0, riderMass = 0, riderHeight = 0, bodyPace = 0, bodyStrength = 0,
         slideBack = 0, slideForward = 0, tuckDown = 0, sitUpDrag = 0, rollStart = 0, rollIn = 0, rollStartUntil = 0, rollUp = 0,
         rollFlip = 0, riderStrength = 0, balance = 0, countersteer = 0, anticipation = 0,
         tapSoftness = 0, tightestTurn = 0, corneringAssist = 0, straightenAssist = 0,
         tyrePeakSlip = 0, tyreShape = 0, rearTyreRound = 0, camberGrip = 0, rollSize = 0,
         tractionSlip = 0, leanSlip = 0, engineBrakeSlip = 0, wheelInertia = 0,
         frontWheelInertia = 0, tyreRound = 0, catchSlide = 0, yawDamping = 0, yawDampingFast = 0, heatLoss = 0, tyreWarmth = 0, tyreCooling = 0, tyreHeatSize = 0, loadSlip = 0, maxSlide = 0, waterCleared = 0,
         railDistance = 0, railFriction = 0, leanGripLoss = 0, crashes = 0, abs = 0, absLeanError = 0,
         fallSlide = 0, highSideKick = 0, hitCrash = 0;
  // The "feel" helpers. 0 = off, and then the bike rides exactly as without them.
  double tightTurn = 0, turnFrom = 0, turnFull = 0, turnWheelUp = 0,
         asideSpeed = 0, asideAngle = 0, leanSpring = 0, leanDamping = 0, leanSpringFast = 0,
         shownLean = 0, shownLeanSpring = 0, pitchHelp = 0, gasLift = 0,
         autoGears = 0, shiftTimeDown = 0, railNudge = 0, highSideLean = 0, highSideSpeed = 0;
  Table torqueCurve, slowLean, slowRollRate, slowCountersteer, tyreBend, puddleGrip;
  double gearCount = 0;
  double gears[8] = {};
};

struct Bike {
  double distance = 0;                        // m along the road
  double travelled = 0;                       // m rolled by the wheels
  double x = 1.8;                             // m right of the middle of the road
  double heading = 0;                         // radians to the right of the road direction
  double lean = 0;                            // radians, positive = right
  double leanRate = 0;                        // radians/s
  double riderLean = 0;                       // radians the rider is aiming for; the bike follows a moment later
  double bodySide = 0, bodySideRate = 0;      // m the rider's own weight is to the right of the bike's middle
  double bodyBack = 0, bodyBackRate = 0;      // m it is behind the normal place
  double tuck = 0;                            // 1 = flat behind the screen, 0 = normal, -1 = sitting up
  double sideways = 0;                        // m/s^2 of cornering, positive = right
  double steerAngle = 0;                      // radians the front wheel is turned, positive = right
  double speed = 0;                           // m/s
  double acceleration = 0;                    // m/s^2
  double gear = 1;
  double rpm = 0;
  double shiftTimer = 0;                      // seconds left in the current shift
  double clutch = 0;                          // true while the rider holds the clutch in
  double clutchSlip = 0;                      // rpm the engine still differs from the wheel after letting the clutch out
  double fuelCut = 0;                         // the rev limiter while the engine spins freely
  // Suspension. All heights are in metres, measured from the start line.
  double roadFront = 0, roadRear = 0;         // road under each wheel
  double bodyFront = 0, bodyRear = 0;         // the bike above each wheel
  double bodyFrontRate = 0, bodyRearRate = 0;
  double wheelFront = 0, wheelRear = 0;       // the wheels: on the road, hopping, or hanging in the air
  double wheelFrontRate = 0, wheelRearRate = 0;
  double load = 1;                            // how hard the tyres press on the road: 1 = normal, 0 = in the air
  double airborne = 0;
  double slide = 0;                           // radians the back wheel has stepped out, positive = nose turned right
  double slideRate = 0;
  double wobble = 0;                          // radians the front wheel shakes to the side
  double wobbleRate = 0;
  double slip = 0;                            // m/s the back tyre turns faster than the road (minus = it drags)
  double bend = 0;                            // how far the back tyre's rubber is bent sideways, as slip
  double traction = 1;                        // 0..1, engine power that traction control lets through
  double push = 0;                            // m/s^2, smoothed acceleration that moves the weight between the wheels
  double wheelie = 0;                         // radians the front wheel is in the air
  double wheelieRate = 0;                     // radians/s
  double stoppie = 0;                         // radians the back wheel is in the air
  double stoppieRate = 0;                     // radians/s
  double wheelieLimited = 0;
  double stoppieLimited = 0;
  double gripLimited = 0;
  double touchingRail = 0;
  double frontSlide = 0;                      // radians the front tyre has washed out (always positive)
  double frontSlip = 0;                       // extra slip the rider gives the front tyre while it brakes, by steering more
  double barTorque = 0;                       // Nm the rider pushes on the bars, positive = to lean right
  double frontRoom = 1000;                      // N, sideways force the front tyre has left
  double barPush = 0;                         // Nm, how hard the front brake turns the bars, which makes the bike stand up
  double kick = 0;                            // m/s^2, how hard a tyre that grips again throws the bike up
  double frontHeat = 0, rearHeat = 0;         // degrees each tyre is away from its best temperature
  double fallen = 0;                          // 0 = riding, 1 = low side, 2 = high side, 3 = hit something, 4 = flipped backwards, 5 = over the front
  // Only used by the "feel" helpers.
  double shownLean = 0, shownLeanRate = 0;    // radians: the softer lean that one sees
  double gearGas = 0;                         // 0..1, the gas as the automatic gearbox remembers it
};

struct Input {
  double throttle = 0;                        // 0..1
  double brake = 0;                           // 0..1
  double steer = 0;                           // -1 (left) .. 1 (right)
  double pull = 0;                            // the rider pulls back on the bars
  double clutch = 0;                          // held in
};

struct Ground {
  double front = 0, rear = 0;                 // road height under each wheel
  double slope = 0;                           // how steep it is
  double waterFront = 0, waterRear = 0;       // 0..1, puddles
  double wake = 0;                            // m/s the air here already moves along, behind another car
  double gust = 0;                            // N of side wind, positive = to the right
  double along = 1;                           // 0..1, how much the street helps: straightening, leaning into its bends, the limit on pointing aside
};

double lookUp(double input, const Table& table);
double totalRatio(double gear, const Config& cfg);
double rpmFromSpeed(double speed, double gear, const Config& cfg, double lean = 0);
double turnFor(double lean, const Config& cfg);
double leanFor(double turn, const Config& cfg);
double cornerSpeed(double curvature, const Config& cfg);
double rollingResistance(double kmh, const Config& cfg);
bool shift(Bike& bike, int direction, const Config& cfg);
void stepBike(Bike& bike, const Input& input, const Config& cfg, double dt, double curvature = 0, const Ground& ground = {});

// The names of the values, in the same order as above, so the game can find them by name.
#define CONFIG_NUMBERS(X) \
  X(mass) X(wheelbase) X(cgHeight) X(cgToRear) X(wheelRadius) X(airDensity) X(dragArea) \
  X(liftArea) X(tyrePressure) X(windHeight) X(idleRpm) X(redlineRpm) X(launchRpm) X(engineBrakeAtRedline) \
  X(overRevBrake) X(ramAir) X(revUp) X(revDown) X(limiterDrop) X(clutchBite) X(engineInertia) \
  X(primaryRatio) X(finalRatio) X(drivetrainEfficiency) X(shiftTime) X(maxBrakeForce) \
  X(springRate) X(springDamping) X(wheelDrop) X(squatRatio) X(springTravel) X(wheelWeight) X(tyreSpring) X(endDamping) X(frontLift) \
  X(maxWheelie) X(rearLift) X(maxStoppie) X(liftSpeed) X(pullHelp) X(pitchSize) X(pitchControl) X(casterAngle) X(trail) X(steerInertia) X(standUp) X(armHold) X(steerDelay) X(steeringDamper) \
  X(frontStiffness) X(tyreGrip) X(maxLean) X(maxLeanFast) X(bodyRoll) X(armDelay) X(hangOff) X(bodyLead) X(riderMass) X(riderHeight) X(bodyPace) X(bodyStrength) \
  X(slideBack) X(slideForward) X(tuckDown) X(sitUpDrag) X(rollStart) \
  X(rollIn) X(rollStartUntil) X(rollUp) X(rollFlip) X(riderStrength) X(balance) X(countersteer) \
  X(anticipation) X(tapSoftness) X(tightestTurn) X(corneringAssist) X(straightenAssist) \
  X(tyrePeakSlip) X(tyreShape) X(rearTyreRound) X(camberGrip) X(rollSize) X(tractionSlip) \
  X(leanSlip) X(engineBrakeSlip) X(wheelInertia) X(frontWheelInertia) X(tyreRound) X(catchSlide) X(yawDamping) X(yawDampingFast) X(heatLoss) X(tyreWarmth) X(tyreCooling) X(tyreHeatSize) X(loadSlip) \
  X(maxSlide) X(waterCleared) X(railDistance) X(railFriction) X(leanGripLoss) X(crashes) \
  X(abs) X(absLeanError) X(fallSlide) X(highSideKick) X(hitCrash) \
  X(tightTurn) X(turnFrom) X(turnFull) X(turnWheelUp) X(asideSpeed) X(asideAngle) \
  X(leanSpring) X(leanDamping) X(leanSpringFast) X(shownLean) X(shownLeanSpring) X(pitchHelp) X(gasLift) \
  X(autoGears) X(shiftTimeDown) X(railNudge) X(highSideLean) X(highSideSpeed)
#define BIKE_VALUES(X) \
  X(distance) X(travelled) X(x) X(heading) X(lean) X(leanRate) X(riderLean) X(bodySide) X(bodySideRate) X(bodyBack) X(bodyBackRate) X(tuck) X(sideways) \
  X(steerAngle) X(speed) X(acceleration) X(gear) X(rpm) X(shiftTimer) X(clutch) X(clutchSlip) \
  X(fuelCut) X(roadFront) X(roadRear) X(bodyFront) X(bodyRear) X(bodyFrontRate) X(bodyRearRate) \
  X(wheelFront) X(wheelRear) X(wheelFrontRate) X(wheelRearRate) X(load) X(airborne) X(slide) X(slideRate) X(wobble) X(wobbleRate) \
  X(slip) X(bend) X(traction) X(push) X(wheelie) X(wheelieRate) X(stoppie) X(stoppieRate) X(wheelieLimited) \
  X(stoppieLimited) X(gripLimited) X(touchingRail) X(frontSlide) X(frontSlip) X(barTorque) X(frontRoom) X(barPush) X(kick) X(frontHeat) X(rearHeat) X(fallen) \
  X(shownLean) X(shownLeanRate) X(gearGas)
