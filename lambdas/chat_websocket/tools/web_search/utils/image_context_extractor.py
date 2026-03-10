import openai, base64, re, os
from tools.web_search.serp.google_reverse_image import google_reverse_image_search_util

client = openai.OpenAI()

def describe_image(image_path, url=None):
    """
    Describes the content of an image, always attempting to use the URL first.
    If the URL fails (e.g., network issues, invalid URL), it falls back to using the local file path.

    Parameters:
    image_path (str): The local file path to the image.
    url (str): The URL of the image (optional). If provided, it will be attempted first.

    Returns:
    dict: Contains the description and reverse search results for the image.
    """
    try:
        # First attempt to use the URL if it's provided
        if url and url.startswith("http"):
            try:
                image_path_or_url = url
                # Request GPT-4 to describe the image via URL
                messages = [
                    {"role": "user", "content": [
                        {"type": "text", "text": "Please describe the content of this image in detail."},
                        {"type": "image_url", "image_url": {"url": image_path_or_url}}
                    ]}
                ]
                # Get image description from GPT
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages
                )
                description = response.choices[0].message.content
                reverse_image_search_response = extract_titles_and_snippets(google_reverse_image_search_util(
                    image_url=image_path_or_url,
                    safe_search=True,
                    region="us",
                    include_shopping=True
                ))
            except Exception as e:
                print(f"Error describing image from URL: {e}")
                description = "Failed to process URL image."
                reverse_image_search_response = []
                # Fallback to local path in case of failure
                image_path_or_url = image_path
        else:
            image_path_or_url = image_path

        # If the URL fails or is not provided, fall back to using the local file path
        if not url or image_path_or_url == image_path:
            with open(image_path_or_url, "rb") as img_file:
                # Convert the image to base64 for GPT processing
                base64_image = base64.b64encode(img_file.read()).decode("utf-8")

            # Construct the GPT prompt with multimodal content for local images
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text", 
                            "text": "Please analyze this image and provide a structured response. "
                                    "Return the response in the following format:\n"
                                    "Title: [Concise title summarizing the image]\n"
                                    "Description: [Detailed description of the image's content]"
                        },
                        {
                            "type": "image_url", 
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
            
            # Call GPT to describe the local image
            try:
                response = client.chat.completions.create(
                    model="gpt-4o-mini",  # Using the more efficient model for local image description
                    messages=messages
                )

                description = response.choices[0].message.content
                reverse_image_search_response = []
            except Exception as e:
                print(f"Error describing local image: {e}")
                description = "Failed to process local image."
                reverse_image_search_response = []

        # Combine description and reverse search results
        results = {
            "image_path_or_url": image_path_or_url,
            "description": description,
            "reverse_search_results": reverse_image_search_response
        }

        print(f"For the image {image_path_or_url}. Returning the image context as follows: {description}")
        return results

    except Exception as e:
        print(f"Error describing image: {e}")
        return {"error": str(e)}  # Return error message in case of failure


def extract_titles_and_snippets(reverse_image_result):
    """
    Extract titles and snippets from the reverse image search results.
    """
    # Check if the key 'image_results' exists and is a list
    if 'image_results' not in reverse_image_result or not isinstance(reverse_image_result['image_results'], list):
        return []

    # Iterate through the 'image_results' list to extract titles and snippets
    clean_results = []
    for item in reverse_image_result['image_results']:
        # Check if item is a dictionary and contains 'title' and 'snippet'
        if isinstance(item, dict):
            title = item.get('title', '')
            snippet = item.get('snippet', '')
            clean_results.append({"title": title, "snippet": snippet})

    return clean_results


def describe_image_from_data(image_data):
    """
    Describes an image using GPT, given image binary data.

    Parameters:
    image_data (dict): A dictionary containing the binary image data and metadata.

    Returns:
    dict: Updated image data with description from GPT.
    """
    try:
        # Validate input
        if not image_data or "image_data" not in image_data:
            raise ValueError("Invalid image data")

        # Convert binary image data to a base64-encoded string for GPT
        base64_image = base64.b64encode(image_data["image_data"]).decode("utf-8")

        # Construct the GPT prompt with multimodal content
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text", 
                        "text": "Please analyze this image and provide a structured response. "
                        "Return the response in the following format:\n"
                        "Title: [Concise title summarizing the image]\n"
                        "Description: [Detailed description of the image's content]"
                    },
                    {
                        "type": "image_url", 
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]

        # Call GPT to describe the image
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using the more efficient model
            messages=messages
        )

        # Extract the response content
        gpt_response = response.choices[0].message.content
        
        # Parse the GPT response
        structured_output = parse_gpt_response(gpt_response)
        
        # Update the original image data with description
        image_data.update(structured_output)

        return image_data

    except Exception as e:
        print(f"Error describing image: {e}")
        return image_data  # Return original data instead of None


def parse_gpt_response(response_text):
    """
    Parses the GPT response to extract title and description.

    Parameters:
    response_text (str): The GPT response containing the structured output.

    Returns:
    dict: A dictionary containing the description from GPT.
    """
    try:
        # Use more robust parsing with regex to extract the description
        title_match = re.search(r"Title:\s*(.+?)(?:\n|$)", response_text, re.IGNORECASE)
        desc_match = re.search(r"Description:\s*(.+)", response_text, re.DOTALL | re.IGNORECASE)

        title = title_match.group(1).strip() if title_match else "Untitled"
        description = desc_match.group(1).strip() if desc_match else "No description available"

        return {
            "title": title,  # Still including title in case you need it later
            "description": description
        }

    except Exception as e:
        print(f"Error parsing GPT response: {e}")
        return {
            "title": "Untitled",  # Default title
            "description": "Could not parse image description."  # Default description
        }
