import requests
response = requests.request("GET", 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials', headers = { 'Authorization': 'Basic b0Y4ZURRV2NKeHdVU2tnd3dMS3NiQ3JMd3FvT0dQZVNNc0YyVmQzN1BGUm1uR0lWOlBLMjB2M3ZVUEthRjZFUWZSbDlvNENDUkZFa2cybmNFRFlUWE94MGdKQzh0cUNZNlpyV0lWdzJWQUcwdkpyV3A=' })
print(response.text.encode('utf8'))


{
  "access_token": "ckih1UTjQCkqBGomN08ESgzjehLn",
  "expires_in": "3599"
}