# WHEELIE SYNDICATE

A high-detail 2D electric motocross / wheelie game built with Python and Pygame. The bike uses the supplied Stark Varg side-view reference as a set of independently animated image layers, with a procedural articulated rider.

## Vehicle model

The reference photo is split at startup into seven layers: chassis/body, rear wheel, front wheel, upper fork, lower fork, front fender and rear fender. This lets the game animate real photo detail instead of rotating one flattened motorcycle image.

- Both wheels rotate from integrated travelled distance.
- The front axle, lower fork and front mudguard move together along the fork axis as suspension compresses.
- The upper fork remains attached to the sprung chassis.
- The rear fender flexes in response to rear shock velocity and acceleration.
- Front/rear springs have separate travel and damping states.
- The swingarm, chain, battery, motor and plastics retain their own visible detail in the body layer.

## Rider and physics

- The rider is drawn as a jointed skeleton with separate torso, upper/lower arms, thighs, shins, elbows, knees, gloves, boots and helmet.
- Two-link inverse kinematics reposition elbows and knees while the upper body leans.
- Throttle, braking and wheelie state transfer the rider's weight and change their crouch.
- Landing impulses load both suspension units.
- Procedural road undulations excite the suspension.
- The wheelie model combines motor acceleration with pitch torque and braking correction.

The model is 2D side-view physics, not a 3D rigid-body solver. The bike photo remains a high-detail image layer, while articulation and suspension are simulated independently.

## Graphics and display

- Full HD 1920x1080 windowed mode.
- Fullscreen mode follows the monitor's native display resolution.
- UI layout uses a 1280x720 logical canvas and scales smoothly to the active display.
- The bike and articulated rider are rendered at 2x supersampling before rotation.
- Sunset seafront title screen, animated backdrop, location colour themes, navigation and ride HUD.

## Controls

| Key | Action |
|---|---|
| W | Throttle / accelerate; lifts the front wheel in a wheelie |
| S | Brake; lowers the front wheel in a wheelie |
| SHIFT + W | Pop wheelie (requires minimum speed) |
| F11 or ALT + ENTER | Toggle fullscreen / windowed mode |
| ESC | Return to menu while riding; quit from the title screen |

The game starts in fullscreen mode. Press F11 to switch to a 1920x1080 window. The title menu supports location selection with the four lower chips or keys 1–4. Press Enter or click Ride to start.

## Run locally

Python 3.12 is recommended on Windows for Pygame wheel compatibility.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

Run the headless simulation and rig tests:

~~~powershell
.\.venv\Scripts\python.exe -m pytest
~~~
