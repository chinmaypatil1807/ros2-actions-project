# ROS2 Actions — Robot Task Simulator

A complete ROS2 Actions implementation demonstrating goal-feedback-result 
communication between an Action Server and Action Client.

Built with ROS2 Humble and Python (rclpy).

---

## Project Structure
```
ros2_ws/
└── src/
    ├── robot_action_interfaces/   # Custom action definition
    │   └── action/
    │       └── RobotTask.action
    └── robot_task_action/         # Server, client, launch file
        ├── robot_task_action/
        │   ├── action_server.py
        │   └── action_client.py
        └── launch/
            └── robot_task.launch.py
```

---

## What This Demonstrates

- Custom ROS2 Action definition (`.action` file)
- Action Server with goal validation, feedback publishing, cancellation handling
- Action Client with timeout protection and result handling
- Parameterized nodes configurable at launch time
- Clean shutdown and error handling
- ROS2 launch file with declarative launch arguments
- MultiThreadedExecutor with ReentrantCallbackGroup

---

## Prerequisites

- ROS2 Humble
- Python 3.8+
- colcon

---

## Setup

**1. Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/ros2-actions-project.git ~/ros2_ws
```

**2. Build the workspace:**
```bash
cd ~/ros2_ws
colcon build
source install/setup.bash
```

---

## Running the Project

**Default run (counts to 5 at 1 second per count):**
```bash
ros2 launch robot_task_action robot_task.launch.py
```

**Custom parameters:**
```bash
ros2 launch robot_task_action robot_task.launch.py target_count:=10 countdown_speed:=0.5
```

**Run server and client separately:**
```bash
# Terminal 1
ros2 run robot_task_action action_server

# Terminal 2
ros2 run robot_task_action action_client
```

---

## Action Interface

**File:** `robot_action_interfaces/action/RobotTask.action`
```
# Goal
int32 target_count
---
# Result
string status
int32 final_count
---
# Feedback
int32 current_count
float32 completion_percentage
```

---

## Parameters

| Node | Parameter | Default | Description |
|------|-----------|---------|-------------|
| action_server | `countdown_speed` | `1.0` | Seconds per count |
| action_client | `target_count` | `5` | Target number to count to |

---

## Key Concepts

| Concept | Implementation |
|---------|---------------|
| Action communication | `rclpy.action.ActionServer` / `ActionClient` |
| Concurrent callbacks | `MultiThreadedExecutor` + `ReentrantCallbackGroup` |
| Runtime configuration | `declare_parameter` / `get_parameter` |
| Clean shutdown | `executor.shutdown()` + `rclpy.ok()` guard |

---

## Author

**Chinmaya Gouda**  
[GitHub](https://github.com/chinmaypatil1807) · 
[LinkedIn](https://linkedin.com/in/chinmayagouda_Patil)
