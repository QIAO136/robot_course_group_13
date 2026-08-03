#!/usr/bin/env python3
# coding=utf-8
# Remote Keyboard Control for WPR robot
# Reference: teleop_twist_keyboard style

import rospy
from geometry_msgs.msg import Twist
import sys
import select
import termios
import tty

# Speed settings
move_bindings = {
    'w': (0.2, 0, 0),    # Forward
    's': (-0.2, 0, 0),   # Backward
    'a': (0, 0, 0.5),    # Turn left
    'd': (0, 0, -0.5),   # Turn right
}

# Control bindings
control_bindings = {
    ' ': (0, 0, 0),      # Space - Stop/Pause
}

def getKey(settings):
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
    if rlist:
        key = sys.stdin.read(1)
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def main():
    rospy.init_node('remote_keyboard_ctrl')
    vel_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)
    
    settings = termios.tcgetattr(sys.stdin)
    
    print("Reading from keyboard")
    print("---------------------------")
    print("Moving around:")
    print("   w    ")
    print("a    d")
    print("   s    ")
    print("")
    print("q/z : increase/decrease max speeds by 10%")
    print("SPACE : Stop/Pause")
    print("---------------------------")
    print("CTRL-C to quit")
    
    vel_msg = Twist()
    speed = 0.2
    turn = 0.5
    
    try:
        while not rospy.is_shutdown():
            key = getKey(settings)
            
            if key in move_bindings:
                vx, vy, vz = move_bindings[key]
                vel_msg.linear.x = vx * speed
                vel_msg.linear.y = vy * speed
                vel_msg.angular.z = vz * turn
                vel_pub.publish(vel_msg)
                
            elif key in control_bindings:
                vx, vy, vz = control_bindings[key]
                vel_msg.linear.x = vx
                vel_msg.linear.y = vy
                vel_msg.angular.z = vz
                vel_pub.publish(vel_msg)
                print("STOPPED")
                
            elif key == 'q':
                speed *= 1.1
                turn *= 1.1
                print(f"Speed: {speed:.2f}, Turn: {turn:.2f}")
                
            elif key == 'z':
                speed *= 0.9
                turn *= 0.9
                print(f"Speed: {speed:.2f}, Turn: {turn:.2f}")
                
            elif key == '\x03':  # CTRL+C
                break
                
    except rospy.ROSException as e:
        print(f"\nError: {e}")
        print("Make sure the robot simulation is running!")
        
    except Exception as e:
        print(f"\nError: {e}")
        
    finally:
        vel_msg.linear.x = 0
        vel_msg.linear.y = 0
        vel_msg.angular.z = 0
        vel_pub.publish(vel_msg)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        print("\nStopped")

if __name__ == "__main__":
    main()