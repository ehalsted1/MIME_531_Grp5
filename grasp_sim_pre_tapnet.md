# hri_sim: Gazebo Camera Sim (pre-TAPNet)

A Gazebo simulation for testing computer vision on a simulated camera feed. Scene: a red sphere ("apple"), a branch ("stick"), and a three-prong grasper with a wrist camera. This version uses HSV color thresholding only, before TAPNext++ integration.

> Items in `<ANGLE_BRACKETS>` are placeholders. Replace them with the names in your own world/SDF file (see [Finding your names](#finding-your-names)).

---

## 1. Environment

| Item | Version |
|---|---|
| OS | Ubuntu 22.04 LTS (Jammy) |
| ROS | ROS 2 Humble |
| Simulator | Gazebo Fortress (`ign gazebo`) |
| System Python | 3.10 (required by ROS 2 Humble) |
| GPU (dev machine) | NVIDIA Quadro K620 (Maxwell), 580 driver branch |
| Project dir | `~/mime_531_basic_simulation` |

---

## 2. Install requirements

### 2.1 ROS 2 Humble

Follow the official Ubuntu 22.04 install, then:

```bash
sudo apt update
sudo apt install ros-humble-desktop
```

### 2.2 Gazebo Fortress + ROS bridge

```bash
sudo apt install ignition-fortress
sudo apt install ros-humble-ros-gz        # ros_gz_bridge, ros_gz_sim, etc.
```

### 2.3 Vision dependencies

```bash
sudo apt install python3-opencv python3-numpy python3-pip
sudo apt install ros-humble-cv-bridge
```

### 2.4 NVIDIA driver (important)

Gazebo will fail to render if the kernel driver and userspace libraries are on different versions. Verify they match:

```bash
nvidia-smi                       # driver version
dpkg -l | grep -i nvidia | head  # userspace library versions
```

If they differ, reinstall the driver (or reboot after an update) so both are on the same version. This was the cause of an earlier Gazebo failure on this machine.

### 2.5 Conda warning

Conda (miniforge) base auto-activates in new terminals, and ROS 2 needs the system Python 3.10. Deactivate before running anything ROS-related:

```bash
conda deactivate
```

Or disable auto-activation:

```bash
conda config --set auto_activate_base false
```

---

## 3. Launch the simulation

Every new terminal needs:

```bash
conda deactivate
source /opt/ros/humble/setup.bash
cd ~/hri_sim
```

**Terminal 1: Gazebo**

```bash
ign gazebo -r <WORLD_FILE>.sdf
```

**Terminal 2: Bridge the camera into ROS 2**

```bash
ros2 run ros_gz_bridge parameter_bridge \
  /<CAMERA_TOPIC>@sensor_msgs/msg/Image@ignition.msgs.Image
```

**Terminal 3: Launch the vision node**

```bash
python3 vision.py
```

`vision.py` opens a window with three panels:

1. **Raw** camera image
2. **Mask** (HSV threshold result)
3. **Detection** (detected object overlaid on the image)

Live **HSV sliders** let you tune the threshold for the red sphere while the sim is running.

---

## 4. Moving things live

Models are moved with Gazebo's `set_pose` service on the world, so no restart is needed.

General form:

```bash
ign service -s /world/<WORLD_NAME>/set_pose \
  --reqtype ignition.msgs.Pose \
  --reptype ignition.msgs.Boolean \
  --timeout 2000 \
  --req 'name: "<MODEL_NAME>" position: {x: X y: Y z: Z} orientation: {w: 1}'
```

A successful call prints `data: true`.

### 4.1 Move the apple (red sphere)

```bash
ign service -s /world/<WORLD_NAME>/set_pose \
  --reqtype ignition.msgs.Pose --reptype ignition.msgs.Boolean --timeout 2000 \
  --req 'name: "<SPHERE_MODEL>" position: {x: 0.6 y: 0.0 z: 0.4} orientation: {w: 1}'
```

### 4.2 Move the stick (branch)

```bash
ign service -s /world/<WORLD_NAME>/set_pose \
  --reqtype ignition.msgs.Pose --reptype ignition.msgs.Boolean --timeout 2000 \
  --req 'name: "<BRANCH_MODEL>" position: {x: 0.6 y: 0.1 z: 0.5} orientation: {w: 1}'
```

To tilt or rotate the branch, change `orientation` to a quaternion. Example, 90° about Y:

```
orientation: {x: 0 y: 0.7071 z: 0 w: 0.7071}
```

### 4.3 Move the camera / arm (grasper)

The camera sensor is mounted on the grasper (wrist camera), so moving the grasper model moves the camera view with it:

```bash
ign service -s /world/<WORLD_NAME>/set_pose \
  --reqtype ignition.msgs.Pose --reptype ignition.msgs.Boolean --timeout 2000 \
  --req 'name: "<GRASPER_MODEL>" position: {x: 0.0 y: 0.0 z: 0.5} orientation: {w: 1}'
```

> `set_pose` teleports a model. It does not simulate physics or motion between poses. To sweep smoothly, call it repeatedly in a loop with small position steps.

### 4.4 Sweep example

```bash
for z in $(seq 0.30 0.02 0.60); do
  ign service -s /world/<WORLD_NAME>/set_pose \
    --reqtype ignition.msgs.Pose --reptype ignition.msgs.Boolean --timeout 2000 \
    --req "name: \"<SPHERE_MODEL>\" position: {x: 0.6 y: 0.0 z: $z} orientation: {w: 1}"
  sleep 0.1
done
```

---

## 5. Finding your names

```bash
ign topic -l                      # list topics; find the camera image topic
ign service -l | grep set_pose    # shows /world/<WORLD_NAME>/set_pose
ign model --list                  # or check the entity tree in the Gazebo GUI
```

The Gazebo GUI entity tree (left panel) also lists every model name exactly as it must appear in `name: "..."`.

---

## 6. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Gazebo window black or crashes at start | NVIDIA kernel/userspace version mismatch; reboot or reinstall driver |
| `ros2` or `cv_bridge` import errors | Conda is active; run `conda deactivate` |
| `set_pose` returns `data: false` | Wrong model name or world name; check Section 5 |
| Vision window shows no image | Bridge not running or wrong camera topic; check `ros2 topic list` |
| Sphere not detected | Retune HSV sliders; check lighting and that the sphere is in view |

---

## 7. Next step (not in this version)

TAPNext++ (`ObjectOrientationTracker`, `tapnextpp_webcam.py`) is being integrated into `vision.py` to replace HSV thresholding with point tracking.
