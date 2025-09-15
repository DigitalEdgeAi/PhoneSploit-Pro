import requests

class SimpSocial:
    """
    A client for the SimpSocial RESTful API.
    """

    def __init__(self, username, password, key, url):
        """
        Initializes the SimpSocial client.

        Args:
            username (str): The user's username.
            password (str): The user's password.
            key (str): The user's API key.
            url (str): The base URL of the SimpSocial API.
        """
        self.username = username
        self.password = password
        self.key = key
        self.base_url = url
        self.auth_token = None

    def _handle_response(self, response):
        """
        Helper function to handle API responses.
        Checks for success and raises an exception for errors.
        """
        if response.status_code != 200:
            raise Exception(f"API request failed with status code {response.status_code}: {response.text}")
        return response

    def _parse_json_response(self, response):
        """
        Helper function to parse JSON responses.
        """
        self._handle_response(response)
        return response.json()

    def login(self):
        """
        Authenticates with the API to get a session token.
        """
        endpoint = f"{self.base_url}/auth"
        payload = {
            "username": self.username,
            "password": self.password,
            "key": self.key
        }
        response = requests.post(endpoint, json=payload)
        data = self._parse_json_response(response)
        self.auth_token = data.get("auth_token")
        if not self.auth_token:
            raise Exception("Authentication failed: auth_token not found in response.")

    def post_text(self, text):
        """
        Creates a new post with text content.

        Args:
            text (str): The text content of the post.

        Returns:
            dict: The JSON response from the API.
        """
        endpoint = f"{self.base_url}/posts/text"
        payload = {
            "text": text,
            "auth_token": self.auth_token
        }
        response = requests.post(endpoint, json=payload)
        return self._parse_json_response(response)

    def post_image(self, file_path, text=""):
        """
        Creates a new post with an image and an optional text caption.

        Args:
            file_path (str): The path to the image file.
            text (str, optional): The text caption for the image. Defaults to "".

        Returns:
            dict: The JSON response from the API.
        """
        endpoint = f"{self.base_url}/posts/image"
        data = {
            "text": text,
            "auth_token": self.auth_token
        }
        with open(file_path, 'rb') as f:
            files = {'file': (file_path, f, 'image/jpeg')} # Assuming jpeg, adjust if needed
            response = requests.post(endpoint, data=data, files=files)
        return self._parse_json_response(response)

    def get_post_by_id(self, post_id):
        """
        Retrieves a complete post object by its unique ID.

        Args:
            post_id (str): The ID of the post to retrieve.

        Returns:
            dict: A JSON object representing the full post.
        """
        endpoint = f"{self.base_url}/posts/{post_id}"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        response = requests.get(endpoint, headers=headers)
        return self._parse_json_response(response)

    def get_post_text(self, post_id):
        """
        Retrieves only the text content of a post by its ID.

        Args:
            post_id (str): The ID of the post.

        Returns:
            str: The plain text content of the post.
        """
        endpoint = f"{self.base_url}/posts/{post_id}/text"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        response = requests.get(endpoint, headers=headers)
        self._handle_response(response)
        return response.text

    def get_post_image(self, post_id):
        """
        Retrieves only the binary image data of a post by its ID.

        Args:
            post_id (str): The ID of the post.

        Returns:
            bytes: The raw binary data of the image file.
        """
        endpoint = f"{self.base_url}/posts/{post_id}/image"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        response = requests.get(endpoint, headers=headers)
        self._handle_response(response)
        return response.content

    def delete_post(self, post_id):
        """
        Permanently deletes a post by its unique ID.

        Args:
            post_id (str): The ID of the post to delete.

        Returns:
            dict: A JSON object indicating successful deletion.
        """
        endpoint = f"{self.base_url}/posts/{post_id}"
        payload = {"auth_token": self.auth_token}
        response = requests.delete(endpoint, json=payload)
        return self._parse_json_response(response)
