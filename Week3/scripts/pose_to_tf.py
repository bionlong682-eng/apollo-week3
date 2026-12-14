#!/usr/bin/env python3

import math

import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from turtlesim.msg import Pose


class PoseToTF:
    def __init__(self):
        self.origin = None
        self.broadcaster = tf2_ros.TransformBroadcaster()
        self.subscriber = rospy.Subscriber("/turtle1/pose", Pose, self.publish, queue_size=1)

    def publish(self, pose):
        if self.origin is None:
            self.origin = (pose.x, pose.y)

        transform = TransformStamped()
        transform.header.stamp = rospy.Time.now()
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"
        transform.transform.translation.x = pose.x - self.origin[0]
        transform.transform.translation.y = pose.y - self.origin[1]
        transform.transform.rotation.z = math.sin(pose.theta / 2)
        transform.transform.rotation.w = math.cos(pose.theta / 2)
        self.broadcaster.sendTransform(transform)


if __name__ == "__main__":
    rospy.init_node("pose_to_tf")
    bridge = PoseToTF()
    rospy.spin()
