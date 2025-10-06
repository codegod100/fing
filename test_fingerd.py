import asyncio
import unittest
import json
from unittest.mock import patch, mock_open

# Make sure to import the server functions
from fingerd import handle_finger_request, load_user_data, format_user_info

class MockStreamReader:
    def __init__(self, data):
        self.data = data
        self.limit = len(data)

    async def read(self, n=1024):
        if self.limit == 0:
            return b''
        chunk = self.data[:n]
        self.data = self.data[n:]
        self.limit -= len(chunk)
        return chunk

class MockStreamWriter:
    def __init__(self):
        self.output = b""

    def write(self, data):
        self.output += data

    async def drain(self):
        pass

    def close(self):
        pass

    async def wait_closed(self):
        pass

    def get_extra_info(self, name):
        return "test-client"

class TestFingerServer(unittest.TestCase):

    def setUp(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.users = [
            {
                "username": "testuser",
                "full_name": "Test User",
                "office": "Test Office",
                "office_phone": "123-456",
                "home_phone": "789-012",
                "plan": "This is a test plan."
            }
        ]

    def tearDown(self):
        self.loop.close()

    def run_async(self, coro):
        return self.loop.run_until_complete(coro)

    @patch("builtins.open", new_callable=mock_open, read_data=json.dumps([
        {"username": "jdoe", "full_name": "John Doe"},
        {"username": "asmith", "full_name": "Alice Smith"}
    ]))
    def test_load_user_data(self, mock_file):
        users = load_user_data()
        self.assertEqual(len(users), 2)
        self.assertEqual(users[0]["username"], "jdoe")

    def test_format_user_info(self):
        user = self.users[0]
        # Test non-verbose output
        formatted = format_user_info(user)
        self.assertIn("Login: testuser", formatted)
        self.assertIn("Name: Test User", formatted)
        self.assertNotIn("Office:", formatted)

        # Test verbose output
        formatted_verbose = format_user_info(user, verbose=True)
        self.assertIn("Office: Test Office", formatted_verbose)
        self.assertIn("Plan:", formatted_verbose)
        self.assertIn("This is a test plan.", formatted_verbose)

    @patch("fingerd.load_user_data")
    def test_handle_null_query(self, mock_load_users):
        mock_load_users.return_value = self.users
        reader = MockStreamReader(b"\r\n")
        writer = MockStreamWriter()

        self.run_async(handle_finger_request(reader, writer))

        response = writer.output.decode("ascii")
        self.assertIn("Login       Name", response)
        self.assertIn("testuser     Test User", response)

    @patch("fingerd.load_user_data")
    def test_handle_user_query(self, mock_load_users):
        mock_load_users.return_value = self.users
        reader = MockStreamReader(b"testuser\r\n")
        writer = MockStreamWriter()

        self.run_async(handle_finger_request(reader, writer))

        response = writer.output.decode("ascii")
        self.assertIn("Login: testuser", response)
        self.assertIn("Name: Test User", response)
        self.assertIn("Office: Test Office", response)

    @patch("fingerd.load_user_data")
    def test_handle_verbose_query(self, mock_load_users):
        mock_load_users.return_value = self.users
        reader = MockStreamReader(b"/W testuser\r\n")
        writer = MockStreamWriter()

        self.run_async(handle_finger_request(reader, writer))

        response = writer.output.decode("ascii")
        self.assertIn("Login: testuser", response)
        self.assertIn("Plan:", response)

    @patch("fingerd.load_user_data")
    def test_handle_nonexistent_user(self, mock_load_users):
        mock_load_users.return_value = self.users
        reader = MockStreamReader(b"nosuchuser\r\n")
        writer = MockStreamWriter()

        self.run_async(handle_finger_request(reader, writer))

        response = writer.output.decode("ascii")
        self.assertIn("User 'nosuchuser' not found.", response)

if __name__ == "__main__":
    unittest.main()