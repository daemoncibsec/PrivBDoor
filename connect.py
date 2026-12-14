from pwn import *

HOST = "192.168.56.104"
PORT = 8080

r = remote(HOST, PORT)

command = input("Specify the command to send -> ")
r.sendline(command.encode())

message = r.recvuntil(b"!")

info(f"Information received from the target: {message.decode()}")

message = r.recvuntil(b"!")

info(f"Information received from the target: \n\n{message.decode().strip("!")}\n\n")
