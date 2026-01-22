# How to Run the Server and Client

## Prerequisites
- Python 3.x installed on the system
- A working Terminal / Command Prompt
- No external libraries are required

## Step 1: Open the Project Directory
Open a terminal and navigate to the project folder that contains the source files:

```bash
cd <project_path>
```

## Step 2: Start the Server
Run the server using the following command:

```bash
python server.py
```

After running the command, the server will start listening for incoming TCP connections.

## Step 3: Start Clients
Open additional terminal windows (one per client) and run:

```bash
python client.py <username>
```

Example:
```bash
python client.py Gal
python client.py Mor
```

Each client must use a unique username.  
Multiple clients can be run simultaneously.

## Step 4: Using the Chat Application
Inside the client terminal, the following commands are available:

- Start a chat with another user:
```text
/chat <username>
```

- Send a message:
Type any text and press Enter.

- Quit the application:
```text
/quit
```

## Notes
- The server must be running before starting any clients.
- All communication is handled over TCP.
- The application supports multiple clients at the same time.
