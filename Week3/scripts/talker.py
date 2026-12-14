#!/usr/bin/env python3

import rospy
from std_msgs.msg import String


def main():
    rospy.init_node("talker")
    publisher = rospy.Publisher("chatter", String, queue_size=10)
    rate = rospy.Rate(10)

    while not rospy.is_shutdown():
        message = "hello world %.3f" % rospy.get_time()
        rospy.loginfo(message)
        publisher.publish(String(data=message))
        rate.sleep()


if __name__ == "__main__":
    try:
        main()
    except rospy.ROSInterruptException:
        pass
