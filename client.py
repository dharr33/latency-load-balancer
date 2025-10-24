import socket

SERVER_IP = "172.20.10.18"   # Replace with your server laptop's IP
PORT = 8080
BUFFER_SIZE = 1024

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
    client_socket.connect((SERVER_IP, PORT))

    with open("output.csv", "rb") as f:
        while chunk := f.read(BUFFER_SIZE):
            client_socket.sendall(chunk)

    print("File sent successfully.")
