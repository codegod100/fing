# Finger Protocol Implementation (RFC 1288)

This project is a simple implementation of the Finger User Information Protocol as described in [RFC 1288](https://datatracker.ietf.org/doc/html/rfc1288). It includes a server (`fingerd.py`) and a client (`finger.py`) to demonstrate the protocol's functionality.

## Features

- **Finger Server (`fingerd.py`):** An asynchronous TCP server that listens for Finger queries on a specified port (default: 7979).
- **Finger Client (`finger.py`):** A command-line tool to query the Finger server.
- **User Database:** User information is stored in a simple `users.json` file.
- **Query Support:**
  - **Null Query:** Get a list of all users (e.g., `finger.py localhost`).
  - **User Query:** Get detailed information for a specific user (e.g., `finger.py jdoe@localhost`).
  - **/W Switch:** The server supports the `/W` flag for a more verbose user information display.

## Requirements

- Python 3.7+
- No external libraries are required.

## Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. **Populate User Data:**
   Edit the `users.json` file to add or modify user information. The file should be an array of JSON objects, with each object representing a user.

   Example `users.json`:
   ```json
   [
     {
       "username": "jdoe",
       "full_name": "John Doe",
       "office": "123 Main St",
       "office_phone": "555-1234",
       "home_phone": "555-5678",
       "plan": "Working on the Finger protocol implementation."
     }
   ]
   ```

## Usage

### 1. Start the Finger Server

Run the `fingerd.py` script from your terminal. By default, it listens on `0.0.0.0:7979`.

```bash
python fingerd.py
```

You can customize the host and port:
```bash
python fingerd.py --host 127.0.0.1 --port 8000
```

The server will run until you stop it with `Ctrl+C`.

### 2. Use the Finger Client

In a separate terminal, you can use the `finger.py` client to send queries to the server.

**To get a list of all users:**
```bash
python finger.py localhost
```
*(This assumes the server is running on `localhost:7979`)*

**To get detailed information for a specific user:**
```bash
python finger.py jdoe@localhost
```

If the server is running on a different port, specify it with the `--port` option:
```bash
python finger.py jdoe@localhost --port 8000
```

## Testing

Unit tests are provided for the server. To run them, execute the following command from the project's root directory:

```bash
python -m unittest test_fingerd.py
```