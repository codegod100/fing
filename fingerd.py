import argparse
import asyncio
import json

# Configuration
HOST = "0.0.0.0"
PORT = 7979
USER_DATA_FILE = "users.json"

def load_user_data():
    """Loads user data from the JSON file."""
    try:
        with open(USER_DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def format_user_info(user, verbose=False):
    """Formats user information for display."""
    info = f"Login: {user['username']:<20} Name: {user['full_name']}\n"
    if verbose:
        info += f"Office: {user.get('office', 'N/A'):<18} Office Phone: {user.get('office_phone', 'N/A')}\n"
        info += f"Home Phone: {user.get('home_phone', 'N/A')}\n"
        plan = user.get("plan") or "No Plan."
        info += f"\nPlan:\n{plan}\n"
    return info

async def handle_finger_request(reader, writer):
    """Handles an incoming Finger request."""
    data = await reader.read(1024)
    query = data.decode("ascii").strip()
    addr = writer.get_extra_info("peername")
    print(f"Received query from {addr}: {query}")

    users = load_user_data()
    response = ""
    verbose = False

    if query.startswith("/W"):
        verbose = True
        query = query[2:].strip()

    if not query:
        # List all users
        if not users:
            response = "No users found.\n"
        else:
            header = "Login       Name\n"
            response += header
            response += "-" * len(header.strip()) + "\n"
            for user in users:
                response += f"{user['username']:<12} {user['full_name']}\n"
    else:
        # Find a specific user
        found_users = [
            u for u in users if u["username"].lower() == query.lower()
        ]

        if not found_users:
            response = f"User '{query}' not found.\n"
        elif len(found_users) == 1:
            response = format_user_info(found_users[0], verbose=True)
        else:
            response = "Multiple users found. Please be more specific.\n"

    writer.write(response.encode("ascii"))
    await writer.drain()
    writer.close()
    await writer.wait_closed()
    print(f"Connection closed for {addr}")

async def main():
    """Starts the Finger server."""
    parser = argparse.ArgumentParser(description="A simple Finger protocol server (RFC 1288).")
    parser.add_argument("--host", default=HOST, help=f"Host to bind to (default: {HOST})")
    parser.add_argument("--port", type=int, default=PORT, help=f"Port to listen on (default: {PORT})")
    args = parser.parse_args()

    server = await asyncio.start_server(
        handle_finger_request, args.host, args.port
    )

    addr = server.sockets[0].getsockname()
    print(f"Finger server running on {addr}")

    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down Finger server.")