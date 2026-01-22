import socket
import threading
import sys

from Protocol import encode_line

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9009


def reader_loop(sock: socket.socket):
    buf = b""
    try:
        while True:
            data = sock.recv(4096)
            if not data:
                print("\n[Disconnected from server]")
                return
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                print(line.decode("utf-8", errors="replace"))
    except OSError:
        print("\n[Connection closed]")


def main():
    if len(sys.argv) < 2:
        print("Usage: python client.py <username> [host] [port]")
        return

    username = sys.argv[1]
    host = sys.argv[2] if len(sys.argv) >= 3 else DEFAULT_HOST
    port = int(sys.argv[3]) if len(sys.argv) >= 4 else DEFAULT_PORT

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))

    t = threading.Thread(target=reader_loop, args=(sock,), daemon=True)
    t.start()

    sock.sendall(encode_line(f"NAME {username}"))

    print("Commands:")
    print("  /chat <username>")
    print("  /quit")
    print("  <text> sends MSG")

    try:
        while True:
            line = input()
            if line.startswith("/chat "):
                other = line.split(" ", 1)[1].strip()
                sock.sendall(encode_line(f"CHAT {other}"))
            elif line.strip() == "/quit":
                sock.sendall(encode_line("QUIT"))
                break
            else:
                sock.sendall(encode_line(f"MSG {line}"))
    except (KeyboardInterrupt, EOFError):
        try:
            sock.sendall(encode_line("QUIT"))
        except OSError:
            pass
    finally:
        try:
            sock.close()
        except OSError:
            pass


if __name__ == "__main__":
    main()
