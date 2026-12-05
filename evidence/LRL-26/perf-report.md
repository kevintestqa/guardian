# Temple of Time: performance evidence

| | |
|---|---|
| Device | iPhone 17 Pro / iOS 26.5 (iOS Simulator) |
| Commit | 46dbfb4 (uncommitted changes) |
| Builds | Hyrule Release, Lorule Release |

**Caveat:** Simulator on the Mac's CPU: compare apps within this run only; absolute numbers don't match a phone.

| Metric | Hyrule (RN) | Lorule (SwiftUI) | Lorule vs Hyrule | Noise (RSD) |
|---|---|---|---|---|
| `launch_os_first_frame` | 0.844 s | 1.235 s | +46.4% | 1.48% / 1.87% |
| `launch_to_login_screen` | 3.947 s | 4.375 s | +10.8% | 0.45% / 0.56% |
| `memory_peak` | 48.4 MB | 38.2 MB | -21.2% | 0.51% / 0.2% |
| `memory_end` | 48.3 MB | 37.8 MB | -21.6% | 0.51% / 0.18% |

What each metric means:

- `launch_os_first_frame`: OS launch metric: process start to first frame. Hyrule's first frame is its splash screen; Lorule's is the login screen.
- `launch_to_login_screen`: launch() until Sign in exists, as XCUITest sees it. Includes XCUITest's own launch and idle waits.
- `memory_peak`: Peak physical memory from the login screen to the settled portfolio.
- `memory_end`: Physical memory at the end of the same interval.
