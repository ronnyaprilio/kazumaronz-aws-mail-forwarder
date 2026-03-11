# Copyright 2026 Ronny Aprilio
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
import boto3
import email
import re
from datetime import datetime
from botocore.exceptions import ClientError
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication


REGION = os.environ["Region"]
BUCKET = os.environ["MailS3Bucket"]
PREFIX = os.environ["MailS3Prefix"]
SENDER = os.environ["MailSender"]
RECIPIENT = os.environ["MailRecipient"]

s3 = boto3.client("s3")
ses = boto3.client("ses", region_name=REGION)


def fetch_email_from_s3(message_id):
    if PREFIX:
        key = f"{PREFIX}/{message_id}"
    else:
        key = message_id

    print(f"Fetching email from S3: {key}")

    obj = s3.get_object(Bucket=BUCKET, Key=key)
    raw_email = obj["Body"].read()

    console_path = f"https://s3.console.aws.amazon.com/s3/object/{BUCKET}/{key}?region={REGION}"

    return {
        "raw": raw_email,
        "s3_key": key,
        "console_path": console_path
    }


def build_forward_email(email_data):
    mail_obj = email.message_from_bytes(email_data["raw"])

    original_subject = mail_obj.get("Subject", "No Subject")
    new_subject = f"FW: {original_subject}"

    sender_list = mail_obj.get_all("From", [])
    sender_joined = ";".join(sender_list)

    body = (
        f"The attached message was received from {sender_joined}. "
        f"This message is archived at {email_data['console_path']}"
    )

    safe_filename = re.sub(r"[^0-9a-zA-Z]+", "_", original_subject) + ".eml"

    msg = MIMEMultipart()

    msg["Subject"] = new_subject
    msg["From"] = SENDER
    msg["To"] = RECIPIENT

    msg.attach(MIMEText(body, "html"))

    attachment = MIMEApplication(email_data["raw"])
    attachment.add_header(
        "Content-Disposition",
        "attachment",
        filename=safe_filename
    )

    msg.attach(attachment)

    return msg.as_string()


def send_forward_email(raw_message):
    try:
        response = ses.send_raw_email(
            Source=SENDER,
            Destinations=[RECIPIENT],
            RawMessage={"Data": raw_message}
        )

        print(f"Email forwarded. SES MessageId: {response['MessageId']}")

    except ClientError as e:
        print("SES send error:", e.response["Error"]["Message"])
        raise


def move_email_to_date_folder(message_id, original_key):
    today = datetime.utcnow().strftime("%Y-%m-%d")

    new_key = f"{today}/{message_id}.eml"

    print(f"Moving email {original_key} → {new_key}")

    s3.copy_object(
        Bucket=BUCKET,
        CopySource={"Bucket": BUCKET, "Key": original_key},
        Key=new_key
    )

    s3.delete_object(
        Bucket=BUCKET,
        Key=original_key
    )


def lambda_handler(event, context):

    message_id = event["Records"][0]["ses"]["mail"]["messageId"]

    print(f"Received SES email: {message_id}")

    email_data = fetch_email_from_s3(message_id)

    forward_message = build_forward_email(email_data)

    send_forward_email(forward_message)

    move_email_to_date_folder(message_id, email_data["s3_key"])

    print("Processing complete.")