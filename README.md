This is a course project from Computer Network Fundamentals
This project is a simple File Transfer Protocol using a file sharing system.
This project assignment gave the guidelines on what needs to implemented for the server and client files.
  Example: Server file must only accept TCP clients and execute only known commands that the client sends.
           Client must connect with the server with TCP connection and double check that file size matches with server's after download is complete.
This project has been implemented using Python and uses TCP sockets. 
There's a central server that stores shared files, and the client connects to the server to browse and download files.

ftpserver.py:
To test the server file run this command: python3 ftpserver.py 8001
The server would listen to that port and await for command line and create new threads for each client. 
The server only understands three commands:
  - LIST                 (returns the available file names)
  - GET <filename>       (sends the requested file)
  - QUIT                 (ends the session)

ftpclient.py
To test the client file make sure the server is running then enter this command: python3 ftpclient.py 127.0.0.1 8001
Client connects to the server from the port and command line gives the user an interactive prompt. 
As mentioned above it supports LIST, GET and QUIT and prints messages for any invalid commands.
For downloads it reads the size header with recv_line, and receives exactly that many bytes in chunks, 
and saves the file in client_files, confirming the byte count matches before reporting success. 
