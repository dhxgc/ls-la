import http.server
import ssl

server = http.server.HTTPServer(
    ("0.0.0.0", 10000),
    http.server.SimpleHTTPRequestHandler
)

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(
    certfile="test.crt", #cert from step-ca
    keyfile="test.key"   #key  from step-ca
)

server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()