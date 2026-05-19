import requests
import os
import hashlib
import hmac
import base64
import time


def	make_signature(access_key, secret_key, method, uri, timestamp):
	timestamp = timestamp

	access_key = access_key
	secret_key = secret_key
	secret_key = bytes(secret_key, 'UTF-8')

	method = method
	uri = uri

	message = method + " " + uri + "\n" + timestamp + "\n" + access_key
	message = bytes(message, 'UTF-8')
	signingKey = base64.b64encode(hmac.new(secret_key, message, digestmod=hashlib.sha256).digest())
	return signingKey


def send_sms(phone_number, auth_number):
	access_key = os.getenv('NCP_SMS_ACCESS_KEY', '')
	secret_key = os.getenv('NCP_SMS_SECRET_KEY', '')
	service_id = os.getenv('NCP_SMS_SERVICE_ID', '')
	from_number = os.getenv('NCP_SMS_FROM_NUMBER', '')
	timestamp = int(time.time()*1000)
	timestamp = str(timestamp)
	method = "POST"
	relative_url = f"/sms/v2/services/{service_id}/messages"
	url = f"https://sens.apigw.ntruss.com/sms/v2/services/{service_id}/messages"

	signature_key = make_signature(access_key, secret_key, method, relative_url, timestamp)

	data = {
	"type": "SMS",
	"contentType":"COMM",
	"from": from_number,
	"content": "인증 번호 [{}]를 입력해주세요.".format(auth_number),
	"messages":[
		{
			"to":phone_number
		}
	],
	}
	headers = {
	"Content-Type": "application/json; charset=utf-8",
	"x-ncp-apigw-timestamp": timestamp,
	"x-ncp-iam-access-key": access_key,
	"x-ncp-apigw-signature-v2": signature_key,
	}
	res = requests.post(url, json=data, headers=headers)
	return res.json()


from django.conf import settings
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail


def send_email(to_email, subject, html_content):
	from_email = os.getenv('DEFAULT_FROM_EMAIL', '')
	message = Mail(
		from_email=from_email,
		to_emails=to_email,
		subject=subject,
		html_content=html_content
		)

	try:
		sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
		response = sg.send(message)
		return response.status_code
	except Exception as e:
		raise e


def create_html_content(user_id, user_password, link):
	return f'''
<html>
<body>
	<p>아이디: {user_id}</p>
	<p>비밀번호: {user_password}</p>
	<p>로그인 링크: {link}</p>
</body>
</html>
'''


def create_html_content_code(code):
	return f'''
<html>
<body>
	<p>인증 코드: {code}</p>
	<p>3분 이내에 입력해주세요.</p>
</body>
</html>
'''
