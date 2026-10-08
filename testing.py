import requests
import json

def get_Data():
    url = ""
    response = requests.get(url)

    def get_status_message(status_code):
        match status_code:
            case 200:
                return "OK"
            case 400:
                return "Bad Request"
            case 404:
                return "Not Found"
            case 500 | 503:
                return "Server Error"
            case _:
                return "Unknown Status Code"





