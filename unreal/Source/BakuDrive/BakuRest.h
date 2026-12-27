#pragma once

#include "CoreMinimal.h"

/**
 *  The game rests while it is not in front: no picture is drawn, nothing moves, no sound.
 *  Unreal 5.8.4 on the computer never gives back a picture that it draws for a covered window. 118 seconds behind another window took 8,000 pictures and 40 GB
 *  (26 Dec 2026). Runs with -unattended go on, tests have to work in the background; `-BakuRest` lets them rest too and `-BakuNoRest` keeps a player's game awake (tools/cover-test.zsh).
 */
namespace BakuRest
{
	void Watch();
	/** GB of memory the game holds, the graphics with it. */
	double Holds();
}
