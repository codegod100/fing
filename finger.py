import argparse
import asyncio

# Configuration
DEFAULT_PORT = 7979

async def finger_client(query, host, port):
    """Connects to a Finger server and sends a query."""
    try:
        reader, writer = await asyncio.open_connection(host, port)
    except ConnectionRefusedError:
        print(f"Connection refused to {host}:{port}. Is the server running?")
        return
    except Exception as e:
        print(f"An error occurred: {e}")
        return

    # The query sent to the server should be just the username part
    # or an empty string for a general query.
    if "@" in query:
        user, _ = query.split("@", 1)
    else:
        user = query

    writer.write(f"{user}\r\n".encode("ascii"))
    await writer.drain()

    response = await reader.read()
    print(response.decode("ascii"), end="")

    writer.close()
    await writer.wait_closed()

def main():
    """Parses command-line arguments and runs the Finger client."""
    parser = argparse.ArgumentParser(description="A simple Finger protocol client (RFC 1288).")
    parser.add_argument("query", help="The query to send (e.g., 'username@host' or 'host').")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Port to connect to (default: {DEFAULT_PORT})")
    args = parser.parse_args()

    # Determine the host from the query
    if "@" in args.query:
        _, host = args.query.split("@", 1)
    else:
        # If no @ is present, the query is the host, and we send an empty user query
        host = args.query
        args.query = ""


    try:
        asyncio.run(finger_client(args.query, host, args.port))
    except KeyboardInterrupt:
        print("\nExiting.")

if __name__ == "__main__":
    main()