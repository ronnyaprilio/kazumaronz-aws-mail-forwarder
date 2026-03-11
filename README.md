\# kazumaronz-mail-forwarder



Serverless email forwarder built with \*\*AWS SES, AWS Lambda, and Amazon S3\*\*.

This project receives incoming emails through \*\*Amazon SES\*\*, stores them in \*\*S3\*\*, forwards them to another email address, and archives the original email into a \*\*date-based folder structure\*\*.



---



\# ✨ Features



\* 📬 Receive email using \*\*Amazon SES\*\*

\* ☁️ Store raw email in \*\*Amazon S3\*\*

\* ↪️ Automatically \*\*forward email to another recipient\*\*

\* 🗂 Archive emails into \*\*date-based folders\*\*

\* 🧾 Full \*\*CloudWatch logging\*\*

\* ⚡ 100% \*\*serverless architecture\*\*



---



\# 🏗 Architecture



Email flow:



```

Incoming Email

&nbsp;     ↓

Amazon SES (Receive Rule)

&nbsp;     ↓

Store Raw Email in S3

&nbsp;     ↓

Trigger AWS Lambda

&nbsp;     ↓

Forward Email via SES

&nbsp;     ↓

Move Email to Date Archive

```



---



\# 📂 Example S3 Structure



After processing, emails are stored like this:



```

kazumaronz-ses-email

│

├── business-emails/

│     └── <messageId>

│

└── 2026-03-11/

&nbsp;     └── <messageId>.eml

```



This allows easy \*\*email archiving and retrieval\*\*.



---



\# ⚙️ Environment Variables



The Lambda function requires the following environment variables:



| Variable        | Description                                |

| --------------- | ------------------------------------------ |

| `Region`        | AWS region (example: `ap-northeast-1`)     |

| `MailS3Bucket`  | S3 bucket storing incoming emails          |

| `MailS3Prefix`  | Prefix where SES stores incoming mail      |

| `MailSender`    | Verified SES email sender                  |

| `MailRecipient` | Email address that receives forwarded mail |



Example:



```

Region=ap-northeast-1

MailS3Bucket=kazumaronz-ses-email

MailS3Prefix=business-emails

MailSender=miauzers@kazumaronz.com

MailRecipient=your@email.com

```



---



\# 🔐 Required IAM Permissions



The Lambda execution role needs these permissions:



\## SES



```

ses:SendRawEmail

ses:SendEmail

```



\## S3



```

s3:GetObject

s3:PutObject

s3:DeleteObject

s3:ListBucket

```



\## CloudWatch Logs



Attach managed policy:



```

AWSLambdaBasicExecutionRole

```



---



\# 📜 SES Rule Configuration



In \*\*Amazon SES → Email Receiving → Rule Set\*\*:



Add these actions in order:



\### 1️⃣ S3 Action



```

Bucket: kazumaronz-ses-email

Prefix: business-emails

```



\### 2️⃣ Lambda Action



```

Function: kazumaronz-mail-forwarder

Invocation: Event

```



---



\# 🚀 Deployment



1\. Create an \*\*S3 bucket\*\* for incoming mail

2\. Verify your \*\*domain or email identity\*\* in SES

3\. Create a \*\*Lambda function (Python 3.11)\*\*

4\. Add required \*\*environment variables\*\*

5\. Attach required \*\*IAM policies\*\*

6\. Create an \*\*SES receipt rule\*\*

7\. Send a test email to your domain



---



\# 🧪 Testing



To test the system:



1\. Send an email to your SES receiving address.

2\. SES stores the message in S3.

3\. Lambda forwards the email to the configured recipient.

4\. The original email is archived into a date folder.



CloudWatch logs will show:



```

Received SES email: <messageId>

Fetching email from S3

Email forwarded

Moving email → YYYY-MM-DD/<messageId>.eml

Processing complete

```



---



\# 📦 Tech Stack



\* Python 3.11

\* AWS Lambda

\* Amazon SES

\* Amazon S3

\* CloudWatch Logs

\* boto3



---



\# 📄 License



Apache License 2.0



---



\# 👤 Author



\*\*Kazumaronz\*\*



Built for experimenting with \*\*serverless email processing on AWS\*\*.



