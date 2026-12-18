# Below is an example of how to make a GET request to an API using the requests library in Python. The code retrieves data from the JSONPlaceholder API and prints the title of specific posts.
# Without using methods, you can directly access the title of each post by making separate GET requests to the API endpoints for posts 1, 2, and 3. The code demonstrates how to do this by sending a GET request to each URL, parsing the JSON response, and printing the title of each post.

import requests

""" url = "https://jsonplaceholder.typicode.com/posts/1"
response = requests.get(url)
data = response.json()
#print(data)
print(data["title"])

url = "https://jsonplaceholder.typicode.com/posts/2"
response = requests.get(url)
data = response.json()
#print(data)
print(data["title"])

url = "https://jsonplaceholder.typicode.com/posts/3"
response = requests.get(url)
data = response.json()
#print(data)
print(data["title"]) """


#With methods, you can create a function that takes the post ID as an argument and returns the title of the post. This approach is more efficient and reduces code duplication. The code below demonstrates how to define a function to retrieve the title of a post by its ID.
def get_post_title(post_id):
    url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"
    response = requests.get(url) # request is to call external API and get the response
    data = response.json()
    return data["title"]

print(get_post_title(1))
print(get_post_title(2))
print(get_post_title(3))


# To get all the records in the response
def get_all_response():
    url = f"https://jsonplaceholder.typicode.com/posts/"
    response = requests.get(url) # request is to call external API and get the response
    data = response.json()
    return data

print(get_all_response())



# To get length of all the records in the response
def get_length_of_all_response():
    url = f"https://jsonplaceholder.typicode.com/posts/"
    response = requests.get(url) # request is to call external API and get the response
    data = response.json()
    return len(data)

print(get_length_of_all_response())
