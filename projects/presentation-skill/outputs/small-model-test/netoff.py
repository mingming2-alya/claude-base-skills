"""斷網執行一個指令：只留本機迴路。用法：python3 netoff.py <指令…>（selftest.sh 用）"""
import ctypes, fcntl, os, socket, struct, sys
uid = os.getuid()
if ctypes.CDLL(None, use_errno=True).unshare(0x10000000 | 0x40000000):
    sys.exit("這台機器不能建立隔離的網路")
open("/proc/self/setgroups", "w").write("deny"); open("/proc/self/uid_map", "w").write(f"0 {uid} 1")
s = socket.socket(); fcntl.ioctl(s, 0x8914, struct.pack("16sh", b"lo", 0x1 | 0x40))
os.execvp(sys.argv[1], sys.argv[1:])
