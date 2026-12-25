#pragma once

#include "Framework/Application/IInputProcessor.h"

/**
 *  W, A, S, D by their place on the keyboard, not by the letter on them. On an Azeri keyboard the key at W types "ü" and on a Russian one "ц",
 *  and Unreal then knows no W at all: the car had no gas.
 */
class FBakuKeys : public IInputProcessor
{
public:

	virtual void Tick(const float Delta, FSlateApplication& App, TSharedRef<ICursor> Cursor) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication& App, const FKeyEvent& Event) override { return Pass(App, Event, true); }
	virtual bool HandleKeyUpEvent(FSlateApplication& App, const FKeyEvent& Event) override { return Pass(App, Event, false); }
	virtual const TCHAR* GetDebugName() const override { return TEXT("BakuKeys"); }

private:

	bool Pass(FSlateApplication& App, const FKeyEvent& Event, bool bDown);
	bool bPassing = false;
};
