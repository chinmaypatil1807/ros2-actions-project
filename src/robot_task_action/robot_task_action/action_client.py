import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from robot_action_interfaces.action import RobotTask

SERVER_TIMEOUT_SEC = 10.0


class RobotTaskClient(Node):

    def __init__(self):
        super().__init__('robot_task_client')

        # Declare configurable parameter
        self.declare_parameter('target_count', 5)

        self._action_client = ActionClient(
            self,
            RobotTask,
            'robot_task'
        )

        self._goal_accepted = False

    def send_goal(self):
        """Send a goal with timeout protection."""
        target_count = self.get_parameter('target_count').value

        # Wait for server with timeout
        self.get_logger().info(
            f'Waiting for action server '
            f'(timeout: {SERVER_TIMEOUT_SEC}s)...'
        )

        server_ready = self._action_client.wait_for_server(
            timeout_sec=SERVER_TIMEOUT_SEC
        )

        if not server_ready:
            self.get_logger().error(
                f'Action server not available after '
                f'{SERVER_TIMEOUT_SEC}s — aborting'
            )
            rclpy.shutdown()
            return

        # Build and send goal
        goal_msg = RobotTask.Goal()
        goal_msg.target_count = target_count

        self.get_logger().info(
            f'Server found! Sending goal: count to {target_count}'
        )

        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        self._send_goal_future.add_done_callback(
            self.goal_response_callback
        )

    def goal_response_callback(self, future):
        """Handle goal acceptance or rejection."""
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().error(
                'Goal REJECTED by server — check target_count range'
            )
            rclpy.shutdown()
            return

        self._goal_accepted = True
        self.get_logger().info('Goal ACCEPTED — waiting for result...')

        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.result_callback)

    def feedback_callback(self, feedback_msg):
        """Log progress feedback."""
        feedback = feedback_msg.feedback
        self.get_logger().info(
            f'Feedback: count = {feedback.current_count} | '
            f'Progress = {feedback.completion_percentage:.1f}%'
        )

    def result_callback(self, future):
        """Handle final result."""
        result = future.result().result

        # Log based on outcome
        if result.status == 'COMPLETED':
            self.get_logger().info('--- TASK COMPLETE ---')
            self.get_logger().info(f'Status      : {result.status}')
            self.get_logger().info(f'Final Count : {result.final_count}')
        elif result.status == 'CANCELLED':
            self.get_logger().warn(
                f'Task was cancelled at count {result.final_count}'
            )
        elif result.status == 'ABORTED':
            self.get_logger().error(
                'Task was aborted due to an error on the server'
            )
        else:
            self.get_logger().warn(f'Unknown status: {result.status}')

        if rclpy.ok():
            rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)
    client = RobotTaskClient()
    client.send_goal()

    try:
        rclpy.spin(client)
    except KeyboardInterrupt:
        client.get_logger().info('Client interrupted by user')
    finally:
        client.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
