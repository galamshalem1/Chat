from dataclasses import dataclass, field
import socket
import threading
from typing import Optional, Tuple


@dataclass
class ClientSession:
    """Represents a connected client and its state."""
    conn: socket.socket
    addr: Tuple[str, int]
    name: Optional[str] = None
    peer_name: Optional[str] = None
    alive: bool = True
    lock: threading.Lock = field(default_factory=threading.Lock)

    def send_line(self, text: str) -> bool:
        """Thread-safe send. Returns False if sending failed."""
        with self.lock:
            try:
                self.conn.sendall((text + "\n").encode("utf-8"))
                return True
            except OSError:
                self.alive = False
                return False

    def close(self):
        self.alive = False
        try:
            self.conn.close()
        except OSError:
            pass
