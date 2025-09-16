import json

from controllers.gemini_controller import GeminiController

class CommonController:
    """
    Common controller for handling common operations.
    """

    def __init__(self):
        pass

    def is_name_uncommon(self, name_parts: list) -> bool:
        """
        Check if the full name is common (alphabetic more than one letter).
        Args:
            name_parts (list): The full name to check.
        Returns:
            bool: True if the name is in the expected format, False otherwise.
        """
        for name in name_parts:
            if not name.strip().isalpha() or len(name) < 2:
                return True


    def parse_full_name(self, full_name: str) -> dict:
        """
        Parse the first, middle, and last names from a full name string.
        Args:
            full_name (str): The full name to parse.
        Returns:
            dict: A dictionary containing the first, middle, and last names.
        """
        # Split the full name into parts
        name_parts = full_name.split()

        # Do with Gemini if name is not in the expected format
        if self.is_name_uncommon(name_parts):
            return self.parse_full_name_gemini(full_name)
        
        # Initialize the result dictionary
        result = {
            "first_name": "unknown",
            "middle_name": "unknown",
            "last_name": "unknown"
        }

        # Assign names based on the number of parts
        if len(name_parts) == 1:
            result["first_name"] = name_parts[0].lower().capitalize()
        elif len(name_parts) == 2:
            result["first_name"] = name_parts[0].lower().capitalize()
            result["last_name"] = name_parts[1].lower().capitalize()
        elif len(name_parts) > 2:
            result["first_name"] = name_parts[0].lower().capitalize()
            result["last_name"] = name_parts[-1].lower().capitalize()
            result["middle_name"] = " ".join([name.lower().capitalize() for name in name_parts[1:-1]])

        return result
    
    def parse_full_name_gemini(self, full_name: str) -> dict:
        """
        Parse the first, middle, and last names from a full name string using the Gemini model.
        Args:
            name (str): The full name to parse.
        Returns:
            dict: A dictionary containing the first, middle, and last names.
        """
        print(f"Parsing full name with Gemini: {full_name}")
        
        # Craft the prompt for Gemini
        prompt = f"""

        What is the person's real first_name, middle_name, and last_name: {full_name}?

        Return the result in a structured JSON format. If the first_name, middle_name or last_name are unknown, return "unknown" as the value. For example:
        
            - full_name: Milton Davila
            - first_name: Milton
            - middle_name: unknown
            - last_name: Davila

        If you don't know the answer, return first_name: {full_name}, middle_name: unknown, last_name: unknown.
        """

        # Initialize the Gemini model
        gemini_controller = GeminiController(model_name="gemini-2.0-flash")

        # Generate content using the Gemini model
        response = gemini_controller.model.generate_content(prompt)

        # Parse the JSON response
        response_json = json.loads(response.text.replace('[', '').replace(']', ''))
        first_name = response_json.get("first_name")
        middle_name = response_json.get("middle_name")
        last_name = response_json.get("last_name")
        if first_name == "unknown":
            if last_name == "unknown":
                if middle_name == "unknown":
                    response_json['first_name'] = full_name
                else: 
                    response_json['first_name'] = middle_name
                    response_json['middle_name'] = "unknown"
            else:
                response_json['first_name'] = last_name
                response_json['last_name'] = "unknown"
            response_json = json.dumps(response_json)
            print(f"Gemini response: {response_json}")
        return response_json
