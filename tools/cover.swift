// A plain window that lies over the game for some seconds, for tools/cover-test.zsh. It comes to the front like any other program and closes by itself.
//   cover SECONDS X Y WIDTH HEIGHT        points from the left top corner of the main screen
import AppKit
let given = CommandLine.arguments.dropFirst().compactMap { Double($0) }
guard given.count == 5, let screen = NSScreen.screens.first else { print("cover SECONDS X Y WIDTH HEIGHT"); exit(2) }
let app = NSApplication.shared
app.setActivationPolicy(.regular)
let place = NSRect(x: given[1], y: screen.frame.height - given[2] - given[4], width: given[3], height: given[4])
let window = NSWindow(contentRect: place, styleMask: [.titled], backing: .buffered, defer: false)
window.title = "Baku Drive: memory test, closes by itself"
window.backgroundColor = .darkGray
window.isOpaque = true
window.setFrame(place, display: true)
window.orderFrontRegardless()
app.activate(ignoringOtherApps: true)
DispatchQueue.main.asyncAfter(deadline: .now() + given[0]) { exit(0) }
app.run()
