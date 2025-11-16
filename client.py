import threading
import socket
import argparse
import os
import sys

class Send(threading.Thread):

    def __init__(self, sock, name):
        super().__init__()
        self.sock = sock
        self.name = name

    def run(self):
        # This loop will read from the command line and send to the server
        while True:
            try:
                message = input(f'{self.name}: ')

                # Typing 'QUIT' will close the connection and exit the program
                if message.upper() == "QUIT":
                    self.sock.sendall(f'Server: {self.name} has left the chat.'.encode('utf-8'))
                    break
                
                # Prepend the name to the message and send
                full_message = f'{self.name}: {message}'
                self.sock.sendall(full_message.encode('utf-8'))
            except (EOFError, KeyboardInterrupt):
                # Handle Ctrl+D or Ctrl+C to gracefully leave
                print("\nLeaving chat...")
                self.sock.sendall(f'Server: {self.name} has left the chat.'.encode('utf-8'))
                break
            except (BrokenPipeError, ConnectionResetError):
                print("Connection to server lost.")
                break
        
        print('Quitting...')
        self.sock.close()

class Receive(threading.Thread):
    def __init__(self, sock, name):
        super().__init__()
        self.sock = sock
        self.name = name
    
    def run(self):
        # This loop will receive messages from the server and print them
        while True:
            try:
                message = self.sock.recv(1024).decode('utf-8')

                if message:
                    # The following lines are a trick to print the received message
                    # without messing up the user's current input line.
                    sys.stdout.write('\r' + ' ' * 80 + '\r') # Clear the current line
                    print(message)
                    sys.stdout.write(f'{self.name}: ') # Reprint the input prompt
                    sys.stdout.flush()
                else:
                    # An empty message means the server has closed the connection
                    print('\nConnection to server has been lost.')
                    break
            except (OSError, ConnectionResetError):
                # An error occurs when the socket is closed by the Send thread or the server
                break

class Client:

    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.name = None
        
    def start(self):
        try:
            print(f'Trying to connect to {self.host}:{self.port}')
            self.sock.connect((self.host, self.port))
            print(f'Successfully connected to {self.host}:{self.port}')
        except ConnectionRefusedError:
            print(f'Connection failed. Is the server running at {self.host}:{self.port}?')
            return

        # Get a username from the user
        while not self.name:
            self.name = input('Enter your name: ')
        print(f'\nWelcome, {self.name}! Type "QUIT" to leave the chat.\n')

        # Create and start the sending and receiving threads
        send = Send(self.sock, self.name)
        receive = Receive(self.sock, self.name)
        send.start()
        receive.start()

        # Announce that the user has joined
        self.sock.sendall(f'Server: {self.name} has joined the chat.'.encode('utf-8'))

        # Wait for the send thread to finish (when the user types QUIT)
        send.join()
        # The receive thread will break its loop when the socket is closed.

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chatroom Client")
    parser.add_argument("host", help="Interface the server connects to")
    parser.add_argument('-p', metavar='port', type=int, default=1060, help="TCP port (default 1060)")
    args = parser.parse_args()

    client = Client(args.host, args.p)
    client.start()
    print("Client has shut down.")







                     
