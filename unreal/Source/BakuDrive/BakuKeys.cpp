#include "BakuKeys.h"
#include "Framework/Application/SlateApplication.h"

bool FBakuKeys::Pass(FSlateApplication& App, const FKeyEvent& Event, bool bDown)
{
#if PLATFORM_MAC
	// Where the keys are, as the system counts them (kVK_ANSI_*).
	static const TMap<uint32, FKey> Places = { { 13, EKeys::W }, { 0, EKeys::A }, { 1, EKeys::S }, { 2, EKeys::D }, { 15, EKeys::R }, { 37, EKeys::L } };
#elif PLATFORM_WINDOWS
	static const TMap<uint32, FKey> Places;	// Windows gives virtual keys, which stay the same for Azeri and Russian.
#else
	static const TMap<uint32, FKey> Places;
#endif
	const FKey* Key = Places.Find(Event.GetKeyCode());
	// Gamepads and the mouse come without a place, and that reads as 0, the place of A.
	if (bPassing || !Key || Event.GetKey() == *Key || Event.GetKey().IsGamepadKey() || Event.GetKey().IsMouseButton() || Event.IsCommandDown() || Event.IsControlDown()) { return false; }
	TGuardValue<bool> Guard(bPassing, true);
	const FKeyEvent Same(*Key, Event.GetModifierKeys(), Event.GetUserIndex(), Event.IsRepeat(), Event.GetCharacter(), Event.GetKeyCode());
	if (bDown) { App.ProcessKeyDownEvent(Same); } else { App.ProcessKeyUpEvent(Same); }
	return true;
}
