import socket
import threading

HOST ='127.0.0.1'
PORT = 1234
active_clients = []

#listening for messages from clients
def listen_for_messages(client, username):
    while True:
        try:
            messege = client.recv(1024).decode('utf-8')
            if messege != "":
                final_msg = username + ": " + messege
                brodacast(final_msg)
            else:
                print(f"the message send from client {username} is empty")
        except:
            print(f"Client {username} disconnected")
            break

def send_message_to_client(client, message):
    client.sendall(message.encode())


#broadcasting message to all clients
def brodacast(message):
    for user in active_clients:
        try:
            send_message_to_client(user[1], message)
        except:
            active_clients.remove(user)



#function to handle client
def handle_client(client):
    # server listening to client messages
    while True:
        username = client.recv(1024).decode('utf-8')
        if username != "":
            active_clients.append((username, client))
            brodacast(f"{username} has joined the chat")
            break
        else:
            print("No username received")

    threading.Thread(target=listen_for_messages, args=(client, username)).start()




def main():
    #creating the socket class object
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        server.bind((HOST, PORT))
        print(f"Server started on {HOST}:{PORT}")

    except:
        print(f"Binding Failed on {HOST}:{PORT}")
        return

    server.listen(10)

    while True:
        client, address = server.accept()
        print(f"Connection established with {address}")
        
        threading.Thread(target = handle_client, args=(client, )).start()


if __name__ == "__main__":
    main()

