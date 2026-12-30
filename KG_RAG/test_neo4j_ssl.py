import socket
import ssl
import certifi

HOST = "6fa4b35a.databases.neo4j.io"
PORT = 7687

# Create SSL context using certifi
context = ssl.create_default_context(
    cafile=certifi.where()
)

print("Certificate bundle:", certifi.where())

try:
    with socket.create_connection((HOST, PORT), timeout=10) as sock:

        with context.wrap_socket(
            sock,
            server_hostname=HOST
        ) as secure_sock:

            print("SSL connection successful!")
            print("TLS version:", secure_sock.version())

except ssl.SSLCertVerificationError as error:

    print("SSL certificate verification failed!")
    print("Verification code:", error.verify_code)
    print("Reason:", error.verify_message)

except Exception as error:

    print("Connection failed!")
    print("Error:", error)