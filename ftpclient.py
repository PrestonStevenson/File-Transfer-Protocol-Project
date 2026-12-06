#Preston Stevenson
#CSC138 - Section 01
#Date: November 20th 2026
#Description: Establish a TCP connection with the server.
#             Client enters commands to interact with the server.
import socket
import os
import sys

CLIENT_DIR = "client_files"
CHUNK_SIZE = 4096

#Reads one line from the server
#Helps out with handle_list() and handle_get()
def recv_line(sock):
    data = b""
    while True:
        ch = sock.recv(1)
        if ch == b"":
            return None
        if ch == b"\n":
            break
        data += ch
    return data.decode().strip()


#List out the files names in the Server's Directory
def handle_list(sock):
    sock.sendall("LIST\n".encode())
    response = recv_line(sock)
    if response is None: #Case scenario if the server is closed before the reply
        print("Connection to server is lost")
        return
    if response.startswith("OK"):
        names = response[2:].strip()
        if names == "": #If there are no files in the server directory
            print("No files on server")
        else:
            print(f"Files on server: {names}")
    else:
        print(response)



#Downloads the file from the server directory and put it in the client directory
def handle_get(sock, filename):
    sock.sendall(f"GET {filename}\n".encode())
    header = recv_line(sock)
    if header is None: #Case scenario if the server is closed before the reply
        print("Connection to server is lost")
        return
    if not header.startswith("OK"):
        print(header)
        return
    #Edge Case where it checks if the header is an integer before
    # copying data of the file into the client directory
    try:
        size = int(header[2:].strip())
    except ValueError:
        print("Invalid Response from server")
        return
    #Creates it's own file with the same filename in the client directory
    path = os.path.join(CLIENT_DIR,filename)
    received = 0
    #Starts writing into the copied file until received is equal or greater than size
    # which means the file is completed from downloading.
    with open(path, "wb") as f:
        while received < size:
            chunk = sock.recv(min(CHUNK_SIZE, size - received))
            if not chunk:
                 break
            f.write(chunk)
            received += len(chunk)
    if received == size:
        print(f"File '{filename}' downloaded successfully\nSaved to: {path}")
    else:
        print(f"Download incomplete")
        os.remove(path)



def main():
    #Checks arguments from user input
    if len(sys.argv) != 3:
        print("Usage: python ftpclient.py <host> <port>")
        sys.exit(1)

    host = sys.argv[1]
    #Checks if user input is an integer for argument 2.
    try:
        port = int(sys.argv[2])
    except ValueError:
        print("Must be an integer\nUsage: python ftpclient.py <host> <port>")
        sys.exit(1)
    os.makedirs(CLIENT_DIR, exist_ok=True)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    #Checks if socket connection is successful
    try:
        sock.connect((host, port))
    except ConnectionRefusedError:
        print("Error: Could not connect. Check if Server is running")
        sock.close()
        sys.exit(1)
    except OSError as e:
        print(f"Error: Connection Timeout or Bad Hostname: {e}")
        sock.close()
        sys.exit(1)

    print(f"Connected to server {host}:{port}")

    #Reads user input for LIST, GET or QUIT
    try:
        while True:
            user_input = input("Enter command (LIST, GET filename, QUIT): ").strip()
            if user_input == "": continue

            if user_input.upper() == "LIST":
                handle_list(sock)
            elif user_input.upper().startswith("GET "):
                filename = user_input[4:].strip()
                if filename == "":
                    print("Usage: GET <filename>")
                else:
                    handle_get(sock, filename)
            elif user_input.upper() == "QUIT":
                sock.sendall("QUIT\n".encode())
                print("Connection terminated.")
                break
            else:
                print("Invalid command.\nUse LIST, GET filename, or QUIT")
    #If User ends the sessions
    except (KeyboardInterrupt, EOFError):
        print("\nExiting Client.")
    #If the connection breaks between the server and client
    except (ConnectionResetError, BrokenPipeError):
        print("Connection to server lost.")
    finally:
        sock.close()


if __name__=="__main__":
    main()





