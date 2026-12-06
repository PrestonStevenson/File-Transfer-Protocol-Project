#Preston Stevenson
#CSC 138 - Section 01
#Date: November 20th 2026
#Decription: a FTP server accepting TCP client connections where it accepts
#            commands from clients.
import sys
import socket
import threading
import os

SERVER_DIR = "server_files"
HOST = "0.0.0.0"
CHUNK_SIZE = 4096

def send_file_list(conn):
    #Goes through the server directory and returns file names to the client
    names = ""
    for name in os.listdir(SERVER_DIR):
        if os.path.isfile(os.path.join(SERVER_DIR, name)):
            names += name + ","
    conn.sendall(("OK " + names + "\n").encode())

def send_file(conn, addr, filename):
    #When Client inputs empty filename
    if filename == "":
       conn.sendall("Error: Missing filename\n".encode())
       return
    #Checks if user puts only the filename and not a path
    if os.path.basename(filename) != filename:
       conn.sendall("Error: Invalid filename\n".encode())
       return

    path = os.path.join(SERVER_DIR, filename)

    #If file is not found
    if not os.path.isfile(path):
        conn.sendall("Error: File not found\n".encode())
        return

    #Sends file to the client
    size = os.path.getsize(path)
    conn.sendall(f"OK {size}\n".encode())
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            conn.sendall(chunk)
    print(f"Sent file '{filename}' to {addr}")



#Acts upon client input (GET, LIST, QUIT)
#Close when client disconnects from server
def handle_client(conn, addr):
    print(f"Connected by {addr}")
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break

            command = data.decode().strip()
            print(f"Received from {addr}: {command}")

            if command == "LIST":
                send_file_list(conn)
            elif command.startswith("GET "):
                filename = command[4:].strip()
                send_file(conn, addr, filename)
            elif command == "QUIT":
                conn.sendall("OK Goodbye\n".encode())
                break
            else:
                conn.sendall("Error: Invalid command\n".encode())
    except (ConnectionResetError, BrokenPipeError):
        print(f"Connection lost with {addr}")
    finally:
        conn.close()
        print(f"Connection closed for {addr}")



def main():
    #Checks for user argument
    if len(sys.argv) != 2:
        print("Usage: python3 ftpserver.py <port>")
        sys.exit(1)

    #Checks if the port number the user put is an integer
    try:
        port_num = int(sys.argv[1])
    except ValueError:
        print("Error: Port Number must be an int")
        print("Usage: python3 ftpserver.py <port>")
        sys.exit(1)

    #Create Server Directory and Server Socket
    os.makedirs(SERVER_DIR, exist_ok=True)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    #Tests socket binds is successful
    try:
        server_socket.bind((HOST, port_num))
        server_socket.listen(5)
    except OSError as e:
        print(f"Error: could not start server on port {port_num}: {e}")
        server_socket.close()
        sys.exit(1)

    print(f"Server running on {HOST}:{port_num}")
    print(f"Serving files from directory: {os.path.abspath(SERVER_DIR)}")

    #Accepts clients connecting to the server
    try:
        while True:
           conn, addr = server_socket.accept()
           client_thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
           client_thread.start()
    except KeyboardInterrupt:
        print("\nServer shutting down.")
    finally:
        server_socket.close()





if __name__ == "__main__":
    main()

