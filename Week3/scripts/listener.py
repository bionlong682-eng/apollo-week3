#!/usr/bin/env python3

import rospy
from std_msgs.msg import String


def log_message(message):
    rospy.loginfo("I heard: [%s]", message.data)


def main():
    rospy.init_node("listener", anonymous=True)
    rospy.Subscriber("chatter", String, log_message, queue_size=10)
    rospy.spin()


if __name__ == "__main__":
    main()
