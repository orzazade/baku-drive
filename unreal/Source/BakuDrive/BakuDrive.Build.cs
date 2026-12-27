// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class BakuDrive : ModuleRules
{
	public BakuDrive(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		// Every file by itself. Glued together, two files with a constant of the same name do not build, and which files get glued changes by the day.
		bUseUnity = false;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"ApplicationCore",
			"EnhancedInput",
			"ChaosVehicles",
			"ChaosVehiclesCore",
			"Chaos",
			"PhysicsCore",
			"Json",
			"UMG",
			"Slate",
			"SlateCore",
			"RHI"
		});

		PublicIncludePaths.AddRange(new string[] {
			"BakuDrive",
			"BakuDrive/SportsCar"
		});
	}
}
