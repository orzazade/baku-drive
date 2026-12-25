"""Changes to Unreal's example car, run inside Unreal once after tools/unreal-setup.zsh (tools/unreal_city.py runs it too).
Its solid body ended 2 cm above the road, so every kerb of 12 cm was a wall."""
import unreal as ue
CLEAR = 24.0
body = ue.load_asset("/Game/Vehicles/SportsCar/PA_SportsCar")
moved = ue.BakuCrowd.lift_belly(body, CLEAR)
if moved: ue.EditorAssetLibrary.save_loaded_asset(body, False)
ue.log(f"CAR OK: {moved} corners of the solid body lifted to {CLEAR:.0f} cm")
