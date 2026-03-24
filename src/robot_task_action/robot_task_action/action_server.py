import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from robot_action_interfaces.action import RobotTask

# Constants
MAX_TARGET_COUNT = 100
MIN_TARGET_COUNT = 1


class RobotTaskServer(Node):

    def __init__(self):
        super().__init__('robot_task_server')

        # Declare configurable parameters
        self.declare_parameter('countdown_speed', 1.0)

        self._action_server = ActionServer(
            self,
            RobotTask,
            'robot_task',
            execute_callback=self.execute_callback,
            callback_group=ReentrantCallbackGroup(),
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        speed = self.get_parameter('countdown_speed').value
        self.get_logger().info(
            f'Robot Task Action Server ready! '
            f'Countdown speed: {speed}s per count | '
            f'Accepted range: [{MIN_TARGET_COUNT}, {MAX_TARGET_COUNT}]'
        )

    def goal_callback(self, goal_request):
        """Validate and accept/reject incoming goals."""
        target = goal_request.target_count
        self.get_logger().info(
            f'Received goal request: target_count = {target}'
        )

        # Validate range
        if target < MIN_TARGET_COUNT:
            self.get_logger().warn(
                f'Rejecting goal: target_count {target} '
                f'is below minimum ({MIN_TARGET_COUNT})'
            )
            return GoalResponse.REJECT

        if target > MAX_TARGET_COUNT:
            self.get_logger().warn(
                f'Rejecting goal: target_count {target} '
                f'exceeds maximum ({MAX_TARGET_COUNT})'
            )
            return GoalResponse.REJECT

        self.get_logger().debug(f'Goal validated successfully: {target}')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Accept all cancel requests."""
        self.get_logger().info('Cancel request received — accepting')
        return CancelResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        """Execute the counting task with full error handling."""
        self.get_logger().info('Starting task execution...')

        speed = self.get_parameter('countdown_speed').value
        target = goal_handle.request.target_count

        feedback_msg = RobotTask.Feedback()
        result = RobotTask.Result()

        try:
            for i in range(1, target + 1):

                # Handle cancellation gracefully
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    self.get_logger().info(
                        f'Goal cancelled at count {i - 1}/{target}'
                    )
                    result.status = 'CANCELLED'
                    result.final_count = i - 1
                    return result

                # Publish feedback
                feedback_msg.current_count = i
                feedback_msg.completion_percentage = float(i / target * 100)

                self.get_logger().info(
                    f'Progress: {i}/{target} '
                    f'({feedback_msg.completion_percentage:.1f}%)'
                )

                goal_handle.publish_feedback(feedback_msg)
                time.sleep(speed)

            # Success path
            goal_handle.succeed()
            result.status = 'COMPLETED'
            result.final_count = target
            self.get_logger().info(
                f'Task completed successfully! Final count: {target}'
            )

        except Exception as e:
            # Catch unexpected errors — mark goal as aborted
            self.get_logger().error(f'Unexpected error during execution: {e}')
            goal_handle.abort()
            result.status = 'ABORTED'
            result.final_count = 0

        return result


def main(args=None):
    rclpy.init(args=args)
    action_server = RobotTaskServer()

    executor = MultiThreadedExecutor()
    executor.add_node(action_server)

    try:
        executor.spin()
    except KeyboardInterrupt:
        action_server.get_logger().info(
            'Keyboard interrupt received — shutting down server'
        )
    finally:
        # Clean shutdown sequence
        executor.shutdown()
        action_server.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
