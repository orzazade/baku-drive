# Epic's own driving, out of the cars of Epic's City Sample (the free pack "City Sample Vehicles", for games made with Unreal, not to be passed on as files): engine, gears, weight,
# steering and how fast the keys come, for `BakuEpicDrive.cpp`. The tyres and the two curves come along as Epic's own small files. Nothing of it is in this repository.
#   tools/epic-driving.zsh runs this in a small project of its own.
import unreal, os, sys
CARS = ('01_Van', '02_Car', '03_Car', '05_Car', '06_Car', '07_Car', '09_Van')
WHAT = '''ThrottleInputRate SteeringInputRate BrakeInputRate HandbrakeInputRate bReverseAsBrake bThrottleAsBrake Mass bEnableCenterOfMassOverride CenterOfMassOverride ChassisWidth ChassisHeight
DragCoefficient DownforceCoefficient DragArea InertiaTensorScale SleepThreshold SleepSlopeLimit TorqueControl TargetRotationControl StabilizeControl bSuspensionEnabled bWheelFrictionEnabled
bLegacyWheelFrictionPosition bMechanicalSimEnabled EngineSetup DifferentialSetup TransmissionSetup SteeringSetup'''.split()
def snake(n):
    n = n[1:] if n[0] == 'b' and n[1].isupper() else n
    return ''.join(('_' if i and c.isupper() else '') + c.lower() for i, c in enumerate(n))
to = os.environ['TO']; os.makedirs(to, exist_ok=True); missed = set()
for car in CARS:
    kind = unreal.load_class(None, f'/Game/CitySampleVehicles/vehicle{car}/BP_vehicle{car}.BP_vehicle{car}_C')
    drive = unreal.get_default_object(kind).get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent); lines = []
    for name in WHAT:
        try: v = drive.get_editor_property(snake(name))
        except Exception: missed.add(name); continue
        lines.append(f'{name}={v.export_text() if hasattr(v, "export_text") else v}')
    wheels = drive.get_editor_property('wheel_setups')
    lines += [f'Front={wheels[0].get_editor_property("wheel_class").get_path_name()}', f'Rear={wheels[len(wheels) - 1].get_editor_property("wheel_class").get_path_name()}']
    open(f'{to}/epic{car[:2]}.txt', 'w').write('\n'.join(lines) + '\n')
unreal.log(f'EPIC DRIVING OK, {len(CARS)} cars, not to be read: {sorted(missed)}')
