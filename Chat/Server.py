import socket
import threading
from typing import Dict, Optional, Tuple

from Models import ClientSession
from Protocol import split_cmd

HOST = "0.0.0.0"
PORT = 9009


def recv_lines(conn: socket.socket):
    buf = b""
    while True:
        chunk = conn.recv(4096)
        if not chunk:
            return
        buf += chunk
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            yield line.decode("utf-8", errors="replace").strip()


class ChatServer:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port

        self._clients_lock = threading.Lock()
        self._clients_by_name: Dict[str, ClientSession] = {}
        self._server_sock: Optional[socket.socket] = None

    def start(self):
        self._server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server_sock.bind((self.host, self.port))
        self._server_sock.listen(50)
        print(f"[SERVER] Listening on {self.host}:{self.port}")

        try:
            while True:
                conn, addr = self._server_sock.accept()
                session = ClientSession(conn=conn, addr=addr)
                t = threading.Thread(target=self._handle_client, args=(session,), daemon=True)
                t.start()
        finally:
            try:
                self._server_sock.close()
            except OSError:
                pass

    def _handle_client(self, session: ClientSession):
        session.send_line("INFO Connected. Set name: NAME <username>")

        try:
            for line in recv_lines(session.conn):
                if not line:
                    continue

                cmd, arg = split_cmd(line)

                if cmd == "NAME":
                    self._cmd_name(session, arg)
                elif cmd == "CHAT":
                    self._cmd_chat(session, arg)
                elif cmd == "MSG":
                    self._cmd_msg(session, arg)
                elif cmd == "QUIT":
                    session.send_line("OK Bye")
                    break
                else:
                    session.send_line("ERROR Unknown command (NAME/CHAT/MSG/QUIT)")

        except (ConnectionResetError, OSError):
            # Unexpected disconnect
            pass
        finally:
            self._cleanup(session)

    def _cmd_name(self, session: ClientSession, arg: str):
        if session.name:
            session.send_line("ERROR Name already set")
            return

        name = arg.strip()
        if not name or " " in name:
            session.send_line("ERROR Name must be one word")
            return

        with self._clients_lock:
            if name in self._clients_by_name:
                session.send_line("ERROR Name already taken")
                return
            session.name = name
            self._clients_by_name[name] = session

        session.send_line(f"OK Welcome {name}")
        session.send_line("INFO Start chat: CHAT <username>")

    def _cmd_chat(self, session: ClientSession, arg: str):
        if not session.name:
            session.send_line("ERROR Set name first: NAME <username>")
            return

        other = arg.strip()
        if not other:
            session.send_line("ERROR Usage: CHAT <username>")
            return
        if other == session.name:
            session.send_line("ERROR Cannot chat with yourself")
            return

        with self._clients_lock:
            other_sess = self._clients_by_name.get(other)

        if not other_sess or not other_sess.alive:
            session.send_line("ERROR User not found or disconnected")
            return

        session.peer_name = other
        other_sess.peer_name = session.name

        session.send_line(f"OK Chat started with {other}")
        other_sess.send_line(f"INFO Incoming chat from {session.name}")

    def _cmd_msg(self, session: ClientSession, text: str):
        if not session.name:
            session.send_line("ERROR Set name first: NAME <username>")
            return

        if not session.peer_name:
            session.send_line("ERROR No active chat. Use: CHAT <username>")
            return

        peer_name = session.peer_name
        with self._clients_lock:
            peer_sess = self._clients_by_name.get(peer_name)

        if not peer_sess or not peer_sess.alive:
            session.send_line("ERROR Peer disconnected")
            session.peer_name = None
            return

        peer_sess.send_line(f"FROM {session.name}: {text}")
        session.send_line("OK Sent")

    def _cleanup(self, session: ClientSession):
        name = session.name
        peer = session.peer_name

        session.close()

        if name:
            with self._clients_lock:
                if self._clients_by_name.get(name) is session:
                    del self._clients_by_name[name]

        if peer:
            with self._clients_lock:
                peer_sess = self._clients_by_name.get(peer)
            if peer_sess and peer_sess.alive:
                peer_sess.peer_name = None
                peer_sess.send_line(f"INFO {name} disconnected unexpectedly. Chat ended.")


if __name__ == "__main__":
    ChatServer(HOST, PORT).start()
