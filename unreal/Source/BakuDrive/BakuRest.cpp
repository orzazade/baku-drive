#include "BakuRest.h"
#include "BakuDrive.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformApplicationMisc.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if PLATFORM_MAC
#include "Mac/MacSystemIncludes.h"
#endif

namespace
{
	/** In front, and to be seen: behind the lock screen the game may still be the one in front. */
	bool InFront()
	{
#if PLATFORM_MAC
		if (NSApp && !([NSApp occlusionState] & NSApplicationOcclusionStateVisible)) { return false; }
#endif
		return FPlatformApplicationMisc::IsThisApplicationForeground();
	}
}

void BakuRest::Watch()
{
	const TCHAR* Asked = FCommandLine::Get();
	if (FParse::Param(Asked, TEXT("BakuNoRest")) || (FApp::IsUnattended() && !FParse::Param(Asked, TEXT("BakuRest")))) { return; }
	IConsoleVariable* Idle = IConsoleManager::Get().FindConsoleVariable(TEXT("t.IdleWhenNotForeground"));
	if (!Idle) { return; }
	Idle->Set(1, ECVF_SetByCode);
	FApp::SetHasFocusFunction(&InFront);
	UE_LOG(LogBakuDrive, Log, TEXT("Rests while it is not in front"));
}

double BakuRest::Holds() { return FPlatformMemory::GetStats().UsedPhysical / double(1 << 30); }
